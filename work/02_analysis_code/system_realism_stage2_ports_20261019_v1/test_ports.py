"""Tiny deterministic CPU algebra/finite-sum controls, NOT GPU qualification."""
import math
from types import SimpleNamespace
import unittest
import numpy as np
from power_contract import FixedReceiver, RawModeResponse, ModalPowerSum, raw_sample_power
from receiver_port import raw_receiver


class DirectTransform:
    def nufft2d3(self, x, y, coefficients, sx, sy, isign, **kwargs):
        return coefficients @ np.exp(isign * 1j * (x[:, None] * sx + y[:, None] * sy))


def disk(radius, radial, azimuthal):
    t, w = np.polynomial.legendre.leggauss(radial)
    r = (t + 1) * radius / 2
    angle = (np.arange(azimuthal) + .5) * 2 * np.pi / azimuthal
    return ((r[:, None] * np.cos(angle)).ravel(),
            (r[:, None] * np.sin(angle)).ravel(),
            np.repeat(w * radius / 2 * r * 2 * np.pi / azimuthal, azimuthal))


def tiny_case():
    side, n = 16e-6, 8
    axis = (np.arange(n) - (n - 1) / 2) * side / n
    x, y = np.meshgrid(axis, axis)
    c = SimpleNamespace(k=2*np.pi/500e-9, nr=1.45, x=x, y=y, side=side, dx=side/n)
    c.kcentral = (c.k * math.sin(math.radians(.1)), 0.)
    wave = np.exp(1j * (c.kcentral[0]*x + c.kcentral[1]*y))
    c.incident = np.stack((wave, .2j*wave)).astype(np.complex128)
    paths = [.3*c.incident, (.4+.1j)*c.incident*np.exp(1j*x/side)[None]]
    return c, paths


def receive(c, paths):
    return raw_receiver(np, DirectTransform(), disk, c, paths,
                        FixedReceiver((math.sin(math.radians(.1)), 0.), .0125),
                        pupil_radial=2, pupil_azimuthal=8, roi_radial=2, roi_azimuthal=8,
                        roi_diameter_m=3e-6, roi_centers_m=((0., 0.), (2e-6, 0.)))


class PortContracts(unittest.TestCase):
    def test_receiver_axis_is_independent_of_source_metadata(self):
        c, paths = tiny_case()
        first = receive(c, paths)
        c.kcentral = (.04*c.k, -.02*c.k)
        second = receive(c, paths)
        np.testing.assert_array_equal(first.path_gram, second.path_gram)
        np.testing.assert_array_equal(first.reference_flux, second.reference_flux)

    def test_paths_interfere_before_mode_power_sum(self):
        c, paths = tiny_case()
        a = np.array([1., np.exp(.7j)], dtype=np.complex128)
        gram_result = raw_sample_power(np, receive(c, paths), a)
        coherent = a[0]*paths[0] + a[1]*paths[1]
        direct = receive(c, [coherent]).path_gram[:, 0, 0].real
        np.testing.assert_allclose(gram_result, direct, rtol=1e-12, atol=0.)

    def test_field_scaling_preserves_raw_throughput(self):
        c, paths = tiny_case()
        first = receive(c, paths)
        factor = 2.3*np.exp(.4j)
        c.incident *= factor
        second = receive(c, [p*factor for p in paths])
        np.testing.assert_allclose(second.path_gram, first.path_gram*abs(factor)**2, rtol=1e-12)
        np.testing.assert_allclose(second.reference_flux, first.reference_flux*abs(factor)**2, rtol=1e-12)

    def test_incoherent_sum_is_not_mean_of_ratios(self):
        totals = ModalPowerSum(np, (1,))
        totals.add(np.array([1.]), np.array([1.]), .5)
        totals.add(np.array([1.]), np.array([9.]), .5)
        np.testing.assert_allclose(totals.ratio(), [.2], rtol=0, atol=1e-15)
        self.assertGreater(abs(float(totals.ratio()[0]) - (1+1/9)/2), .3)

    def test_zero_reference_mode_is_not_divided_individually(self):
        totals = ModalPowerSum(np, (1,))
        totals.add(np.array([0.]), np.array([0.]), .5)
        totals.add(np.array([2.]), np.array([4.]), .5)
        np.testing.assert_array_equal(totals.ratio(), [.5])

    def test_detector_is_applied_before_final_ratio(self):
        totals = ModalPowerSum(np, (2,))
        totals.add(np.array([1., 1.]), np.array([1., 9.]), 1.)
        detector = lambda p: np.array([p.sum()], dtype=np.float64)
        np.testing.assert_allclose(totals.ratio(detector), [.2], rtol=0, atol=1e-15)
        self.assertGreater(abs(detector(totals.ratio())[0] - .2), .9)

    def test_rejects_axis_dtype_and_nonfinite_errors(self):
        totals = ModalPowerSum(np, (2,))
        for sample, reference, weight in [
                (np.ones(1), np.ones(2), 1.),
                (np.ones(2), np.ones(2), -1.),
                (np.array([1., np.nan]), np.ones(2), 1.),
                (np.array([-1., 1.]), np.ones(2), 1.)]:
            with self.assertRaises(ValueError):
                totals.add(sample, reference, weight)
        with self.assertRaises(TypeError):
            totals.add(np.ones(2, dtype=np.float32), np.ones(2), 1.)

    def test_rejects_empty_sum_and_nonpropagating_pupil(self):
        with self.assertRaises(ValueError):
            ModalPowerSum(np, (2,)).ratio()
        with self.assertRaises(ValueError):
            FixedReceiver((.99, 0.), .1)


if __name__ == '__main__':
    unittest.main()
