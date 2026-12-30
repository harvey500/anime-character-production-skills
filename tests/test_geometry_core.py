import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from geometry_core import *
class TestGeometry(unittest.TestCase):
    def test_monotonic_profile(self):
        t=[[0,0],[1,3],[2,4],[4,4.5]];x=np.linspace(0,4,150);y=profile(t,x)[:,0]
        self.assertTrue(np.all(np.diff(y)>=-1e-10));np.testing.assert_allclose(profile(t,[0,1,2,4]).ravel(),[0,3,4,4.5])
    def test_stations(self):
        with self.assertRaises(ValueError):profile([[1,4],[0,0]],[.5])
    def test_hermite(self):
        p=[[0,0,0],[1,1,0],[3,2,0]]
        np.testing.assert_allclose(hermite_path(p,[0,.5,1]),p)
    def test_frames_and_seams(self):
        p=hermite_path([[0,0,0],[0,0,1],[0,1,2],[1,2,3]],np.linspace(0,1,30))
        t,x,z=transported_frames(p,[0,-1,0]);np.testing.assert_allclose(np.sum(t*x,axis=1),0,atol=1e-10)
        self.assertTrue(np.all(np.sum(x[1:]*x[:-1],axis=1)>0))
        v,f,uv=sweep_sections(p,.2,.1,[0,-1,0],12)
        self.assertEqual(len(v),360);self.assertEqual(sum(map(len,f)),len(uv));self.assertEqual(len(f),29*12+2)
        self.assertTrue(np.any(uv[:,0]==1))
    def test_panel(self):
        ids,w=bilinear_map((2,2),np.array([.5]),np.array([.5]))
        self.assertAlmostEqual(float(w.sum()),1)
        x=np.array([[1,0],[0,1],[0,1],[1,0]],float);out=transfer(x,ids,w)
        np.testing.assert_allclose(out,[[.5,.5]]);np.testing.assert_allclose(out.sum(axis=1),[1])
    def test_inverse_skin(self):
        m=np.broadcast_to(np.eye(4),(3,2,4,4)).copy();m[1,:,0,3]=2;m[2,:,1,3]=-5
        coords=np.array([[1,2,3],[6,4,-2]],float);target=np.einsum("tvij,vj->tvi",m[:,:,:3,:3],coords)+m[:,:,:3,3]
        v,res=fit_bind_space(m,target);np.testing.assert_allclose(v,coords);self.assertLess(res.max(),1e-10)
    def test_singular(self):
        m=np.broadcast_to(np.eye(4),(1,1,4,4)).copy();m[:,:,0,0]=0
        with self.assertRaises(ValueError):fit_bind_space(m,np.zeros((1,1,3)))
    def test_curvature(self):
        angle=np.linspace(0,np.pi/2,30);p=np.column_stack([np.cos(angle),np.sin(angle),angle*0.01]);r=np.ones((30,2))*1.4
        new,f=curvature_radius_limit(p,r)
        self.assertTrue(np.all(new<=r));self.assertTrue(np.any(f<1))
if __name__=="__main__":unittest.main()
