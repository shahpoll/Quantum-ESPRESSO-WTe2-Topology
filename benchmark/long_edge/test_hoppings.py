"""Numerical controls for translation weights, boundary direction and layer weights."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from analyze import profiles, read_hoppings, ribbon_matrix, spectrum

class RibbonTests(unittest.TestCase):
    def test_ws_translations_and_weights(self):
        with TemporaryDirectory() as temp:
            hr, ws = [Path(temp)/s for s in ("hr","ws")]
            hr.write_text("test\n1\n3\n1 2 2\n0 0 0 1 1 0.4 0\n1 0 0 1 1 2 0\n-1 0 0 1 1 2 0\n")
            ws.write_text("use_ws_distance=.true.\n0 0 0 1 1\n1\n0 0 0\n1 0 0 1 1\n2\n0 0 0\n1 0 0\n-1 0 0 1 1\n2\n0 0 0\n-1 0 0\n")
            h=read_hoppings(hr,ws)
            q=np.array([0,.08,.25])
            np.testing.assert_allclose(spectrum(h,np.column_stack((q,0*q)))[:,0],
                                       .4+np.cos(2*np.pi*q)+np.cos(4*np.pi*q))
    def test_decaying_state_survives_in_a_projected_gap(self):
        # Two-orbital dimer chain open along x. Periodicity along y shifts the entire spectrum.
        intracell, intercell = 0.3, 1.0
        q = 0.17
        onsite = np.array([[0.,intracell],[intracell,0.]])
        step = np.array([[0.,0.],[intercell,0.]])
        y = 0.12*np.eye(2)
        hops = {(0,0):onsite,(1,0):step,(-1,0):step.T,(0,1):y,(0,-1):y}
        mid = 0.24*np.cos(2*np.pi*q)
        bulk = spectrum(hops,[(k,q) for k in np.arange(64)/64])
        np.testing.assert_allclose([bulk[:,0].max(),bulk[:,1].min()],[mid-.7,mid+.7])
        for width in (24,40):
            val,vec = np.linalg.eigh(ribbon_matrix(hops,q,width,np.array([0,0])))
            ids = abs(val-mid)<1e-7
            self.assertEqual(ids.sum(),2)
            p = profiles(val[ids],vec[:,ids],width)
            self.assertTrue(np.all(np.maximum(p[:3].sum(axis=0),p[-3:].sum(axis=0))>.99))
            self.assertTrue(np.all(p[width//3:width-width//3].sum(axis=0)<1e-7))

    def test_long_edge_and_degenerate_profiles(self):
        eye=np.eye(2)
        h={(0,0):np.zeros((2,2)),(1,0):eye,(-1,0):eye,(0,1):2*eye,(0,-1):2*eye}
        mat=ribbon_matrix(h,.25,9,np.array([0,0]))
        expected=np.sort(np.tile(2*np.cos(np.pi*np.arange(1,10)/10),2))
        np.testing.assert_allclose(np.linalg.eigvalsh(mat),expected,atol=1e-12)
        v=np.zeros((9*2,2))
        v[0]=[1,1]
        v[-1]=[1,-1]
        p=profiles(np.zeros(2),v/np.sqrt(2),9)
        np.testing.assert_allclose(np.sort(p[0]),[0,1],atol=1e-12)
        np.testing.assert_allclose(np.sort(p[-1]),[0,1],atol=1e-12)

if __name__=="__main__":
    unittest.main()
