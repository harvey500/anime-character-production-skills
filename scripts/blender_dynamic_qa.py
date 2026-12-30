"""Evaluate named mesh pairs, self intersections, topology and bone lengths at explicit times.
Read-only source, no save. Coordinates are transformed to common world space before BVH.
Config JSON: {"frames":[1,1.5,2],"pairs":[{"a":"Skin","b":"Sleeve","policy":"forbid"}],
 "self":["Skin"],"rigs":["Rig"],"bone_length_tolerance_mm":0.1}.
Pair policies: forbid / observe (intentional seams/contact require explicit interpretation).
Usage: blender -b FILE --factory-startup --disable-autoexec -P scripts/blender_dynamic_qa.py -- config.json out.json
"""
import bpy,bmesh,numpy as np,json,sys,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path

def world_mesh(o,dg):
    eo=o.evaluated_get(dg);m=eo.to_mesh()
    try:
        m.calc_loop_triangles()
        v=[eo.matrix_world @ x.co for x in m.vertices];t=[tuple(x.vertices) for x in m.loop_triangles]
        if not t or not np.isfinite(np.asarray(v)).all():raise ValueError("empty or nonfinite "+o.name)
        tree=BVHTree.FromPolygons(v,t,all_triangles=True,epsilon=0.)
        return {"v":v,"t":t,"tree":tree}
    finally:eo.to_mesh_clear()

def static_topology(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    try:
        return {"isolated":sum(1 for v in bm.verts if not v.link_edges),"bad_nonboundary_edges":sum(1 for e in bm.edges if not e.is_boundary and not e.is_manifold),"boundary_edges":sum(1 for e in bm.edges if e.is_boundary),"degenerate_faces":sum(1 for f in bm.faces if f.calc_area()<1e-14)}
    finally:bm.free()

def weights(o,rigs):
    groups={g.index:g.name for g in o.vertex_groups}
    armatures={m.object for m in o.modifiers if m.type=="ARMATURE" and m.object in rigs}
    names={b.name for rig in armatures for b in rig.data.bones if b.use_deform}
    if not names:return None
    sums=np.array([sum(g.weight for g in v.groups if groups.get(g.group) in names) for v in o.data.vertices]);return {"unweighted_vertices":int(np.sum(sums<=1e-7)),"max_normalization_error":float(np.max(np.abs(sums-1))) if len(sums) else 0}
def bone_state(r,mm,tol):
    rows=[]
    for b in r.pose.bones:
        rest=(r.matrix_world@b.bone.tail_local-r.matrix_world@b.bone.head_local).length*mm
        actual=(r.matrix_world@b.tail-r.matrix_world@b.head).length*mm
        sig=np.linalg.svd(np.asarray(b.matrix.to_3x3()),compute_uv=False)
        rows.append({"bone":b.name,"rest_mm":rest,"evaluated_mm":actual,"delta_mm":actual-rest,"pose_singular_values":sig.tolist(),"length_within_tolerance":bool(abs(actual-rest)<=tol)})
    return rows
def run(config,out):
    scene=bpy.context.scene;cfg=json.loads(Path(config).read_text(encoding="utf8"));frames=cfg["frames"];pairs=cfg.get("pairs",[]);local=cfg.get("self",[]);rig_names=cfg.get("rigs",[]);tol=float(cfg.get("bone_length_tolerance_mm",.1))
    if not frames or any(not math.isfinite(float(t)) for t in frames) or tol<0:raise ValueError("invalid frames/tolerance")
    if any(p["policy"] not in ("forbid","observe") or p["a"]==p["b"] for p in pairs):raise ValueError("pair requires distinct meshes and forbid/observe")
    names=set(local)|{p[k] for p in pairs for k in ("a","b")};objs={n:scene.objects[n] for n in names};rigs=[scene.objects[n] for n in rig_names]
    if any(o.type!="MESH" for o in objs.values()) or any(o.type!="ARMATURE" for o in rigs):raise ValueError("invalid object types")
    mm=1000*scene.unit_settings.scale_length if scene.unit_settings.system!="NONE" else 1000
    report={"frames":[],"static":{n:static_topology(o) for n,o in objs.items()},"weights":{n:weights(o,rigs) for n,o in objs.items()},"units":"Blender scene unit scale, or 1 meter per Blender unit if system NONE","scope":"Explicit named pairs and sampled frames only. BVH intersections are triangle contacts, not penetration-depth certificates. Intentional interfaces must be interpreted. No continuous-time guarantee."}
    failures=[];static_failures=[]
    for name,r in report["static"].items():
        if r["isolated"] or r["bad_nonboundary_edges"] or r["degenerate_faces"]:static_failures.append({"mesh":name,"topology":r})
        if name in cfg.get("expected_boundary_edges",{}) and r["boundary_edges"]!=cfg["expected_boundary_edges"][name]:
            static_failures.append({"mesh":name,"boundary_edges":r["boundary_edges"],"expected":cfg["expected_boundary_edges"][name]})
    for name,r in report["weights"].items():
        if r and (r["unweighted_vertices"] or r["max_normalization_error"]>float(cfg.get("weight_tolerance",1e-4))):static_failures.append({"mesh":name,"weights":r})
    report["static_failures"]=static_failures;report["static_gate_passed"]=not static_failures
    report["boundary_note"]="Boundary edges counted; only exact expectations supplied in expected_boundary_edges are gated."
    for time in frames:
        frame=math.floor(time);scene.frame_set(frame,subframe=float(time-frame));dg=bpy.context.evaluated_depsgraph_get();g={n:world_mesh(o,dg) for n,o in objs.items()};row={"time":time,"pairs":[],"self":[],"rigs":[]}
        for p in pairs:
            a,b=g[p["a"]],g[p["b"]];contacts=a["tree"].overlap(b["tree"]);r={"a":p["a"],"b":p["b"],"policy":p["policy"],"triangle_contacts":len(contacts),"examples":contacts[:12]}
            row["pairs"].append(r)
            if contacts and p["policy"]=="forbid":failures.append({"time":time,"pair":[p["a"],p["b"]],"contacts":len(contacts)})
        for n in local:
            a=g[n];sets=[set(x) for x in a["t"]];hits=[(i,j) for i,j in a["tree"].overlap(a["tree"]) if i<j and sets[i].isdisjoint(sets[j])]
            row["self"].append({"object":n,"non_adjacent_triangle_intersections":len(hits),"examples":hits[:12]})
            if hits:failures.append({"time":time,"self":n,"contacts":len(hits)})
        for rig in rigs:
            r=bone_state(rig,mm,tol);row["rigs"].append({"rig":rig.name,"bones":r})
            for b in r:
                if not b["length_within_tolerance"]:failures.append({"time":time,"rig":rig.name,"bone":b["bone"],"length_delta_mm":b["delta_mm"]})
        report["frames"].append(row)
    report["failures"]=failures;report["sampled_gate_passed"]=not failures
    with Path(out).open("x",encoding="utf8") as f:json.dump(report,f,indent=2)
    if failures or static_failures:raise RuntimeError(f"{len(failures)} dynamic and {len(static_failures)} static failures, inspect report")
if __name__=="__main__":run(*sys.argv[sys.argv.index("--")+1:])
