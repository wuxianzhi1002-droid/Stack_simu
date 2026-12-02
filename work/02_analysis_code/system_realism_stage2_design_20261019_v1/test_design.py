"""Structural contract tests only: not an optical/GPU numerical validation."""
import copy
import json
import unittest
from prepare_design import HERE, build, validate


class DesignContract(unittest.TestCase):
    def setUp(self):
        self.c = json.loads((HERE / 'design.json').read_text(encoding='utf-8'))

    def test_single_factor_cases(self):
        rows = build(self.c)['design_cases']
        self.assertEqual(len(rows), 5)
        self.assertEqual(len({r['id'] for r in rows}), 5)
        for row in rows:
            self.assertTrue(row['focal_length_mm'] == 203.2 or row['stop_diameter_mm'] == 1.)

    def test_design_is_not_scientific_release(self):
        plan = build(self.c)
        self.assertFalse(plan['GPU_executed'])
        self.assertFalse(plan['fullband_qualified'])
        self.assertFalse(plan['production_release'])
        self.assertEqual([r['source_points'] for r in plan['mode_sequence']], [9, 25, 49, 81])

    def test_reject_threshold_relaxation(self):
        c = copy.deepcopy(self.c)
        c['gates']['fullband_discretization_max_abs'] = 1e-3
        with self.assertRaises(AssertionError):
            validate(c)

    def test_reject_per_mode_ratio_average(self):
        c = copy.deepcopy(self.c)
        c['gates']['do_not_average_per_mode_normalized_ratios'] = False
        with self.assertRaises(AssertionError):
            validate(c)


if __name__ == '__main__':
    unittest.main()
