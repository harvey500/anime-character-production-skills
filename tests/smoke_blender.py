"""Smoke/integration tests using temporary Blender default primitives only, no character assets."""
import argparse,json,subprocess,tempfile,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument("--blender",default="blender");a=p.parse_args()
with tempfile.TemporaryDirectory(prefix="acps-smoke-") as tmp:
    d=Path(tmp)
    def b(args,pass_expected=True):
        c=[a.blender,"-b","--factory-startup","-t","2","--disable-autoexec",*args];r=subprocess.run(c,capture_output=True,text=True)
        if (r.returncode==0)!=pass_expected:
            print(r.stdout[-4000:]);print(r.stderr[-2000:]);raise RuntimeError(f"unexpected exit {r.returncode}: {args}")
    def j(name,data):
        q=d/name;q.write_text(json.dumps(data));return str(q)
    b(["--python-exit-code","1","--python-expr",f"import bpy; bpy.ops.wm.save_as_mainfile(filepath={str(d/'fixture.blend')!r}); bpy.ops.object.select_all(action='DESELECT');bpy.data.objects['Cube'].select_set(True);bpy.ops.export_scene.gltf(filepath={str(d/'fixture.glb')!r},use_selection=True)"])
    for n in ("a","b"):b([str(d/"fixture.blend"),"--python-exit-code","1","-P",str(R/"scripts/blender_snapshot.py"),"--",str(d/(n+".json"))])
    subprocess.run([sys.executable,str(R/"tools/compare_snapshots.py"),str(d/"a.json"),str(d/"b.json"),"--output",str(d/"diff.json")],check=True,capture_output=True)
    b([str(d/"fixture.blend"),"--python-exit-code","1","-P",str(R/"scripts/blender_dynamic_qa.py"),"--",j("qa.json",{"frames":[1,1.5,2],"pairs":[],"self":["Cube"],"rigs":[],"expected_boundary_edges":{"Cube":0}}),str(d/"qa-result.json")])
    b([str(d/"fixture.blend"),"--python-exit-code","1","-P",str(R/"scripts/blender_review.py"),"--",j("cam.json",{"frame":1,"center_m":[0,0,0],"ortho_width_m":3,"size":[96,96],"angles":{"front":[0,0],"profile":[90,0]},"samples":4,"clay":True,"denoise":False}),str(d/"review")])
    subprocess.run([sys.executable,str(R/"tools/reference_compare.py"),str(d/"review/material_front.png"),str(d/"review/material_front.png"),"--output",str(d/"comparison")],check=True,capture_output=True)
    b([str(d/"fixture.blend"),"--python-exit-code","1","-P",str(R/"scripts/blender_export_audit.py"),"--",str(d/"fixture.glb"),str(d/"export.json")])
    assert json.loads((d/"export.json").read_text())["all_basic_checks_equal"]
    # Failure injection: add another named cube that actually intersects.
    b([str(d/"fixture.blend"),"--python-exit-code","1","--python-expr",f"import bpy; bpy.ops.mesh.primitive_cube_add(location=(.8,0,0));bpy.context.object.name='Conflict';bpy.ops.wm.save_as_mainfile(filepath={str(d/'conflict.blend')!r})"])
    b([str(d/"conflict.blend"),"--python-exit-code","1","-P",str(R/"scripts/blender_dynamic_qa.py"),"--",j("badqa.json",{"frames":[1],"pairs":[{"a":"Cube","b":"Conflict","policy":"forbid"}],"self":[],"rigs":[]}),str(d/"badqa-result.json")],pass_expected=False)
    assert json.loads((d/"badqa-result.json").read_text())["failures"]
    print("SMOKE PASS: source snapshot, fixed material/clay render, reference metric, sampled topology/BVH, injected contact failure, GLB reimport.")
