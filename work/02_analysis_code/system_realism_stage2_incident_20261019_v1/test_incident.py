"""Tiny local algebra/field-port controls; no cavity/NUFFT/GPU evaluation."""
from dataclasses import replace
from types import SimpleNamespace
import unittest
import numpy as np
from incident_port import transverse_basis, legacy_port, ideal_imaged_aperture_port, attach_port


def tiny_cavity(theta_deg=(.1, 0.)):
    n, side = 8, 16e-6
    axis = (np.arange(n)-n//2)*side/n
    x, y = np.meshgrid(axis, axis)
    k = 2*np.pi/400e-9
    central = k*np.sin(np.deg2rad(theta_deg))
    c = SimpleNamespace(w=400., nr=1.47, side=side, k=k, kcentral=central, x=x, y=y,
                        phi=123.45, wafer_phase=np.array([1.+2.j]), dx=side/n)
    mask = ((x*x+y*y) <= (5e-6)**2).astype(np.float64)
    field = np.zeros((2, n, n), dtype=np.complex128)
    field[0] = np.sqrt(mask)*np.exp(1j*(central[0]*x+central[1]*y))
    c.incident = field
    return c, mask


class IncidentContracts(unittest.TestCase):
    def test_disabled_port_is_exact_legacy_copy_without_mutating_phase(self):
        c, _ = tiny_cavity()
        old = c.incident.copy()
        phi, wafer = c.phi, c.wafer_phase.copy()
        port = legacy_port(np, c)
        c.incident[:] = 0
        attach_port(np, c, port)
        np.testing.assert_array_equal(c.incident, old)
        self.assertEqual(c.phi, phi)
        np.testing.assert_array_equal(c.wafer_phase, wafer)
        self.assertIsNone(port.plane_wave_flux_density)

    def test_medium_transversality_and_two_orthonormal_polarizations(self):
        nxy = [.004, -.003]
        basis, nz = transverse_basis(np, nxy, 1.47)
        propagation = np.array([*nxy, nz])
        np.testing.assert_allclose(basis@propagation, [0., 0.], atol=1e-16, rtol=0)
        np.testing.assert_allclose(basis@basis.T, np.eye(2), atol=1e-15, rtol=0)

    def test_equal_pre_aperture_plane_flux_for_both_polarizations(self):
        c, _ = tiny_cavity((.2, -.15))
        nxy = c.kcentral/c.k
        nz = np.sqrt(c.nr**2-np.dot(nxy, nxy))
        for pol in (0, 1):
            port = ideal_imaged_aperture_port(np, c, pol, np.ones_like(c.x), plane_wave_flux_density=2.7)
            carrier = np.exp(1j*(c.kcentral[0]*c.x+c.kcentral[1]*c.y))
            e = port.ex_ey/carrier[None]
            ez_negative = (nxy[0]*e[0]+nxy[1]*e[1])/nz
            u = np.stack((nz*e[0]+nxy[0]*ez_negative, nz*e[1]+nxy[1]*ez_negative))
            flux = np.sum(e*u.conj(), axis=0).real
            np.testing.assert_allclose(flux, 2.7, rtol=2e-15, atol=0)

    def test_aperture_attenuates_field_without_post_stop_renormalization(self):
        c, mask = tiny_cavity()
        full = ideal_imaged_aperture_port(np, c, 0, np.ones_like(mask), plane_wave_flux_density=1.)
        clipped = ideal_imaged_aperture_port(np, c, 0, np.sqrt(mask), plane_wave_flux_density=1.)
        attenuated = ideal_imaged_aperture_port(np, c, 0, .5*np.sqrt(mask), plane_wave_flux_density=1.)
        np.testing.assert_array_equal(clipped.ex_ey, full.ex_ey*np.sqrt(mask)[None])
        np.testing.assert_array_equal(attenuated.ex_ey, .5*clipped.ex_ey)
        self.assertLess(np.sum(abs(clipped.ex_ey)**2), np.sum(abs(full.ex_ey)**2))
        self.assertFalse(clipped.source_mode_probability_included)

    def test_rejects_carrier_grid_medium_and_phase_mismatches(self):
        c, _ = tiny_cavity()
        p = legacy_port(np, c)
        for wrong in [replace(p, medium_index=1.), replace(p, wavelength_nm=500.),
                      replace(p, direction_cosines_xy=(0., 0.)), replace(p, x_m=p.x_m+1e-9),
                      replace(p, z_m=1e-6), replace(p, source_mode_probability_included=True),
                      replace(p, ex_ey=p.ex_ey.astype(np.complex64))]:
            with self.assertRaises(ValueError):
                attach_port(np, c, wrong)

    def test_rejects_nonpropagating_basis_and_bad_aperture(self):
        with self.assertRaises(ValueError):
            transverse_basis(np, [2., 0.], 1.47)
        c, mask = tiny_cavity()
        for amplitude in [mask.astype(np.float32), mask+2., np.full_like(mask, np.nan)]:
            with self.assertRaises(ValueError):
                ideal_imaged_aperture_port(np, c, 0, amplitude, plane_wave_flux_density=1.)


if __name__ == '__main__':
    unittest.main()
