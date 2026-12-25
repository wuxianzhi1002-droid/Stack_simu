"""Independent four-step identity and like-for-like integral closure check."""
from __future__ import annotations

from audit_freeze import OUT, digest, read, write
from design import LOWER_8P, NEW, SCALE_8P, UNIT_TO_REPORT_8P, UPPER_8P, load_context
from run_cases import paths

import numpy as np
from scipy.optimize import least_squares

from blind_solver_v4 import simulate_pzt_acquisition_v4
from common_baseline_v4 import ComplexCavityModel8P
from score_cases import visibility

LIMITS = [1e-12, 1e-3, 1e-4]


def check_integral():
    bundle, rad = load_context()
    geometry = bundle["geometry"]
    lower, upper = LOWER_8P.copy(), UPPER_8P.copy()
    lower[0], upper[0] = (90.0, 110.0)
    lower[7], upper[7] = (-10.0, 10.0)

    solutions = {}
    seal = read(OUT / "observation_seal.json")
    for cfg in NEW:
        k = f"M2__{cfg}__integrated_no_RF__00"
        observation_path, fit_path = paths(k)
        blind = read(fit_path)
        if digest(observation_path) != seal["observations"][k] or blind["observation_sha256"] != seal["observations"][k]:
            raise RuntimeError(f"Observation does not match blind result for {k}")
        with np.load(observation_path, allow_pickle=False) as obs:
            wave, data, sigma = (obs[field] for field in ("wave_nm", "r_hat", "sigma_r"))
            frames = obs["frames_after_monitor_e"]
            cal = obs["z_ref_e"]
        direct = ((frames[..., 0] - frames[..., 2]) + 1j * (frames[..., 1] - frames[..., 3])) / (2 * cal)
        norm_w = 1 / np.maximum(sigma, 1e-12)
        norm_w /= np.median(norm_w)
        start = np.asarray(blind["fit"]["theta_A00"])

        def residual(scaled):
            p = scaled * SCALE_8P
            predicted = simulate_pzt_acquisition_v4(
                wave, p, geometry, rad, zero_noise=True, t_total_s=20.0,
                include_rf_top=False, linewidth_fwhm_nm=0.05, use_spectral_integral=True,
            )["r_hat"]
            diff = (predicted - data) * norm_w
            return np.r_[diff.real.ravel(), diff.imag.ravel()]

        fit = least_squares(
            residual, start / SCALE_8P, bounds=(lower / SCALE_8P, upper / SCALE_8P),
            ftol=1e-13, xtol=1e-13, gtol=1e-13, max_nfev=250,
        )
        solutions[k] = {
            "four_step_demod_max_abs_difference": float(np.abs(direct - data).max()),
            "estimate": (fit.x * SCALE_8P).tolist(), "start": start.tolist(), "nfev": int(fit.nfev),
            "optimizer_success": bool(fit.success), "status": int(fit.status),
            "weighted_rmse": float(np.sqrt(np.mean(fit.fun**2))),
            "observation_sha256": seal["observations"][k],
        }

    # Freeze all matching-integral estimates before opening scoring truth.
    write(OUT / "m2_matching_integral_fits.json", solutions)
    score_truth = read(OUT / "score_truth.json")
    scored = {}
    for k, sol in solutions.items():
        theta = np.asarray(score_truth[k]["theta"])
        obs_path, _ = paths(k)
        with np.load(obs_path, allow_pickle=False) as obs:
            data = obs["r_hat"]
            w = obs["wave_nm"]
        analytic = ComplexCavityModel8P(w, geometry).evaluate_complex(theta, linewidth_fwhm_nm=0.05)
        same = simulate_pzt_acquisition_v4(
            w, theta, geometry, rad, zero_noise=True, t_total_s=20.0,
            include_rf_top=False, linewidth_fwhm_nm=0.05, use_spectral_integral=True, grid_refine=2,
        )["r_hat"]
        diff = (np.asarray(sol["estimate"]) - theta) * UNIT_TO_REPORT_8P
        scored[k] = {
            "fit": sol, "signed_errors": diff.tolist(),
            "max_analytic_model_difference": float(np.abs(analytic - data).max()),
            "max_observation_grid_refinement_difference": float(np.abs(same - data).max()),
            "closure_pass": bool(sol["four_step_demod_max_abs_difference"] < LIMITS[0]
                                 and abs(diff[0]) < LIMITS[1] and np.max(np.abs(diff[3:7])) < LIMITS[2]),
        }
    write(OUT / "m2_integral_verification.json", scored)
    for k, row in scored.items():
        print(k, row["closure_pass"], row["signed_errors"], flush=True)


if __name__ == "__main__":
    check_integral()
    visibility()

