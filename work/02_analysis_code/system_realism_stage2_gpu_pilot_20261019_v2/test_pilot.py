"""Local detector algebra/config tests, no physical forward or GPU execution."""
from pathlib import Path
from types import SimpleNamespace
import json
import unittest
from unittest.mock import patch
import numpy as np
from scipy.ndimage import gaussian_filter1d
from detector_port import RawDetector

HERE = Path(__file__).resolve().parent


def backend_fixture():
    n = 101
    weight = 1.+.2*np.linspace(0., 1., n)
    left = np.array([3, 20, 42, 65, 95], dtype=np.int64)
    alpha = np.array([.1, .25, .5, .75, .9])
    matrix = gaussian_filter1d(np.eye(n), 1.7, axis=0, mode='nearest', truncate=5.)
    def linear(raw):
        convolved = (raw*weight)@matrix.T
        return convolved[..., left]+alpha*(convolved[..., left+1]-convolved[..., left])
    reference = linear(np.ones(n))
    return SimpleNamespace(xp=np, internal=np.arange(n), weight=weight, left=left, alpha=alpha,
                           filter=gaussian_filter1d, reference=reference,
                           model=SimpleNamespace(ils_sigma_nm=1.7, internal_step_nm=1.,
                                                 ils_truncate_sigma=5., exposure_ratio=1.2),
                           response=lambda raw: 1.2*linear(raw)/reference), linear


class PilotContracts(unittest.TestCase):
    def test_v2_preserves_exact_scientific_inputs_and_kernels(self):
        old = HERE.parent / 'system_realism_stage2_gpu_pilot_20261019_v1'
        before = json.loads((old/'config.json').read_text(encoding='utf-8'))
        after = json.loads((HERE/'config.json').read_text(encoding='utf-8'))
        before.pop('version'); after.pop('version')
        self.assertEqual(before, after)
        for name in ['pilot.py', 'detector_port.py', 'verify_pilot.py']:
            self.assertEqual((old/name).read_bytes(), (HERE/name).read_bytes())

    def test_device_metadata_never_overrides_allocation(self):
        import device_probe
        with patch.dict('os.environ', {'SLURM_JOB_ID':'test', 'CUDA_VISIBLE_DEVICES':'3'}, clear=True):
            result = device_probe.probe('metadata')
        self.assertEqual(result['environment']['CUDA_VISIBLE_DEVICES'], '3')
        self.assertFalse(result['overrides_device_visibility'])
        self.assertFalse(result['physical_model_executed'])
        self.assertNotIn('passed', result)

    def test_device_probe_rejects_login_execution(self):
        import device_probe
        with patch.dict('os.environ', {}, clear=True):
            with self.assertRaises(AssertionError):
                device_probe.probe('metadata')

    def test_raw_linear_operator_matches_explicit_matrix(self):
        b, linear = backend_fixture()
        p = np.arange(505, dtype=np.float64).reshape(5, 101)/500
        np.testing.assert_allclose(RawDetector(b).apply(p), linear(p), rtol=1e-14, atol=1e-15)

    def test_constant_reference_restores_legacy_detector(self):
        b, _ = backend_fixture()
        sample = .2+.1*np.sin(np.arange(505, dtype=np.float64).reshape(5, 101))
        np.testing.assert_allclose(RawDetector(b).ratio(sample, np.ones_like(sample)), b.response(sample),
                                   rtol=1e-14, atol=1e-15)

    def test_incoherent_sum_commutes_with_detector_not_normalization(self):
        b, _ = backend_fixture()
        detector = RawDetector(b)
        t = np.linspace(0., 1., 101)
        s0, s1 = .1+t, .9-.1*t
        r0, r1 = 1.+t, 5.-2*t
        np.testing.assert_allclose(detector.apply(.3*s0+.7*s1),
                                   .3*detector.apply(s0)+.7*detector.apply(s1), rtol=1e-14)
        combined = detector.ratio(.3*s0+.7*s1, .3*r0+.7*r1)
        wrong = .3*detector.ratio(s0, r0)+.7*detector.ratio(s1, r1)
        self.assertGreater(np.max(abs(combined-wrong)), 1e-4)

    def test_rejects_bad_power_and_axis(self):
        b, _ = backend_fixture()
        detector = RawDetector(b)
        for p in [np.ones(100), np.ones(101, dtype=np.float32), np.full(101, np.nan), -np.ones(101)]:
            with self.assertRaises(ValueError):
                detector.apply(p)
        with self.assertRaises(ValueError):
            detector.ratio(np.ones(101), np.zeros(101))

    def test_pilot_does_not_reduce_report_or_claim_fullband(self):
        c = json.loads((HERE/'config.json').read_text(encoding='utf-8'))
        self.assertEqual(c['wavelengths_nm'], [200., 400., 600.])
        self.assertEqual(c['gates']['closure_max_abs'], 1e-9)
        self.assertEqual(c['gates']['subsequent_discretization_max_abs'], 2e-5)
        self.assertEqual(c['spatial']['grid'], 3072)
        self.assertEqual((c['spatial']['pupil_radial'],c['spatial']['pupil_azimuthal']), (512,2048))
        self.assertEqual(c['formal_report_axis']['points_per_roi'], 20001)
        self.assertEqual(c['formal_report_axis']['holdouts'], 17)
        self.assertFalse(c['fullband_qualified'])
        self.assertFalse(c['production_release'])


if __name__ == '__main__':
    unittest.main()
