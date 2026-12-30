"""Read-only asset snapshot: hash source coordinates, topology, weights, UV, shape keys,
curve points, armatures, actions and modifiers. Save report only; never save the input .blend.
Usage: blender -b asset.blend --factory-startup --disable-autoexec -P scripts/blender_snapshot.py -- snapshot.json
"""
import bpy, numpy as np,hashlib,sys,json
from pathlib import Path
def sha(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def arr(coll,prop,n,dtype="float32"):
    a=np.empty(len(coll)*n,dtype=dtype);coll.foreach_get(prop,a);return hashlib.sha256(a.tobytes()).hexdigest()
def serial_value(val):
    if val is None or isinstance(val,(str,bool,int,float)):return val
    if isinstance(val,bpy.types.ID):return {"id":val.name,"type":val.bl_rna.identifier}
    try:return [serial_value(x) for x in val]
    except (TypeError,ValueError):return str(type(val))
def rna_settings(obj):
    out={}
    for p in obj.bl_rna.properties:
        k=p.identifier
        if k in ("rna_type","name") or p.type=="COLLECTION":continue
        try:out[k]=serial_value(getattr(obj,k))
        except (RuntimeError,AttributeError,TypeError):continue
    return out
def fc_digest(fcs):
    rows=[]
    for f in fcs:
        rows.append({"path":f.data_path,"index":f.array_index,"extrapolation":f.extrapolation,"keys":[[list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,k.easing] for k in f.keyframe_points],"modifiers":[rna_settings(m) for m in f.modifiers]})
    return sha(rows)
def action_state(a):
    rows={"range":list(a.frame_range),"slots":[s.identifier for s in getattr(a,"slots",[])]}
    if hasattr(a,"fcurves"):rows["legacy_fcurves"]=fc_digest(a.fcurves)
    layer_data=[]
    for l in getattr(a,"layers",[]):
        strips=[]
        for s in l.strips:
            bags=[]
            for b in getattr(s,"channelbags",[]):
                bags.append({"slot":b.slot_handle,"curves":fc_digest(b.fcurves)})
            strips.append(bags)
        layer_data.append({"name":l.name,"strips":strips})
    rows["layers"]=layer_data
    return rows
def driver_state(idblock):
    a=getattr(idblock,"animation_data",None)
    if not a:return []
    rows=[]
    for f in a.drivers:
        d=f.driver;rows.append({"path":f.data_path,"index":f.array_index,"type":d.type,"expr":d.expression,"variables":[[v.name,v.type,[[getattr(t.id,"name",None),t.data_path,t.bone_target,t.transform_type,t.transform_space] for t in v.targets]] for v in d.variables]})
    return rows
def main(out):
    obs={};incomplete=[]
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        z={"type":o.type,"transform":list(np.array(o.matrix_world).flat),"parent":getattr(o.parent,"name",None),"modifiers":sha([[m.name,m.type,rna_settings(m)] for m in o.modifiers]),"constraints":sha([[c.name,c.type,rna_settings(c)] for c in o.constraints]),"drivers":sha(driver_state(o)),"visibility":[o.hide_get(),o.hide_render,o.hide_viewport]}
        if o.type=="MESH":
            m=o.data;z["positions"]=arr(m.vertices,"co",3);z["topology"]=sha([arr(m.edges,"vertices",2,"int32"),arr(m.loops,"vertex_index",1,"int32"),arr(m.polygons,"loop_total",1,"int32")]);z["uv"]=sha([[u.name,arr(u.data,"uv",2)] for u in m.uv_layers]);z["weights"]=sha({"groups":[g.name for g in o.vertex_groups],"values":[[(g.group,g.weight) for g in v.groups] for v in m.vertices]});z["material_slots"]=sha([[s.material.name if s.material else None,s.link] for s in o.material_slots]);z["face_material_indices"]=arr(m.polygons,"material_index",1,"int32");z["shape_keys"]=sha([[k.name,k.relative_key.name if k.relative_key else None,arr(k.data,"co",3)] for k in m.shape_keys.key_blocks] if m.shape_keys else []);z["shape_drivers"]=sha(driver_state(m.shape_keys)) if m.shape_keys else None
        elif o.type=="ARMATURE":
            z["bind_skeleton"]=sha([[b.name,b.parent.name if b.parent else None,list(np.array(b.matrix_local).flat),list(b.head_local),list(b.tail_local)] for b in o.data.bones])
        elif o.type=="CURVES":
            pos=o.data.attributes.get("position");z["curve_points"]=arr(pos.data,"vector",3) if pos else None
        elif o.type=="CURVE":
            z["curve_points"]=sha([[s.type,[list(p.co) for p in s.points],[[list(p.co),list(p.handle_left),list(p.handle_right)] for p in s.bezier_points]] for s in o.data.splines])
        obs[o.name]=z
    actions={}
    for a in bpy.data.actions:
        try:actions[a.name]=action_state(a)
        except Exception as e:incomplete.append({"action":a.name,"error":str(e)})
    mats={}
    for m in bpy.data.materials:
        n=m.node_tree
        mats[m.name]=sha({"diffuse":list(m.diffuse_color),"nodes":[[x.name,x.bl_idname,rna_settings(x),[[i.identifier,serial_value(getattr(i,"default_value",None))] for i in x.inputs if hasattr(i,"default_value")]] for x in n.nodes] if n else [],"links":[[l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier] for l in n.links] if n else []})
    result={"schema":1,"blender":bpy.app.version_string,"objects":obs,"actions":actions,"materials":mats,"scene_camera":getattr(bpy.context.scene.camera,"name",None),"incomplete":incomplete,"limitations":["Packed-image byte contents, node-group internals, all custom-data layers, NLA and external dependencies are not exhaustively fingerprinted. For locked master also hash .blend and separately audit dependencies."]}
    with Path(out).open("x",encoding="utf8") as f:json.dump(result,f,indent=2,ensure_ascii=False)
    if incomplete:raise RuntimeError("incomplete snapshot; do not certify protection")
if __name__=="__main__":main(sys.argv[sys.argv.index("--")+1])
