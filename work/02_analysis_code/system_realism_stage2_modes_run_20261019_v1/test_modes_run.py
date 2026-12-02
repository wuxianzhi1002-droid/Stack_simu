"""Local configuration/quadrature/cache semantics; not an optical forward."""
from pathlib import Path
import importlib.util
import json
import unittest
import numpy as np
import mode_run as run

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location('frozen_modes', HERE.parent/'system_realism_stage2_modes_20261019_v1/mode_tables.py')
modes = importlib.util.module_from_spec(spec); spec.loader.exec_module(modes)


class Contracts(unittest.TestCase):
    def setUp(self):
        self.c = json.loads((HERE/'config.json').read_text())
        self.base = json.loads((HERE.parent/'system_realism_stage2_gpu_pilot_20261019_v2/config.json').read_text())

    def test_same_source_quadrature_and_counts(self):
        for order in [0,3,5,7,9]:
            table = run.points(self.c, order, modes.source_points)
            self.assertEqual(len(table), 1 if order==0 else order**2)
            self.assertAlmostEqual(sum(row['source_probability'] for row in table),1.,places=13)
            mean = sum(row['source_probability']*np.asarray(row['source_xy_m']) for row in table)
            np.testing.assert_allclose(mean,0.,atol=1e-18)

    def test_five_single_factor_designs_and_original_gates(self):
        anchor = self.c['designs'][0]
        self.assertEqual(len(self.c['designs']),5)
        for design in self.c['designs'][1:]:
            self.assertEqual(sum(design[k] != anchor[k] for k in ['focal_length_mm','stop_diameter_mm']),1)
        self.assertEqual(self.c['orders'],[0,3,5,7,9])
        self.assertEqual(self.c['closure_max_abs'],1e-9)
        self.assertEqual(self.c['mode_quadrature_max_abs'],2e-5)
        self.assertFalse(self.c['instrument_on_three_points'])
        self.assertFalse(self.c['fullband_qualified'])

    def test_exact_pilot_config_and_spatial_controls(self):
        path = HERE.parent/'system_realism_stage2_gpu_pilot_20261019_v2/config.json'
        self.assertEqual(run.sha(path),self.c['base_pilot_config_sha256'])
        self.assertEqual(self.base['spatial']['grid'],3072)
        self.assertEqual((self.base['spatial']['pupil_radial'],self.base['spatial']['pupil_azimuthal']),(512,2048))
        self.assertEqual(self.base['spatial']['audit_returns'],12)

    def test_raw_power_sum_not_average_of_ratios(self):
        sample = np.array([[.2,.3],[.4,.7]],dtype=np.float64)
        reference = np.array([[1.,2.],[3.,1.]],dtype=np.float64)
        probability = np.array([.2,.8])
        right = probability@sample/(probability@reference)
        wrong = probability@(sample/reference)
        self.assertGreater(np.max(np.abs(right-wrong)),.01)

    def test_exact_mode_keys_do_not_include_order_weight(self):
        design = self.c['designs'][0]
        direction = modes.ideal_direction([0.,0.],203.2,1.,[.1,0.])
        args = (self.c,self.base,'interior_A',design,200.,[0.,0.],0,direction)
        payload = run.mode_input(*args)
        self.assertNotIn('source_probability',payload)
        self.assertNotIn('order',payload)
        self.assertEqual(run.cache_key(payload),run.cache_key(run.mode_input(*args)))
        different = dict(payload,polarization=1)
        self.assertNotEqual(run.cache_key(payload),run.cache_key(different))


if __name__ == '__main__': unittest.main(verbosity=2)
