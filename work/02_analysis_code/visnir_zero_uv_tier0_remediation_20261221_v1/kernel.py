"""Nominal solver quadrature and analytic snapshot of frame demodulation."""
from common import *
from scipy.special import roots_legendre
from functools import lru_cache


@lru_cache
def gauss(n):
    return roots_legendre(n)


class Nominal:
    def __init__(self, w, route, rf=False, order=None, per_subset_path=True):
        self.w = np.asarray(w, dtype=float)
        self.route = route
        self.rf = rf
        self.delays = opd(self.w, route)
        self.demod = np.linalg.pinv(design_matrix(self.w, self.delays))
        self.sigma = (.20 if route != "legacy_nir" else .50) / np.sqrt(8 * np.log(2))
        span = 9 * self.sigma
        nodes, weights = gauss(order or (1152 if rf else 80))
        self.lam = self.w[:, None] + span * nodes
        density = np.exp(-.5 * ((self.lam - self.w[:, None]) / self.sigma)**2)
        response = pb.detector(self.lam, "II")[0]
        transmission = longpass(self.lam) if route in ("4b", "5a") else 1.
        if route == '5a' and per_subset_path:
            transmission *= np.array([path_transmission(self.w, k, self.lam[k]) for k in range(len(self.w))])
        weighted = density * response * transmission * weights
        weighted /= weighted.sum(axis=1, keepdims=True)
        self.weight = weighted
        self.phase = np.exp(-2j * np.pi * self.delays[:, None, :] / self.lam[:, :, None])
        c = self.demod[:, 1, :] + 1j * self.demod[:, 2, :]
        self.linear_re = np.einsum("km,knm,kn->kn", c, self.phase.real, weighted)
        self.linear_im = -np.einsum("km,knm,kn->kn", c, self.phase.imag, weighted)
        self.model = optical(self.lam.ravel())
        if self.rf:
            self.rf_phase = np.exp(4j * np.pi * pb.glass_ii(self.lam) * 3e6 / self.lam)

    def field(self, p):
        z = self.model.evaluate_complex(p if not self.rf else p[:7], linewidth_fwhm_nm=0.).reshape(5, *self.lam.shape)
        if self.rf:
            r = -np.sqrt(.005)
            z = (r / self.rf_phase + .995 * z / (1 + r * z * self.rf_phase)) / .995
            z *= np.exp(-4j * np.pi * 1e3 * p[-1] / self.lam)
        return z

    def eval(self, p):
        z = self.field(p)
        return np.einsum("rkn,kn->rk", z.real, self.linear_re) + np.einsum("rkn,kn->rk", z.imag, self.linear_im)

    def frame_units(self, p):
        z = self.field(p)
        dc = self.model.evaluate_dc(p).reshape(5, *self.lam.shape)
        d = np.einsum("rkn,kn->rk", dc, self.weight)
        a = np.einsum("rkn,knm,kn->rkm", z, self.phase, self.weight).real
        return d, a
