"""Local wedge-angle initialization from the five-ROI spectral difference."""
import numpy as np

MAX_DELTA_DEG = 0.002


def _differences(spectra):
    """Preserve X+, X− and Y+, Y− sign conventions from the instrument."""
    return np.stack([spectra[..., 2, :] - spectra[..., 1, :],
                     spectra[..., 4, :] - spectra[..., 3, :]], axis=-2) / np.sqrt(2)


def _has_cross_geometry(centers):
    centers = np.asarray(centers)
    if centers.shape != (5, 2):
        return False
    x_pitch, y_pitch = centers[2, 0], centers[4, 1]
    expected = [[0, 0], [-x_pitch, 0], [x_pitch, 0], [0, -y_pitch], [0, y_pitch]]
    return x_pitch > 0 and y_pitch > 0 and np.allclose(centers, expected, rtol=0, atol=1e-8)


def initialize_angles(model, start, lower, upper, fd):
    """Return a guarded one-step estimate and diagnostics in physical units."""
    start = np.asarray(start, dtype=float)
    if not _has_cross_geometry(model.b.host(model.b.centers)):
        return start, {"accepted": False, "reason": "incompatible ROI layout"}

    angle = slice(1, 3)
    perturbations = np.zeros((2, 7))
    perturbations[:, angle] = np.diag(fd[angle])
    base = model.b.host(model.predict(start[None])[0] - model.b.observed)
    # Keep GPU memory use within the backend's configured batch size.
    candidates = np.vstack([start + perturbations, start - perturbations])
    predictions = np.concatenate([
        model.b.host(model.predict(candidates[i:i + model.chunk]))
        for i in range(0, len(candidates), model.chunk)
    ])
    diff_residual = _differences(base).ravel()
    jac = _differences(predictions[:2] - predictions[2:]).reshape(2, -1).T / (2 * fd[angle])
    step, _, rank, _ = np.linalg.lstsq(jac, -diff_residual, rcond=1e-8)
    if rank < 2 or not np.all(np.isfinite(step)):
        return start, {"accepted": False, "reason": "unresolved angle directions"}

    # Limit the local linearization to about 0.55 rad of fundamental fringe
    # phase at 200 nm and a 250 um ROI offset.
    step /= max(1.0, np.max(np.abs(step)) / MAX_DELTA_DEG)
    trial = start.copy()
    trial[angle] = np.clip(start[angle] + step, lower[angle], upper[angle])
    if np.array_equal(trial, start):
        return start, {"accepted": False, "reason": "no feasible change"}

    trial_residual = model.b.host(model.predict(trial[None])[0] - model.b.observed)
    base_mse, trial_mse = [float(np.mean(r**2)) for r in (base, trial_residual)]
    base_diff_mse = float(np.mean(diff_residual**2))
    trial_diff_mse = float(np.mean(_differences(trial_residual)**2))
    accepted = trial_mse < base_mse and trial_diff_mse < base_diff_mse
    return (trial if accepted else start), {
        "accepted": accepted,
        "reason": "both residuals decreased" if accepted else "residual safeguard",
        "trial_angles_deg": trial[angle].tolist(),
        "full_mse_before": base_mse,
        "full_mse_trial": trial_mse,
        "difference_mse_before": base_diff_mse,
        "difference_mse_trial": trial_diff_mse,
    }
