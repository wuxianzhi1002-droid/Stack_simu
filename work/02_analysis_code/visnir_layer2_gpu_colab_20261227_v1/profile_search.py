import sys
sys.dont_write_bytecode = True

from itertools import product
from time import perf_counter
from inputs import np
from compat import stage
from common_unified import _PROFILE_FN
from scipy.optimize import least_squares
from scipy.stats import qmc

DL_NM = .20
# Stage B counts for the initial and one enhanced search.
BUDGETS = ((1600, 1600, 36, 32, 64, 40, 3),
           (4800, 3200, 100, 180, 84, 52, 6))


def basin(p):
    """Stage B bins for L0 and dz, with millimicrometer (nm) resolution."""
    return round(float(p[0]), 3), round(float(p[-1]), 3)


def clipped_film_seeds(recipe, low, high, seed, prior):
    floor, ceiling = low[3:7], high[3:7]
    corners = np.array([[ceiling[j] if bit else floor[j] for j, bit in enumerate(vertex)]
                        for vertex in product((False, True), repeat=4)])
    lhs = qmc.scale(qmc.LatinHypercube(4, seed=seed).random(36), floor, ceiling)
    sequence = [recipe, *corners, *lhs]
    if prior is not None:
        sequence.append(np.clip(prior, floor, ceiling))
    return np.unique(sequence, axis=0)


class ProfileSearch:
    def __init__(self, objective):
        backend = objective.backend
        self.target = objective.host_obs
        self.weight = objective.host_weight
        self.prior = objective.host_prior
        self.phase = backend.ref.power
        self.model = stage.optical_model(backend.waves, centers_nm=backend.centers*1e6)
        expected_centers = np.asarray(stage.GEOM["centers_nm"])
        if not np.array_equal(self.model.centers, expected_centers):
            raise ValueError("Frozen ROI-0 and X/Y-pair ordering does not match the contract")
        self.dl = np.full(len(backend.waves), DL_NM)
        self.matrix = None
        y = self.target.copy()
        self.mix_condition = None
        if objective.calibrated:
            contract = backend.contract
            if backend.route != "4b" or not np.array_equal(backend.waves, contract["K10_nm"]):
                raise ValueError("Spatial left inverse requires the frozen 4b K10 order")
            if not np.array_equal(np.sort(contract["roi_to_core_map"]), np.arange(5)):
                raise ValueError("Invalid ROI-to-core permutation")
            if backend.spatial is None or not np.isfinite(backend.cal).all() or (backend.cal <= 0).any():
                raise ValueError("Spatial left inverse requires positive emitter calibration")
            # Broadcast in emitter x receiver coordinates and transpose into receiver x emitter.
            cal = backend.cal.T
            emit_to_receive = backend.spatial * cal[:, :, None] / cal[:, None, :]
            self.matrix = emit_to_receive.transpose(0, 2, 1)
            self.mix_condition = float(np.max(np.linalg.cond(self.matrix)))
            if not np.isfinite(self.mix_condition) or self.mix_condition > 1e3:
                raise ValueError("Spatial transfer is too ill-conditioned for coarse seeding")
            y = np.linalg.solve(self.matrix, y.T[..., None])[..., 0].T
            reconstructed = (self.matrix @ y.T[..., None])[..., 0].T
            np.testing.assert_allclose(reconstructed, self.target, atol=1e-12, rtol=1e-12)
        self.coarse_observation = y / self.phase

    def profile(self, recipe, low, high, seed, spec):
        n_l, n_dz, n_pick, n_tilt, _, _, _ = spec
        films = clipped_film_seeds(recipe, low, high, seed, self.prior)
        return _PROFILE_FN(self.model, self.coarse_observation, self.weight, low, high, films,
                           self.dl, "Gaussian", scale=stage.SCALE, n_L=n_l, n_dz=n_dz,
                           n_pick_L=n_pick, n_tilt_eval=n_tilt), films

    def residual(self, vector):
        p = vector * stage.SCALE
        prediction = self.phase*self.model.evaluate_complex(p, linewidth_fwhm_nm=self.dl)
        if self.matrix is not None:
            prediction = (self.matrix @ prediction.T[..., None])[..., 0].T
        difference = (prediction-self.target)*self.weight
        residual = np.r_[difference.real.ravel(), difference.imag.ravel()]
        if self.prior is not None:
            residual = np.r_[residual, (p[3:7]-self.prior)/2]
        return residual

    def fast_fit(self, source, p, low, high):
        began = perf_counter()
        lo, hi = low/stage.SCALE, high/stage.SCALE
        initial = np.clip(p/stage.SCALE, lo+1e-12, hi-1e-12)
        result = least_squares(self.residual, initial, bounds=(lo, hi), method="trf",
                               max_nfev=36, gtol=1e-8, ftol=1e-8, xtol=1e-8)
        return {"source": source, "start": p.tolist(), "fit": (result.x*stage.SCALE).tolist(),
                "status": int(result.status), "nfev": int(result.nfev),
                "initial_rms": float(np.linalg.norm(self.residual(initial))/np.sqrt(len(result.fun))),
                "res_rms": float(np.sqrt(np.mean(result.fun**2))), "seconds": perf_counter()-began}
