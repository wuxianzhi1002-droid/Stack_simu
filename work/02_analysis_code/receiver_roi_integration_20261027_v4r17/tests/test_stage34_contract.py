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

    def test_calibration_selection_does_not_access_truth(self):
        src=(BASE/'code/run_stage34.py').read_text(encoding='utf-8')
        selector=src[src.index('def select_cases'):src.index('def cached')]
        self.assertNotIn('config.json',selector)
        self.assertNotIn('truth_parameters',selector.lower())
        self.assertIn("'A_star'",selector)
        self.assertIn("'A_bad'",selector)

if __name__=='__main__':unittest.main()
