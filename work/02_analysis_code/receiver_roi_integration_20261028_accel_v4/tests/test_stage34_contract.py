import sys
import unittest
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'code'))
import run_stage34 as p

class Stage34ContractTests(unittest.TestCase):
    def test_package_and_predecessor_are_explicit(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn("ident.get('package_version')!=VERSION",src)
        self.assertIn("PREV='v4r12'",src)
        self.assertIn('P2_anchors_complete',src)
    def test_receiver_gram_uses_shared_polar_quadrature(self):
        src=(BASE/'code/receiver_fourf.py').read_text(encoding='utf-8')
        self.assertIn('def receiver_path_gram_polar',src)
        self.assertIn("cross=xp.einsum('ripq,rjpq,q->rij'",src)
        self.assertIn('gram=(cross+cross.conj().transpose(0,2,1))*0.5',src)
    def test_sample_and_reference_detector_order_is_separate(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn('det.apply(xp.asarray(raws,dtype=xp.float64))',src)
        self.assertIn('det.apply(xp.asarray(rawr,dtype=xp.float64))',src)
        self.assertIn('ratio=sample_det/reference_det',src)
    def test_holdouts_and_local_field_interpolation_are_declared(self):
        self.assertEqual(len(p.HOLDOUTS),8)
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn('local4(self.w,w)',src)
        self.assertIn('complete_holdout_gate_failed',src)
        self.assertIn('maxhold<=2e-5',src)
    def test_response_matrix_accumulates_on_one_array_backend(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn('response=xp.zeros((5,5)',src)
        self.assertIn('response[:,si]=ps/pin',src)
        self.assertNotIn('response[:,si]=xp.asnumpy(ps)',src)
    def test_raster_calibration_diagnostic_uses_sample_medium_index(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn('return_maps=True,',src)
        self.assertIn('defocus_image_m=case.get(\'defocus_m\',0.),n_phase=float(base.nr)',src)
    def test_spatial_metrics_are_flattened_as_source_by_channel_grid(self):
        import numpy as np
        sm=[[{'centroid_error_m':[i,j], 'outside_core_positive_flux_fraction':i*5+j}
             for j in range(5)] for i in range(5)]
        cent,leak=p.flatten_spatial_metrics(sm)
        self.assertEqual(cent.shape,(25,2))
        self.assertEqual(leak.shape,(25,))
        self.assertTrue(np.array_equal(cent[7],[1,2]))
        self.assertEqual(float(leak[7]),7.0)
        with self.assertRaisesRegex(ValueError,'5 source positions by 5 receiver channels'):
            p.flatten_spatial_metrics(sm[:4])

    def test_shared_jones_transform_matches_generic_path(self):
        import numpy as np
        from receiver_fourf import receiver_path_gram_polar, channel_jones_are_common
        class DirectNUFFT:
            def nufft2d3(self,x,y,c,s,t,*,isign,eps,nthreads):
                phase=np.exp(1j*isign*(x[:,None]*s[None,:]+y[:,None]*t[None,:]))
                return c @ phase
        def disk(radius,radial,azimuthal):
            a=np.arange(azimuthal)*2*np.pi/azimuthal
            r=(np.arange(radial)+0.5)/radial*radius
            rr,aa=np.meshgrid(r,a,indexing='ij')
            qx=(rr*np.cos(aa)).ravel();qy=(rr*np.sin(aa)).ravel()
            weights=np.full(qx.size,np.pi*radius*radius/qx.size,dtype=np.float64)
            return qx,qy,weights
        rng=np.random.default_rng(93017)
        side=1.6e-3;axis=(np.arange(8)-4)*side/8
        xx,yy=np.meshgrid(axis,axis)
        cavity={'x':xx,'y':yy,'side':side,'dx':side/8,'k':0.0,'nr':1.46}
        fields=(rng.normal(size=(13,2,8,8))+1j*rng.normal(size=(13,2,8,8))).astype(np.complex128)
        centers=np.array([[0,0],[-250e-6,0],[250e-6,0],[0,-250e-6],[0,250e-6]],dtype=np.float64)
        settings={'f2_m':0.2032,'f3_m':0.0508,'pupil_diameter_m':5.08e-3,'image_side_na':0.05,'chief_direction_cosines_xy':(0.0017453283659741839,0.)}
        spatial={'pupil_radial':2,'pupil_azimuthal':4,'roi_radial':2,'roi_azimuthal':4}
        transform=DirectNUFFT()
        for wavelength in (200.,400.,600.):
            cavity['k']=2*np.pi/(wavelength*1e-9)
            common=np.broadcast_to(np.array([[0.8+0.1j,0],[0,0.7-0.2j]],dtype=np.complex128),(5,2,2)).copy()
            kw=dict(settings=settings,spatial=spatial,channel_jones=common,fiber_diameter_m=50e-6,n_phase=1.46)
            self.assertTrue(channel_jones_are_common(np,common))
            generic=receiver_path_gram_polar(np,transform,disk,cavity,fields,wavelength,centers,**kw,_force_general_transform=True)
            shared=receiver_path_gram_polar(np,transform,disk,cavity,fields,wavelength,centers,**kw)
            scale=max(float(np.max(np.abs(generic))),1e-300)
            self.assertLessEqual(float(np.max(np.abs(generic-shared)))/scale,1e-10)
            self.assertTrue(np.allclose(shared,shared.conj().transpose(0,2,1),rtol=0,atol=1e-12*scale))
            distinct=common.copy();distinct[3,0,1]=0.125+0.02j
            kw['channel_jones']=distinct
            self.assertFalse(channel_jones_are_common(np,distinct))
            generic=receiver_path_gram_polar(np,transform,disk,cavity,fields,wavelength,centers,**kw,_force_general_transform=True)
            fallback=receiver_path_gram_polar(np,transform,disk,cavity,fields,wavelength,centers,**kw)
            self.assertTrue(np.array_equal(generic,fallback))

    def test_comparison_respects_native_loader_four_value_interface(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn('_,meta,env,dx=load_native(root,manifest,w)',src)
        self.assertNotIn('env,meta,dx=load_native(root,manifest,w)',src)

    def test_direct_receiver_result_is_validated_as_five_power_array(self):
        import numpy as np
        expected=np.arange(1,6,dtype=np.float64)
        self.assertTrue(np.array_equal(p.require_roi_power_vector(np, expected, 'test'), expected))
        with self.assertRaisesRegex(ValueError, 'five finite nonnegative ROI powers'):
            p.require_roi_power_vector(np, {'roi_power': np.ones(5)}, 'test')
        with self.assertRaisesRegex(ValueError, 'five finite nonnegative ROI powers'):
            p.require_roi_power_vector(np, np.ones(4), 'test')
        with self.assertRaisesRegex(ValueError, 'five finite nonnegative ROI powers'):
            p.require_roi_power_vector(np, np.array([1,1,1,1,np.nan]), 'test')

    def test_comparison_uses_array_return_not_dictionary_key(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertNotIn("receiver_power_polar(xp,tr,eq.disk,context,coherent_return_field(xp,paths,c.phi),w,ROI_CENTERS,**kw)['roi_power']", src)
        self.assertIn('require_roi_power_vector(xp,receiver_power_polar(',src)
        self.assertIn('max_rel=max(max_rel,grel)',src)
        self.assertIn('max_closure=max(max_closure,e0,e1)',src)

    def test_cached_node_checks_phi_and_wavelength_arrays(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        self.assertIn("'base_phi','wavelength_nm'",src)
        self.assertIn('cached spectral node case/wavelength binding mismatch',src)
        self.assertIn('not np.isfinite(phi_array).all()',src)

    def test_cache_importer_creates_destination_selection_parent(self):
        src=(BASE/'code/prepare_accel_resume.py').read_text(encoding='utf-8')
        self.assertIn('destination.parent.mkdir(parents=True,exist_ok=True)',src)
        self.assertIn('selection_hash=preserve_selection(selection,destination)',src)

    def test_cache_importer_binds_new_version_to_its_manifest(self):
        src=(BASE/'code/prepare_accel_resume.py').read_text(encoding='utf-8')
        self.assertIn("ni.get('package_version')!=nm.get('version')",src)
        self.assertNotIn("ni.get('package_version')!='v4r18_accel_v1'",src)

    def test_spectrum_gap_comes_from_merged_generation_config(self):
        import run_stage34 as r
        self.assertAlmostEqual(r.spectrum_gap_m({'case':{'gap_um':100.0}}),100e-6)
        with self.assertRaises(ValueError):r.spectrum_gap_m({'case':{'gap_um':0.0}})

    def test_calibration_selection_does_not_access_truth(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        selector=src[src.index('def select_cases'):src.index('def cached')]
        self.assertNotIn('config.json',selector)
        self.assertNotIn('truth_parameters',selector.lower())
        self.assertIn("'A_star'",selector)
        self.assertIn("'A_bad'",selector)

if __name__=='__main__':unittest.main()
