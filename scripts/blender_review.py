"""Fixed-camera native Blender render of an EXISTING asset, no modeling or saving.
Config: {"frame":1, "center_m":[0,0,1], "ortho_width_m":1.8,"size":[800,1000],
"angles":{"front":[0,0],"side":[90,0],"rear":[180,0]},"clay":true,
"samples":32,"device":"CPU","denoise":false}. Retains existing light/world/exposure/pose.
Output directory must not exist. One separate in-memory gray-material pass.
"""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
def run(config,directory):
    cfg=json.loads(Path(config).read_text(encoding="utf8"));out=Path(directory);out.mkdir(parents=True,exist_ok=False)
    sc=bpy.context.scene;sc.frame_set(int(cfg["frame"]),subframe=float(cfg.get("subframe",0)))
    sc.render.engine="CYCLES";sc.cycles.device=cfg.get("device","CPU");sc.cycles.samples=int(cfg.get("samples",32));sc.cycles.use_denoising=bool(cfg.get("denoise",False))
    sc.render.resolution_x,sc.render.resolution_y=map(int,cfg["size"]);sc.render.resolution_percentage=100;sc.render.image_settings.file_format="PNG"
    camera=bpy.data.cameras.new("TemporaryQA");obj=bpy.data.objects.new("TemporaryQA",camera);sc.collection.objects.link(obj);sc.camera=obj
    camera.type="ORTHO";camera.ortho_scale=float(cfg["ortho_width_m"]);camera.clip_start=.001;camera.clip_end=100
    c=Vector(cfg["center_m"]);radius=max(3,camera.ortho_scale*2)
    def take(prefix):
        for name,(az,el) in cfg["angles"].items():
            if not name.replace("_","").isalnum():raise ValueError("unsafe angle name")
            a,b=math.radians(az),math.radians(el);direction=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
            obj.location=c+radius*direction;obj.rotation_euler=(-direction).to_track_quat("-Z","Y").to_euler()
            sc.render.filepath=str(out/(prefix+name+".png"));bpy.ops.render.render(write_still=True)
    take("material_")
    if cfg.get("clay",True):
        # Use View Layer override, not permanent material replacement.
        m=bpy.data.materials.new("TemporaryClayQA");m.diffuse_color=(.5,.5,.5,1);m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(.5,.5,.5,1);bs.inputs["Roughness"].default_value=.72
        for layer in sc.view_layers:layer.material_override=m
        take("clay_")
    (out/"camera_contract.json").write_text(json.dumps(cfg,indent=2),encoding="utf8")
if __name__=="__main__":run(*sys.argv[sys.argv.index("--")+1:])
