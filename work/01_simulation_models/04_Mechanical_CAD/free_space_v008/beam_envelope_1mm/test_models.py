import unittest
import numpy as np
from dataclasses import replace
from parameters import BeamParameters
from spectrometer_model import (prescription,reference_prescription,spectral_rays,optical_solids,
    check_obstructions,check_surface_contacts,input_ray,caf2_index)

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=BeamParameters(); cls.q=prescription(cls.b)
        cls.r=spectral_rays(cls.q,cls.b,.711)
        cls.solids=optical_solids(cls.q,cls.b)

    def test_finite_spherical_reflection_and_fold(self):
        self.assertLess(max(r['camera_reflection_residual'] for r in self.r),1e-12)
        self.assertLess(max(r['fold_reflection_residual'] for r in self.r),1e-12)

    def test_all_hits_on_actual_cad_faces(self):
        self.assertEqual(check_surface_contacts(self.r,self.solids)['failures'],[])

    def test_no_unintended_solid_along_chief_paths(self):
        self.assertEqual(check_obstructions(self.r[::9],self.solids)['failures'],[])

    def test_all_sampled_images_on_detector(self):
        self.assertTrue(all(r['inside_active_area'] for r in self.r))

    def test_grating_equation(self):
        self.assertLess(max(r['grating_equation_residual'] for r in self.r),1e-12)

    def test_mirror_front_normals(self):
        for r in self.r:
            p=r['points']
            for index,key in [(2,'collimator_normal'),(8,'camera_normal')]:
                self.assertLess(np.dot(p[index]-p[index-1],r[key]),0)

    def test_cad_solids(self):
        self.assertTrue(all(s.isValid() and s.Volume()>0 for s in self.solids.values()))

    def test_internal_optical_bodies_do_not_overlap(self):
        for i,(name,a) in enumerate(self.solids.items()):
            for other,b in list(self.solids.items())[i+1:]:
                self.assertLess(a.intersect(b).Volume(),1e-7,(name,other))

    def test_material_range_guard(self):
        with self.assertRaises(ValueError): caf2_index(200.)

    def test_old_layout_fails_clearance_regression(self):
        # Correct mirror surfaces but original bad relative placement: detector
        # and solid tests MUST still detect the input branch crossing dispersers.
        b=replace(self.b,spec_collimator_x_mm=60.,spec_prism_center_mm=(-10.,-20.,135.),spec_camera_target_mm=(-45.,15.,25.),spec_prism_to_grating_mm=52.)
        q=reference_prescription(b); r=spectral_rays(q,b)
        bad=check_obstructions(r[:1],optical_solids(q,b))['failures']
        self.assertTrue({'PRISM','GRATING'}.issubset({f['solid'] for f in bad}))

    def test_fold_45_degree_incidence_and_90_degree_turn(self):
        self.assertAlmostEqual(self.q['fold_incidence_deg'],45.,places=10)
        self.assertAlmostEqual(self.q['folded_input_path_mm'],400.,places=10)
        p=self.q
        self.assertAlmostEqual(np.dot(p['fold']-p['slit'],p['collimator']-p['fold']),0.,places=9)

    def test_downstream_rigid_rotation(self):
        r=self.q['downstream_rotation_from_reference']
        np.testing.assert_allclose(r.T@r,np.eye(3),atol=1e-12)
        self.assertAlmostEqual(np.linalg.det(r),1.,places=12)
        ref=reference_prescription(self.b)
        keys=('collimator','prism_center','grating','detector_mirror','detector_center')
        for a in keys:
            for z in keys:
                self.assertAlmostEqual(np.linalg.norm(ref[a]-ref[z]),np.linalg.norm(self.q[a]-self.q[z]),places=9)

class BundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from build_models import build_assembly,load_parameters,BASE_BUILD
        from external_rays import generate
        cls.b=BeamParameters()
        cls.p=replace(load_parameters(BASE_BUILD/'parameters_resolved.json'),illumination_diameter_mm=2*cls.b.illumination_radius_mm)
        cls.model=build_assembly(cls.p)
        cls.rays,cls.failures=generate(cls.model,cls.p,cls.b)

    def test_true_one_mm_illumination_aperture(self):
        from external_rays import local
        self.assertEqual(self.failures,[])
        self.assertAlmostEqual(self.p.illumination_diameter_mm,1.)
        cloud=[local(self.model.get('ILLUM_AP').pose,r['illumination'][2])[:2] for r in self.rays if r['family'].startswith('illumination')]
        self.assertLessEqual(np.max(np.linalg.norm(cloud,axis=1)),.500001)
        self.assertGreater(np.ptp(np.asarray(cloud)[:,0]),.99)

    def test_nominal_wafer_footprint_and_finite_source_spread(self):
        onaxis=np.array([r['illumination'][-1][:2] for r in self.rays if r['family']=='illumination_boundary'])
        finite=np.array([r['illumination'][-1][:2] for r in self.rays if r['family'].startswith('illumination')])
        self.assertTrue(np.all(np.abs(np.ptp(onaxis,axis=0)-1.)<.005))
        self.assertTrue(np.all(np.ptp(finite,axis=0)>np.ptp(onaxis,axis=0)))
        self.assertAlmostEqual(self.p.roi_diameter_mm,.2)
        self.assertAlmostEqual(self.p.field_stop_diameter_mm,.05)

    def test_real_aperture_clipping_not_just_display_resize(self):
        from external_rays import trace_illumination
        with self.assertRaisesRegex(ValueError,'aperture clipped'):
            trace_illumination(self.model,self.p,(.8,0))

if __name__=='__main__': unittest.main()
