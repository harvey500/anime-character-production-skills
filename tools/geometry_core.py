"""Reusable mathematical kernels extracted/generalized from a successful character workflow.
No character-specific coordinates, meshes, or third-party skill code.
All inputs use a caller-declared consistent unit. No Blender dependency.
"""
import numpy as np

def unit(a):
    a=np.asarray(a,dtype=float); norm=np.linalg.norm(a,axis=-1,keepdims=True)
    if np.any(norm<1e-12):raise ValueError("zero vector")
    return a/norm

def smoothstep(a,b,x):
    if a==b:raise ValueError("a and b must differ")
    t=np.clip((np.asarray(x)-a)/(b-a),0.,1.);return t*t*(3-2*t)

def profile(table, heights):
    """Shape-preserving interpolation of authored cross-sections (first column = station).
    Retains extrema; reject unordered stations rather than silently reorder design data.
    Generic form of the original monotone profile method.
    """
    a=np.asarray(table,dtype=float)
    if a.ndim!=2 or len(a)<2 or a.shape[1]<2 or not np.isfinite(a).all():raise ValueError("bad profile table")
    xp,yp=a[:,0],a[:,1:];l=np.diff(xp)
    if np.any(l<=0):raise ValueError("stations must be strictly increasing")
    dx=np.diff(yp,axis=0)/l[:,None];d=np.zeros_like(yp);d[0]=dx[0];d[-1]=dx[-1]
    same=dx[:-1]*dx[1:]>0;den=dx[:-1]+dx[1:]
    hm=np.zeros_like(den);np.divide(2*dx[:-1]*dx[1:],den,out=hm,where=same)
    d[1:-1]=hm
    q=np.clip(np.asarray(heights,dtype=float),xp[0],xp[-1]);i=np.clip(np.searchsorted(xp,q,side="right")-1,0,len(l)-1)
    t=((q-xp[i])/l[i])[...,None];s=1-t
    return yp[i]*s*s*(1+2*t)+yp[i+1]*t*t*(1+2*s)+l[i][...,None]*s*t*(d[i]*s-d[i+1]*t)

def hermite_path(points,q):
    """Interpolate authored path points with centered endpoint tangents."""
    a=np.asarray(points,dtype=float)
    if a.ndim!=2 or len(a)<2 or not np.isfinite(a).all():raise ValueError("invalid control points")
    u=np.clip(np.asarray(q,dtype=float),0,1)*(len(a)-1);i=np.minimum(u.astype(int),len(a)-2)
    b,c=a[i],a[i+1];v0=(c-a[np.maximum(0,i-1)])*.5;v1=(a[np.minimum(len(a)-1,i+2)]-b)*.5
    t=(u-i)[...,None];return b+(v0+((c-b)*3-2*v0-v1+((b-c)*2+v0+v1)*t)*t)*t

def quad_grid(rows,cols,wrap=False,flip=False):
    if rows<2 or cols<2:raise ValueError("grid too small")
    a=np.arange(rows*cols).reshape(rows,cols)
    if wrap:a=np.hstack([a,a[:,:1]])
    f=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],axis=2).reshape(-1,4)
    return f[:,::-1] if flip else f

def transported_frames(points, normals):
    """Parallel-transport biased toward an artist-authored preferred normal.
    Prevent frame flips at inflections; caller checks centerline regularity and intersections.
    """
    pts=np.asarray(points,float)
    if pts.ndim!=2 or pts.shape[1]!=3 or len(pts)<3 or not np.isfinite(pts).all():raise ValueError("invalid path")
    if np.any(np.linalg.norm(np.diff(pts,axis=0),axis=1)<1e-9):raise ValueError("duplicate stations")
    tan=unit(np.gradient(pts,axis=0));ref=np.broadcast_to(np.asarray(normals,float),pts.shape)
    axes=[]
    for i,t in enumerate(tan):
        raw=np.cross(t,ref[i])
        if np.linalg.norm(raw)<1e-10:
            if i:raw=axes[-1]-t*np.dot(axes[-1],t)
            else:
                helper=np.eye(3)[int(np.argmin(np.abs(t)))];raw=np.cross(t,helper)
        x=unit(raw)
        if i:
            old=axes[-1]-t*np.dot(axes[-1],t)
            if np.linalg.norm(old)>1e-10:
                old=unit(old)
                if np.dot(x,old)<0:x=-x
                x=unit(.62*x+.38*old)
        axes.append(x)
    x=np.asarray(axes);z=unit(np.cross(x,tan))
    return tan,x,z

def sweep_sections(points,width,depth,normals,segments=24,closed=True):
    """Sweep editable oval sections along authored path. Returns vertices/quads/loop UVs.
    Explicit per-loop seam UV keeps the wrapped chart continuous. No fixed hairstyle.
    """
    pts=np.asarray(points,float);w=np.broadcast_to(np.asarray(width,float),(len(pts),));h=np.broadcast_to(np.asarray(depth,float),(len(pts),))
    if segments<6 or np.any(w<=0) or np.any(h<=0):raise ValueError("positive radii and >=6 segments required")
    _,x,z=transported_frames(pts,normals)
    phi=np.linspace(-np.pi,np.pi,segments,endpoint=False)
    v=pts[:,None,:]+x[:,None,:]*np.sin(phi)[None,:,None]*w[:,None,None]+z[:,None,:]*np.cos(phi)[None,:,None]*h[:,None,None]
    faces=quad_grid(len(pts),segments,True).tolist();uv=[]
    for i in range(len(pts)-1):
        for j in range(segments):
            uv += [(j/segments,i/(len(pts)-1)),((j+1)/segments,i/(len(pts)-1)),((j+1)/segments,(i+1)/(len(pts)-1)),(j/segments,(i+1)/(len(pts)-1))]
    if closed:
        cap0=list(reversed(range(segments)));cap1=list(range((len(pts)-1)*segments,len(pts)*segments));faces += [cap0,cap1]
        uv += [(float(.5+.5*np.cos(phi[j])),float(.5+.5*np.sin(phi[j]))) for j in list(reversed(range(segments)))+list(range(segments))]
    return v.reshape(-1,3),faces,np.asarray(uv)

def curvature_radius_limit(points,radii,safety=.7):
    """Local fold guard inspired by sweep-curvature repair; does not replace BVH audit."""
    p=np.asarray(points,float);r=np.asarray(radii,float)
    if r.ndim==1:r=r[:,None]
    if len(r)!=len(p) or np.any(r<=0) or not 0<safety<1:raise ValueError("invalid radii/safety")
    t=unit(np.gradient(p,axis=0));ds=np.linalg.norm(np.gradient(p,axis=0),axis=1)
    k=np.linalg.norm(np.gradient(t,axis=0),axis=1)/np.maximum(ds,1e-9)
    factor=np.minimum(1.,safety/np.maximum(k*np.max(r,axis=1),1e-9))
    for _ in range(2):factor=np.minimum(factor,.3+.7*np.minimum(np.r_[factor[0],factor[:-1]],np.r_[factor[1:],factor[-1]]))
    return r*factor[:,None],factor

def bilinear_map(old_shape, u, v):
    """Shared structured-panel interpolation record for geometry, per-vertex weights and keys.
    UV seams require a separate per-corner chart; don't interpolate across seams.
    u/v are continuous old-grid coordinates, in [0, cols-1] and [0, rows-1].
    """
    nr,nc=old_shape;u=np.asarray(u,float);v=np.asarray(v,float)
    if nr<2 or nc<2 or u.shape!=v.shape or np.any(u<0) or np.any(u>nc-1) or np.any(v<0) or np.any(v>nr-1):raise ValueError("bad panel stations")
    ii=np.minimum(np.floor(u).astype(int),nc-2);jj=np.minimum(np.floor(v).astype(int),nr-2)
    x=u-ii;y=v-jj;base=jj*nc+ii
    ids=np.stack([base,base+1,base+nc+1,base+nc],axis=-1);coeff=np.stack([(1-x)*(1-y),x*(1-y),x*y,(1-x)*y],axis=-1)
    return ids,coeff

def transfer(values,ids,coeff):
    a=np.asarray(values);w=np.asarray(coeff)
    if a.ndim==1:return np.sum(a[ids]*w,axis=-1)
    return np.sum(a[ids]*w[...,None],axis=-2)

def fit_bind_space(matrices, targets, condition_limit=1e8):
    """Inverse skinning least-squares fit from several POSED samples.
    Input T×V×4×4 weighted affine skinning matrices and T×V×3 targets.
    Returns V×3 bind-space solution and per-vertex frame residuals in the input units.
    Never accept singular fits or residuals without a project-defined tolerance.
    """
    m=np.asarray(matrices,float);q=np.asarray(targets,float)
    if m.ndim!=4 or m.shape[2:]!=(4,4) or q.shape!=m.shape[:2]+(3,) or not np.isfinite(m).all() or not np.isfinite(q).all():raise ValueError("invalid sample arrays")
    if not np.allclose(m[:,:,3,:],[0,0,0,1]):raise ValueError("nonaffine skinning matrices")
    R,P=m[:,:,:3,:3],m[:,:,:3,3]
    lhs=np.einsum("tvji,tvjk->vik",R,R);rhs=np.einsum("tvji,tvj->vi",R,q-P)
    condition=np.linalg.cond(lhs)
    if np.any(~np.isfinite(condition)) or np.any(condition>condition_limit):raise ValueError("ill-conditioned inverse fit")
    bind=np.linalg.solve(lhs,rhs[:,:,None])[:,:,0]
    pred=np.einsum("tvij,vj->tvi",R,bind)+P
    return bind,np.linalg.norm(pred-q,axis=-1)
