"""Repeat the full-band joint inversion with independently specified multistart sampling."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import next_fast_len, rfft, rfftfreq
from scipy.optimize import least_squares
from scipy.stats import qmc

from fit_seven_v1 import (
    GEOMETRY, INSTRUMENT, LOWER, NAMES, OBSERVATION, SCALE, STEP_M, UPPER,
    PointModel, hash_file, load, projection, read_reference, refine, rms,
)

SOBOL_SEED = 24681
SOBOL_POWER = 6
GAP_HALF_WIDTH_UM = 0.25
DECIMATION = 24


def estimate_gap(wave, observed, geometry):
    # q / (2 pi) is in cycles per nm of air gap. Correct the nominal angle
    # before measuring the fundamental spectral oscillation across the five ROIs.
    cycles_per_nm = PointModel(wave, geometry).q / (2 * np.pi)
    order = np.argsort(cycles_per_nm)
    uniform = np.linspace(cycles_per_nm[order[0]], cycles_per_nm[order[-1]], len(wave))
    samples = np.array([np.interp(uniform, cycles_per_nm[order], row[order])
                        for row in observed])
    samples -= samples.mean(axis=1, keepdims=True)
    nfft = next_fast_len(16 * len(wave), real=True)
    gap_um = rfftfreq(nfft, uniform[1] - uniform[0]) / 1000
    search = (gap_um >= LOWER[0]) & (gap_um <= UPPER[0])
    amplitude = np.linalg.norm(rfft(samples * np.hanning(len(wave)), nfft, axis=1)[:, search],
                               axis=0)
    gap_um = gap_um[search]
    return float(gap_um[np.argmax(amplitude)]), gap_um, amplitude


def search(wave, observed, geometry, gap, output):
    lower, upper = LOWER.copy(), UPPER.copy()
    lower[0] = max(lower[0], gap - GAP_HALF_WIDTH_UM)
    upper[0] = min(upper[0], gap + GAP_HALF_WIDTH_UM)
    samples = qmc.Sobol(d=len(NAMES), scramble=True, seed=SOBOL_SEED).random_base2(SOBOL_POWER)
    starts = qmc.scale(samples, lower, upper)
    observations = observed[:, ::DECIMATION]
    coarse = PointModel(wave[::DECIMATION], geometry)

    def objective(scaled):
        return (coarse.evaluate(scaled * SCALE) - observations).ravel()

    runs = []
    for index, start in enumerate(starts, 1):
        x = start / SCALE
        initial_rms = rms(objective(x))
        fit = least_squares(objective, x, bounds=(LOWER / SCALE, UPPER / SCALE),
                            max_nfev=65, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        result = {"start_number": index, "initial": start.tolist(), "initial_rms": initial_rms,
                  "solution": (fit.x * SCALE).tolist(), "rms": rms(fit.fun),
                  "status": int(fit.status), "nfev": int(fit.nfev)}
        runs.append(result)
        print(f"Start {index:02d}/{len(starts)}: initial RMS={initial_rms:.6g}, "
              f"fitted RMS={result['rms']:.6g}, status={fit.status}", flush=True)
    (output / "multistart.json").write_text(json.dumps(runs, indent=2) + "\n", encoding="utf-8")
    best = min(runs, key=lambda result: result["rms"])
    if best["status"] <= 0:
        raise RuntimeError("The lowest-residual start did not converge")
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    start_time = time.perf_counter()
    observation_sha = hash_file(OBSERVATION)
    if observation_sha != load(OBSERVATION.with_name("report.json"))["data_sha256"]:
        raise ValueError("Incorrect input NPZ hash")

    geometry = load(GEOMETRY)
    with np.load(OBSERVATION, allow_pickle=False) as archive:
        opd = archive["opd_m"]
        if len(opd) != 200001 or not np.allclose(np.diff(opd), STEP_M, rtol=0, atol=5e-17):
            raise ValueError("Unexpected acquisition grid")
        mask = np.all(archive["mask_4x"] & archive["mask_8x"], axis=0)
        wave = 1e9 / rfftfreq(len(opd) - 1, STEP_M)[mask]
        observed = archive["ratio_8x"][:, mask]
        stored_reference = (archive["reference_ac_8x"], archive["reference_spectrum_8x"])
    keep = (wave >= 200) & (wave <= 600)
    gap, gap_axis, amplitude = estimate_gap(wave[keep], observed[:, keep], geometry)
    print(f"Spectral-oscillation peak: {gap:.8f} um", flush=True)
    np.savez_compressed(args.output / "gap_estimate.npz", gap_um=gap_axis, amplitude=amplitude)
    best = search(wave[keep], observed[:, keep], geometry, gap, args.output)

    model = PointModel(wave, geometry)
    point_fit = least_squares(
        lambda x: (model.evaluate(x * SCALE) - observed)[:, keep].ravel(),
        np.asarray(best["solution"]) / SCALE, bounds=(LOWER / SCALE, UPPER / SCALE),
        max_nfev=22, ftol=1e-9, xtol=1e-9, gtol=1e-9,
    )
    if not point_fit.success:
        raise RuntimeError(f"Full-band point fit failed: {point_fit.message}")
    spline, slow_opd, knots, reference_hashes = read_reference()
    with np.load(INSTRUMENT, allow_pickle=False) as archive:
        instrument = (archive["internal_nm"], archive["electron_weight"])
    project, reference_match = projection(8, opd, stored_reference, mask, (knots, spline, slow_opd),
                                          instrument, geometry)
    result, fitted = refine(project, model, point_fit.x * SCALE, observed, keep)
    np.savez_compressed(args.output / "fit_arrays.npz", wavelength_nm=wave,
                        observed=observed, full_fit=fitted)
    record = {
        "parameters": NAMES, "inputs": {
            "observation_sha256": observation_sha, "geometry_sha256": hash_file(GEOMETRY),
            "instrument_sha256": hash_file(INSTRUMENT), "pec_nodes_sha256": reference_hashes,
        },
        "source_sha256": hash_file(Path(__file__)),
        "point_model_source_sha256": hash_file(Path(__file__).with_name("fit_seven_v1.py")),
        "bound_lower": LOWER.tolist(), "bound_upper": UPPER.tolist(),
        "band_nm": [200, 600], "spectral_peak_um": gap, "gap_start_half_width_um": GAP_HALF_WIDTH_UM,
        "sobol_seed": SOBOL_SEED, "start_count": 2**SOBOL_POWER, "decimation": DECIMATION,
        "selected_start": best["start_number"], "multistart_sha256": hash_file(args.output / "multistart.json"),
        "native_point_parameters": (point_fit.x * SCALE).tolist(),
        "native_point_rms": rms(point_fit.fun), "reference_match": reference_match,
        "finite_scan_8x": result, "elapsed_seconds": time.perf_counter() - start_time,
    }
    fit_file = args.output / "fit.json"
    fit_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    (args.output / "fit.sha256").write_text(hash_file(fit_file) + "  fit.json\n", encoding="utf-8")


if __name__ == "__main__":
    main()
