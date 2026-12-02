"""Local geometry/metadata only; no local optical-model evaluation."""
import unittest
import numpy as np
from angular_model import directions


class MetadataTests(unittest.TestCase):
    def test_zero_limit(self):
        v, w = directions(0, .1, 35, 8, 16)
        self.assertEqual(v.shape, (1, 3))
        self.assertEqual(float(w.sum()), 1.)
        self.assertAlmostEqual(float(v[0, 2]), np.cos(np.deg2rad(.1)))

    def test_normalized_unit_vectors(self):
        v, w = directions(.1, .1, 37, 16, 32)
        np.testing.assert_allclose(np.linalg.norm(v, axis=1), 1, atol=1e-14)
        self.assertTrue(np.all(w > 0))
        self.assertAlmostEqual(float(w.sum()), 1.)

    def test_solid_angle_moment(self):
        v, w = directions(.1, .1, 37, 16, 32)
        chief = directions(0, .1, 37, 1, 1)[0][0]
        expected = (1+np.sqrt(1-.1**2))/2
        self.assertAlmostEqual(float((v@chief)@w), expected, places=13)

    def test_not_scalar_angle_sum(self):
        v, w = directions(.01, .1, 0, 8, 16)
        theta = np.arccos(v[:, 2])
        # Opposite azimuths give smaller/larger incidence; not one alpha+beta.
        self.assertGreater(np.ptp(theta), 1e-4)
        self.assertGreater(np.std(theta), 1e-5)

    def test_invalid_na(self):
        for na in [-.01, 1., 1.1]:
            with self.assertRaises(ValueError):
                directions(na, 0, 0, 4, 16)


if __name__ == '__main__':
    import json
    from pathlib import Path
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(MetadataTests))
    target = Path(__file__).resolve().parents[2]/'04_results_and_datasets'/Path(__file__).resolve().parent.name
    target.mkdir(exist_ok=True, parents=True)
    with (target/'metadata_tests.json').open('x', encoding='utf-8') as stream:
        json.dump(dict(tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
            passed=result.wasSuccessful(), scope='metadata geometry only; no local optical computation'), stream, indent=2)
    raise SystemExit(0 if result.wasSuccessful() else 1)
