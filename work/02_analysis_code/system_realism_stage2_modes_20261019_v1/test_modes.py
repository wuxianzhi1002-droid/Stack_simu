"""Structural/analytic quadrature tests only, no optical propagation/GPU."""
from pathlib import Path
import copy
import json
import unittest
import numpy as np
from mode_tables import source_points, ideal_direction, build_tables

ROOT = Path(__file__).resolve().parents[3]
DESIGN = ROOT / 'work/02_analysis_code/system_realism_stage2_design_20261019_v1/design.json'


class SourceModeContracts(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(DESIGN.read_text(encoding='utf-8'))

    def test_same_gaussian_moments_for_all_registered_orders(self):
        sigma = np.array([100., 180.])*1e-6 / (2*np.sqrt(2*np.log(2)))
        for order in (3, 5, 7, 9):
            rows = source_points(order, [100., 180.])
            x = np.array([r['source_xy_m'] for r in rows])
            w = np.array([r['source_probability'] for r in rows])
            self.assertTrue((w > 0).all())
            self.assertAlmostEqual(w.sum(), 1., places=14)
            np.testing.assert_allclose(w@x, [0., 0.], atol=1e-18, rtol=0)
            np.testing.assert_allclose(w@(x*x), sigma**2, rtol=5e-14, atol=0)
            np.testing.assert_allclose(w@(x**4), 3*sigma**4, rtol=5e-14, atol=0)
            self.assertLess(abs(w@(x[:, 0]*x[:, 1])), 1e-23)

    def test_mode_counts_weights_and_unique_ids(self):
        tables = build_tables(self.c)
        self.assertEqual(len(tables), 20)
        self.assertEqual(sum(t['polarization_modes'] for t in tables), 1640)
        for table in tables:
            modes = table['modes']
            self.assertEqual(len(modes), 2*table['order_per_axis']**2)
            self.assertEqual(len({r['mode_id'] for r in modes}), len(modes))
            self.assertAlmostEqual(sum(r['mode_probability'] for r in modes), 1., places=14)
            for label in (0, 1):
                selected = [r for r in modes if r['mode_id'].endswith(f'_pol{label}')]
                self.assertAlmostEqual(sum(r['mode_probability'] for r in selected), .5, places=14)

    def test_on_axis_source_matches_legacy_chief(self):
        row = ideal_direction([0., 0.], 203.2, 1., [.1, 0.])
        np.testing.assert_array_equal(row['legacy_theta_deg_xy'], [.1, 0.])
        np.testing.assert_array_equal(row['paraxial_delta_angle_rad_xy'], [0., 0.])
        np.testing.assert_allclose(row['air_equivalent_direction_cosines_xy'],
                                   np.sin(np.deg2rad([.1, 0.])), rtol=0, atol=0)

    def test_signed_mapping_and_inverse_f_m_scaling(self):
        a = ideal_direction([100e-6, -180e-6], 203.2, 1., [.1, 0.])
        b = ideal_direction([100e-6, -180e-6], 101.6, 1., [.1, 0.])
        c = ideal_direction([100e-6, -180e-6], 203.2, 2., [.1, 0.])
        delta = np.array(a['paraxial_delta_angle_rad_xy'])
        self.assertLess(delta[0], 0.)
        self.assertGreater(delta[1], 0.)
        np.testing.assert_allclose(b['paraxial_delta_angle_rad_xy'], 2*delta, rtol=0, atol=0)
        np.testing.assert_allclose(c['paraxial_delta_angle_rad_xy'], .5*delta, rtol=0, atol=0)

    def test_changing_stop_does_not_change_source_distribution_or_claim_throughput(self):
        tables = build_tables(self.c)
        anchor = next(t for t in tables if t['design']['id'] == 'f203.2_D1' and t['order_per_axis'] == 9)
        small = next(t for t in tables if t['design']['id'] == 'f203.2_D0.75' and t['order_per_axis'] == 9)
        self.assertEqual(anchor['modes'], small['modes'])
        self.assertFalse(small['stop_throughput_included'])
        self.assertFalse(small['source_spectrum_included'])
        self.assertFalse(small['port_polarization_basis_defined'])
        self.assertTrue(all(not m['RF_port_complex_field_provided'] for m in small['modes']))

    def test_rejects_invalid_inputs_and_threshold_relaxation(self):
        for order, width in [(0, [100., 180.]), (3, [0., 180.]), (3, [np.nan, 180.])]:
            with self.assertRaises(ValueError):
                source_points(order, width)
        with self.assertRaises(ValueError):
            ideal_direction([0., 0.], 203.2, 0., [.1, 0.])
        with self.assertRaises(ValueError):
            ideal_direction([0., 0.], 203.2, 1., [80., 80.])
        c = copy.deepcopy(self.c)
        c['gates']['mode_quadrature_max_abs'] = 1e-3
        with self.assertRaises(ValueError):
            build_tables(c)


if __name__ == '__main__':
    unittest.main()
