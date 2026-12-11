"""Same-observation finite-OPD comparison and bounded step diagnostics."""
import numpy as np
from scipy.optimize import least_squares

from fit_seven_v1 import (
    LOWER, UPPER, SCALE, PecFilon, PointModel, jacobian_point, projection, read_reference, rms,
)
from monitor import tap_fraction
from physics_chain import responsivity_a_per_w, scan_and_tia_response, uv_si_qe
from stage2_blind_solver import ACCEPTANCE, ERROR_UNITS, CalibratedPointModel, fit_weights


def finite_observer(acquisition, spec, mode):
    optical = acquisition.acq
    point = spec["point"]
    b = acquisition.bundle
    _, cross_nodes = optical.kernels[point]
    # Validate the original projection(8, ...) independently on its frozen
    # archive. Use its same PEC Filon kernel for v3 with new physical spectra.
    spline, slow_opd, knots, _ = read_reference()
    original, closure = projection(8, b["opd_m"], (b["ref_ac"], b["ref_spec"]), b["mask"],
                                   (knots, spline, slow_opd),
                                   (b["internal_nm"], b["electron_weight"]), b["geometry"])
    del original
    # In PecFilon ac = 2 Re[C exp(-2 pi i sigma opd)], whereas v3 exports
    # Re[H exp(+2 pi i sigma opd)]. Supply conjugate(H)/2 and unity electron weight.
    def current_cross(wavelength):
        clipped = np.clip(wavelength, 200., 600.)
        _, cross = optical.optical_at(point, clipped, optical.nodes)
        electronics = scan_and_tia_response(1e9 / clipped, acquisition.dt)[0]
        response = responsivity_a_per_w(clipped, uv_si_qe(clipped))
        return ((cross * electronics * response * (1 - tap_fraction(clipped))).conj() / 2).transpose(2, 0, 1)

    endpoints = np.array([200.0, 600.0])
    filon = PecFilon(8, b["opd_m"], endpoints, current_cross, optical.nodes, endpoints, np.ones(2))
    model = PointModel(filon.wavelengths, b["geometry"])
    arms, _ = optical.kernels[point]
    dc_reference = optical.photodc(arms, np.broadcast_to(acquisition.science_fraction, acquisition.nominal.shape))
    ref_time = dc_reference + filon.ac(np.ones((5, len(filon.wavelengths))))[:, :-1]
    ref = acquisition.spectra(ref_time)

    def predict(params):
        rho = model.evaluate(params)
        rho_dc = acquisition.model.evaluate(params) * acquisition.science_fraction
        sample = optical.photodc(arms, rho_dc) + filon.ac(rho)[:, :-1]
        return acquisition.estimate(np.stack((acquisition.spectra(sample), ref)), mode, point)

    return predict, closure


def bounded_difference(fun, x, at_x):
    columns = []
    for i in range(len(x)):
        trial = x.copy()
        step = 1e-4 if x[i] + 1e-4 <= UPPER[i] / SCALE[i] else -1e-4
        trial[i] += step
        columns.append((fun(trial) - at_x) / step)
    return np.column_stack(columns)


def compare_finite(point_model, predict, theta, observed, weights):
    def error(x):
        return ((predict(x * SCALE) - observed) * weights).ravel()

    x = np.asarray(theta) / SCALE
    finite_at_point = error(x)
    point_residual = ((point_model.evaluate(np.asarray(theta)) - observed) * weights).ravel()
    legacy_jac = jacobian_point(point_model, x) * weights.reshape(-1, 1)
    step, _, _, singular = np.linalg.lstsq(legacy_jac, -finite_at_point, rcond=None)
    proposed_costs = {}
    effective_steps = {}
    for alpha in (1., .5, .25, .125):
        trial = np.clip(x + alpha * step, LOWER / SCALE, UPPER / SCALE)
        proposed_costs[str(alpha)] = rms(error(trial))
        effective_steps[str(alpha)] = float(np.max(abs(trial - x)))

    finite_jac = bounded_difference(error, x, finite_at_point)
    g_finite = finite_jac.T @ finite_at_point
    g_point = legacy_jac.T @ finite_at_point
    legacy_rejected = min(proposed_costs.values()) >= rms(finite_at_point)
    # Reduce the finite-window residual itself. The TRF solver respects active
    # bounds and can shrink steps after exact 8x residual evaluations.
    result = least_squares(error, x, jac=lambda t: bounded_difference(error, t, error(t)),
                           bounds=(LOWER / SCALE, UPPER / SCALE),
                           max_nfev=12, ftol=1e-8, xtol=1e-8, gtol=1e-8)
    solution = result.x * SCALE
    parameter_delta = (solution - theta) * ERROR_UNITS
    alignment_denom = np.linalg.norm(g_finite) * np.linalg.norm(g_point)
    return {
        "point_parameters": np.asarray(theta).tolist(), "finite_parameters": solution.tolist(),
        "parameter_delta": parameter_delta.tolist(), "within_joint_limits": bool(np.all(abs(parameter_delta) <= ACCEPTANCE)),
        "point_weighted_rms": rms(point_residual), "finite_rms_at_point": rms(finite_at_point),
        "finite_refit_rms": rms(result.fun), "finite_converged": bool(result.success),
        "optimizer_status": int(result.status), "optimizer_evaluations": int(result.nfev),
        "old_point_jacobian_step_rejected": bool(legacy_rejected),
        "old_line_search_rms": proposed_costs, "old_effective_scaled_step": effective_steps,
        "old_condition": float(singular[0] / singular[-1]),
        "prediction_rmse_between_models_at_point": rms(finite_at_point - point_residual),
        "direction_derivative_finite_along_old_step": float(g_finite @ step),
        "direction_derivative_point_along_old_step": float(g_point @ step),
        "gradient_cosine": float((g_finite @ g_point) / alignment_denom) if alignment_denom else 0.,
        "active_mask": result.active_mask.tolist(), "finite_budget_nfev": 12,
    }


def finite_fit(acquisition, spec, obs, fit, calibrated_wavenumber):
    ratio, snr, _, mode = obs
    predict, closure = finite_observer(acquisition, spec, mode)
    calibrated_model = CalibratedPointModel(1e9 / calibrated_wavenumber, acquisition.bundle["geometry"])
    return {
        "old_projection8_archive_closure": closure,
        "point_and_finite_use_same_noisy_ratio": True,
        "fits": {
            solver: compare_finite(calibrated_model, predict, np.asarray(fit["theta_" + solver]), ratio, weights)
            for solver, weights in (("ols", np.ones_like(ratio)), ("wls", fit_weights(snr)))
        },
    }
