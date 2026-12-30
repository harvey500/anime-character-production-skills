"""Read a saved .blend, independently import existing GLB in memory; compare explicit structural evidence.
Not a promise of identical materials or rig semantics. GLB may split vertices at UV seams.
Usage: blender -b candidate.blend --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/blender_export_audit.py -- candidate.glb report.json
"""
from pathlib import Path
import bpy,sys,numpy as np,json

def inventory():
    scene=bpy.context.scene;mesh=[];rigs=[];curves=[]
    for o in scene.objects:
        if o.type=="MESH":
            m=o.data;m.calc_loop_triangles();coord=np.asarray([v.co[:] for v in m.vertices])
            arm=[x.object.name for x in o.modifiers if x.type=="ARMATURE" and x.object]
            mesh.append({"name":o.name,"vertices":len(m.vertices),"triangles":len(m.loop_triangles),"finite":bool(np.isfinite(coord).all()),"uv_names":[u.name for u in m.uv_layers],"materials":[x.name if x else None for x in m.materials],"morphs":[k.name for k in m.shape_keys.key_blocks if k.name!="Basis"] if m.shape_keys else [],"armatures":arm})
        elif o.type=="ARMATURE":rigs.append({"name":o.name,"bones":[[b.name,b.parent.name if b.parent else None] for b in o.data.bones]})
        elif o.type in ("CURVE","CURVES"):curves.append(o.name)
    images=[{"name":i.name,"size":list(i.size),"packed":bool(i.packed_file)} for i in bpy.data.images if i.users and i.size[0] and i.name not in ("Render Result","Viewer Node")]
    return {"meshes":mesh,"mesh_count":len(mesh),"triangles":sum(x["triangles"] for x in mesh),"finite":all(x["finite"] for x in mesh),"rigs":rigs,"curves":curves,"images":images,"actions":[{"name":a.name,"frame_range":list(a.frame_range)} for a in bpy.data.actions]}
def main(glb,out):
    before=inventory();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(Path(glb).resolve()));after=inventory()
    def set_morphs(d):return sorted({k for x in d["meshes"] for k in x["morphs"]})
    def bone_names(d):return sorted([b[0] for rig in d["rigs"] for b in rig["bones"]])
    checks={"finite_geometry":bool(before["finite"] and after["finite"]),"mesh_count_equal":before["mesh_count"]==after["mesh_count"],"triangle_count_equal":before["triangles"]==after["triangles"],"morph_names_equal":set_morphs(before)==set_morphs(after),"bone_names_equal":bone_names(before)==bone_names(after),"image_count_equal":len(before["images"])==len(after["images"]),"action_count_equal":len(before["actions"])==len(after["actions"])}
    r={"source":before,"imported":after,"checks":checks,"all_basic_checks_equal":all(checks.values()),"limitations":["Source may contain hidden/non-exported geometry or curves; legitimate conversions require explaining differences.","Triangle/mesh counts and channel names are insufficient to certify equivalent weights, joint transforms, UVs, textures, animation curves or rendering.","Inspect fixed target-engine views and animation/wardrobe controls separately."]}
    with Path(out).open("x",encoding="utf8") as f:json.dump(r,f,indent=2)
    print(json.dumps(checks));return r
if __name__=="__main__":main(*sys.argv[sys.argv.index("--")+1:])
