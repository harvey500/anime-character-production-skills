"""Library function for Codex-generated Blender modules. No project-specific assets or presets.
Import into a task-specific Blender script and pass authored profiles/curves in mm.
"""
import sys
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from geometry_core import profile,sweep_sections,quad_grid

def make_mesh(collection,name,verts_mm,faces,material=None,loop_uv=None,role=None):
    verts=np.asarray(verts_mm,dtype=float)
    if verts.ndim!=2 or verts.shape[1]!=3 or not np.isfinite(verts).all():raise ValueError("bad mesh coordinates")
    data=bpy.data.meshes.new(name);data.from_pydata((verts*.001).tolist(),[],faces)
    if data.validate(verbose=False):raise ValueError("mesh required invalid-data correction; inspect source")
    if material:data.materials.append(material)
    data.polygons.foreach_set("use_smooth",np.ones(len(data.polygons),dtype=bool))
    if loop_uv is not None:
        uv=np.asarray(loop_uv,dtype=np.float32)
        if uv.shape!=(len(data.loops),2):raise ValueError("one UV pair per loop required")
        layer=data.uv_layers.new(name="UVMap");layer.data.foreach_set("uv",uv.ravel())
    data.update();obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    if role:obj["semantic_role"]=role
    return obj

def make_lock(collection,name,points_mm,width_mm,depth_mm,preferred_normals,material=None,segments=24):
    """A single independently editable authored lock; does not generate a hairstyle."""
    coords,faces,uv=sweep_sections(points_mm,width_mm,depth_mm,preferred_normals,segments)
    return make_mesh(collection,name,coords,faces,material,uv,"hair_lock")

def make_section_shell(collection,name,stations,section_table,material=None,segments=64,closed=False):
    """Superellipse cross-section shell. station rows z, center_x, center_y, rx, ry, exponent.
    Caller controls semantic apertures, caps and stitching; no universal anatomy assumptions.
    """
    vals=profile(section_table,stations);cx,cy,rx,ry,power=vals.T
    if np.any(rx<=0) or np.any(ry<=0) or np.any(power<=0):raise ValueError("section radii/exponent must be positive")
    theta=np.linspace(0,2*np.pi,segments,endpoint=False)
    cs,sn=np.cos(theta),np.sin(theta)
    x=cx[:,None]+rx[:,None]*np.sign(cs)*np.abs(cs)**power[:,None]
    y=cy[:,None]+ry[:,None]*np.sign(sn)*np.abs(sn)**power[:,None]
    z=np.broadcast_to(np.asarray(stations)[:,None],x.shape)
    xyz=np.stack([x,y,z],axis=-1).reshape(-1,3);faces=quad_grid(len(stations),segments,True).tolist()
    if closed:faces+=[list(reversed(range(segments))),list(range((len(stations)-1)*segments,len(stations)*segments))]
    return make_mesh(collection,name,xyz,faces,material,role="section_shell")
