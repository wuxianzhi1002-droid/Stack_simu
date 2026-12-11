"""Phase 1 qualification entry point and benchmark checkpointing."""
import contextlib
import io
import multiprocessing as mp
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from audit import CODE, OUT, digest, read, write

import numpy as np
import scipy
from scipy.fft import rfft, rfftfreq

from stage2_noise_generator import Acquisition, case
from physics_chain import SCORE_DE03_JSON, FIT_DE03_JSON
from stage2_blind_solver import solve
from instrument_calibration import load_calibration
from inversion import ACCEPTANCE, ERROR_UNITS, fit_blind

class ObservingAcquisition(Acquisition):
    injected_nm = 0.

    def optical_changes(self, values):
        dc, cross, mix = super().optical_changes(values)
        return dc, (cross[0] * np.exp(-2j * np.pi * self.freq * self.injected_nm * 1e-9), cross[1]), mix

    def spectra(self, time_signal):
        if time_signal.ndim != 3:
            return super().spectra(time_signal)
        all_bins = rfft(time_signal - (time_signal @ self.basis) @ self.basis.T, axis=-1)
        out = all_bins[..., self.mask]
        f = self.bundle["freq_all"]
        outside = (f >= 1e9 / 185.) & (f <= 1e9 / 170.)
        # Robust complex FFT noise amplitude from out-of-band reference data.
        self.outside_floors = np.median(abs(all_bins[..., outside]), axis=-1) / np.sqrt(np.log(2))
        self.outside_floor = self.outside_floors[1]
        self.observed_fft = out
        return out

def setup():
    global acquisition, calibration
    acquisition = ObservingAcquisition()
    calibration = load_calibration(acquisition.freq)["main"]

def observe(spec, zero=False, injection=0.):
    acquisition.injected_nm = injection
    acquisition.generate(spec, zero=zero)
    observed = acquisition.observed_fft.copy()
    floor = acquisition.outside_floor.copy()
    ref = observed[1]
    ratio = observed[0] * ref.conj() / np.maximum(abs(ref), 1e-12 * abs(ref).max(axis=1, keepdims=True))**2
    empty = acquisition.spectra(acquisition.instrument_reference["main"])
    # Independently measured empty/empty cross phase and frequency slope.
    empty_phase = np.angle(empty * empty.conj())
    complex_ratio = ratio * np.exp(-1j * empty_phase)
    import hashlib
    fp = hashlib.sha256(observed.tobytes()).hexdigest()
    return observed, fp, ratio, complex_ratio, floor

def fit_observation(spec, route, *, zero=False, injection=0., mode="real_proj", prior=None):
    t = perf_counter()
    observed, fp, ratio, complex_ratio, floor = observe(spec, zero, injection)
    gen = perf_counter() - t
    t_fit = perf_counter()
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        if route == "orig":
            fit = solve(ratio.real, abs(observed[1]) / floor[:, None], acquisition.mask, mode,
                        calibrated_wavenumber=calibration, scratch=OUT)
        else:
            if mode == "phase_corr_cal":
                ratio = acquisition.estimate(observed, mode, "main")
            sigma_spec = None
            if prior is not None:
                sample_floor, ref_floor = acquisition.outside_floors[:, :, None]
                sigma_spec = np.hypot(sample_floor, abs(ratio) * ref_floor) / np.maximum(abs(observed[1]), 1e-30) / np.sqrt(2.)
            fit = fit_blind(complex_ratio if mode == "complex" else ratio.real, observed[1], floor,
                            acquisition.freq, calibration, route, complex_fit=mode == "complex", prior=prior, sigma_spec=sigma_spec)
    return {"spec": spec, "route": route, "mode": mode, "observation_sha256": fp,
            "floor_by_roi": floor.tolist(), "generation_seconds": gen, "fit_seconds": perf_counter()-t_fit,
            "wall_seconds": perf_counter() - t, "pid": os.getpid(), "fit": fit}

def score_zero(sealed):
    hashes = {p.name: digest(p) for p in sealed}
    seal = OUT / "zero_blind_seal.json"
    write(seal, hashes)
    generated = read(SCORE_DE03_JSON)["generated"]
    truth = np.asarray(generated, dtype=float)
    opt = np.asarray(read(FIT_DE03_JSON)["finite_scan_8x"]["full"]["parameters"], dtype=float)
    scores = {}
    for path in sealed:
        if digest(path) != hashes[path.name]:
            raise ValueError("Blind checkpoint hash changed")
        row = read(path)
        scores[row["mode"]] = assay = {}
        for method, channel in row["fit"]["methods"].items():
            best = channel["best"]
            params = np.asarray(best["parameters"])
            err = (params[:7] - opt) * ERROR_UNITS
            err_true = (params[:7] - truth) * ERROR_UNITS
            opd_err = float(params[7] - 2.) if row["mode"] == "complex" else None
            assay[method] = dict(error_vs_theta_opt=err.tolist(), error_vs_theta_true=err_true.tolist(),
                                 opd_error_nm=opd_err, solver_success=best["success"],
                                 pass_gate=bool(best["success"] and abs(err[0]) < .05
                                                and (opd_err is None or abs(opd_err) < .05)))
    return {"theta_opt": opt.tolist(), "theta_true": truth.tolist(), "scores": scores,
            "passed": all(v["pass_gate"] for a in scores.values() for v in a.values())}

def zero_one(mode):
    spec = case("qualification_zero", 0)
    path = OUT / "checkpoints" / f"zero_{mode}.json"
    record = fit_observation(spec, "mask", zero=True, mode=mode,
                             injection=2. if mode == "complex" else 0.)
    write(path, record)
    return path

def zero():
    t = perf_counter()
    with ProcessPoolExecutor(2, initializer=setup) as pool:
        sealed = list(pool.map(zero_one, ("real_proj", "complex")))
    row = score_zero(sealed)
    row["wall_seconds"] = perf_counter() - t
    write(OUT / "zero.json", row)
    print(row, flush=True)
    if not row["passed"]:
        raise RuntimeError("Zero closure failed")

def environment():
    import sys
    if sys.version_info[:3] != (3, 12, 4) or not sys.dont_write_bytecode:
        raise RuntimeError("Use Python 3.12.4 -B")
    variables = ("PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS",
                 "OMP_NUM_THREADS", "MKL_NUM_THREADS")
    if any(os.environ.get(v) != "1" for v in variables):
        raise RuntimeError("Set bytecode suppression and thread limits before starting")
    return {"python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__,
            **{v: os.environ[v] for v in variables}}

if __name__ == "__main__":
    import sys
    environment()
    if not (OUT / "frozen_before.json").is_file():
        raise RuntimeError("Missing frozen before snapshot")
    if sys.argv[1] == "zero":
        zero()
    else:
        from benchmark import benchmark
        benchmark()

