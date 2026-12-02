import sys,unittest
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[2]/'free_space_v003'/'stage04'))
from parameters import BeamParameters
from spectrometer_proxy import caf2_index,prescription,spectral_rays
from cad_geometry import prism,vec,cone
from external_rays import refraction,reflection,unit

class TestBeamModel(unittest.TestCase):
    def test_snell_reversibility(self):
        d=unit((.2,.1,1)); n=np.array((0.,0.,1.))
        into=refraction(d,n,1,1.47)
        back=refraction(-into,n,1.47,1)
        np.testing.assert_allclose(back,-d,atol=1e-12)
    def test_reflection_involution(self):
        d=unit((.3,.2,1)); n=unit((1,.1,-1))
        np.testing.assert_allclose(reflection(reflection(d,n),n),d,atol=1e-12)
    def test_material_range_guard(self):
        self.assertTrue(1.44<caf2_index(400)<1.45)
        with self.assertRaises(ValueError): caf2_index(200)
    def test_folded_focal_length(self):
        b=BeamParameters(); q=prescription(b)
        total=np.linalg.norm(q['slit']-q['fold'])+np.linalg.norm(q['collimator']-q['fold'])
        self.assertAlmostEqual(total,400,places=9)
    def test_prism_geometry_matches_refraction_planes(self):
        b=BeamParameters(); q=prescription(b); s=prism(q,b)
        self.assertTrue(s.isValid())
        for r in spectral_rays(q,b):
            for i,j in [(1,2),(4,5)]: self.assertTrue(s.isInside(vec((r['points'][i]+r['points'][j])/2),1e-6))
    def test_echelle_order_image(self):
        b=BeamParameters(); q=prescription(b); rays=spectral_rays(q,b)
        self.assertEqual(len(rays),12)
        self.assertTrue(all(r['inside_active_area'] for r in rays))
        self.assertLess(max(abs(r['grating_equation_residual']) for r in rays),1e-12)
        centres=[r['detector_xy_mm'] for r in rays if r['fraction']==0]
        self.assertGreater(np.ptp(np.array(centres)[:,1]),5.)
    def test_display_cones_valid(self):
        for r1,r2 in [(0,2),(2,2),(2,.025)]: self.assertTrue(cone((0,0,0),(0,0,100),r1,r2).isValid())

if __name__=='__main__': unittest.main()
