"""Blind local-CPU joint inversion of the five 0.01-degree ROI spectra."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.optimize import least_squares
from scipy.signal import find_peaks
from scipy.special import j1

from fit_gap_v1 import (BANDS, BUNDLE, GEOMETRY, INSTRUMENT, OBSERVATION,
                        STEP_M, PecFilon, extract, hash_file, load, read_reference)

NAMES = ("gap_um", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm")
LOWER = np.array([95., -.05, -.05, 20., 1., 30., 30.])
UPPER = np.array([105., .05, .05, 40., 20., 50., 50.])
SCALE = np.array([.1, .001, .001, 10., 10., 10., 10.])
TEMPLATES = (
    (.002, -.003, 24., 6., 34., 46.),
    (-.004, .005, 36., 15., 46., 34.),
    (.008, .007, 28., 13., 37., 43.),
)

class PointModel:
    """The earlier 13-path p-polarized TMM with circular pupil averaging."""
    def __init__(self, wave, geometry):
        self.wave = wave
        self.centers = np.asarray(geometry["centers_nm"])
        self.radius_nm = 100_000.
        mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
        carrier = extract(BUNDLE / "code/model.py", ("center_carrier",), {})["center_carrier"]
        self.rt = mats["rt"]
        self.transverse = np.linalg.norm(carrier(wave, geometry["planes"], np), axis=1)
        self.n = mats["indices"](wave)
        u = (wave/1000)**2
        self.n[0] = np.sqrt(1+sum(b*u/(u-c) for b,c in
                                 ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
        q = self.n/np.sqrt(1-(self.transverse/self.n)**2+0j)
        self.r0 = (q[0]-q[1])/(q[0]+q[1])
        self.tt = 4*q[0]*q[1]/(q[0]+q[1])**2
        self.q = 4*np.pi*np.sqrt(1-self.transverse**2)/wave

    @lru_cache(maxsize=2)
    def film_terms(self, film):
        reflect = self.rt(self.wave, self.n[1:], film, self.transverse)[0]
        paths = [self.r0, *(self.tt*reflect*(-self.r0*reflect)**i for i in range(12))]
        dc = sum(abs(p)**2 for p in paths)
        return dc, [2*sum(paths[j+m]*paths[j].conj() for j in range(13-m)) for m in range(1,13)]

    def evaluate(self, params):
        slope = np.tan(np.deg2rad(params[1:3]))
        local = 1000*params[0]+self.centers@slope
        radius = self.radius_nm*np.linalg.norm(slope)
        phase = np.exp(1j*local[:, None]*self.q)
        phase_m = phase.copy()
        dc, terms = self.film_terms(tuple(params[3:]))
        y = np.broadcast_to(dc, phase.shape).copy()
        for m, coeff in enumerate(terms, 1):
            z = m*self.q*radius
            average = np.ones_like(z)
            np.divide(2*j1(z), z, out=average, where=abs(z)>1e-14)
            y += (coeff*average*phase_m).real
            phase_m *= phase
        return y

def rms(x):
    return float(np.sqrt(np.mean(x*x)))

def point_search(wave, observed, geometry, keep_by_band):
    coarse_wave, coarse_obs = wave[::24], observed[:, ::24]
    coarse = PointModel(coarse_wave, geometry)
    lc = np.linspace(LOWER[0], UPPER[0], 1001)
    profiles = np.array([[rms(coarse.evaluate([gap, *t])-coarse_obs) for gap in lc]
                         for t in TEMPLATES])
    pool = []
    for template, trace in enumerate(profiles):
        for i in set(find_peaks(-trace)[0]) | {int(trace.argmin())}:
            pool.append((trace[i], float(lc[i]), template))
    starts = []
    for _, gap, i in sorted(pool):
        if all(abs(gap-x[0])>.04 for x in starts):
            starts.append((gap, *TEMPLATES[i]))
        if len(starts)==6:
            break
    runs = []
    for start in starts:
        fit = least_squares(lambda x: (coarse.evaluate(x*SCALE)-coarse_obs).ravel(),
                            np.array(start)/SCALE, bounds=(LOWER/SCALE, UPPER/SCALE),
                            max_nfev=65, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        row = {"initial": start, "solution": (fit.x*SCALE).tolist(), "rmse": rms(fit.fun),
               "status": fit.status, "nfev": fit.nfev}
        runs.append(row)
        print(f"Coarse basin {start[0]:.3f}: L={row['solution'][0]:.8f}, RMS={row['rmse']:.7g}", flush=True)
    seed = np.asarray(min(runs, key=lambda r:r["rmse"])["solution"])
    model = PointModel(wave, geometry)
    fits = {}
    for label, keep in keep_by_band.items():
        fit = least_squares(lambda x: (model.evaluate(x*SCALE)-observed)[:, keep].ravel(),
                            seed/SCALE, bounds=(LOWER/SCALE, UPPER/SCALE),
                            max_nfev=22, ftol=1e-9, xtol=1e-9, gtol=1e-9)
        if not fit.success:
            raise RuntimeError(f"Point-frequency fit {label} did not converge: {fit.message}")
        fits[label] = {"parameters": (fit.x*SCALE).tolist(), "rmse": rms(fit.fun),
                       "status": fit.status, "nfev": fit.nfev}
        print(f"Native point {label}: {fits[label]}", flush=True)
    return model, fits, runs, lc, profiles

def jacobian_point(model, x):
    step = 1e-4
    return np.column_stack([
        ((model.evaluate((x+d*step)*SCALE)-model.evaluate((x-d*step)*SCALE))/(2*step)).ravel()
        for d in np.eye(len(x))
    ])

def refine(project, point_model, start, observed, keep):
    masked = np.tile(keep, observed.shape[0])
    x = np.asarray(start)/SCALE
    trajectory, final_jac = [], None
    fitted = project(x*SCALE)
    for i in range(5):
        error = (fitted-observed).ravel()[masked]
        jac = jacobian_point(point_model, x)[masked]
        step, _, _, singular = np.linalg.lstsq(jac, -error, rcond=None)
        trajectory.append({"parameters": (x*SCALE).tolist(), "rmse": rms(error),
                           "proposed_step_scaled_linf": float(np.linalg.norm(step, np.inf))})
        final_jac = singular
        if np.linalg.norm(step, np.inf) < 2e-6 or i==4:
            break
        accepted = False
        for alpha in (1., .5, .25):
            trial = np.clip(x+alpha*step, LOWER/SCALE, UPPER/SCALE)
            values = project(trial*SCALE)
            if rms((values-observed).ravel()[masked]) <= rms(error):
                x, fitted = trial, values
                accepted = True
                break
        if not accepted:
            trajectory[-1]["point_jacobian_step_rejected"] = True
            break
    residual = (fitted-observed)[:, keep]
    print("Finite scan:", trajectory[-1], flush=True)
    result = {**trajectory[-1], "bins_per_roi": int(keep.sum()),
              "per_roi_rms": np.sqrt(np.mean(residual**2, axis=1)).tolist(),
              "trajectory": trajectory, "point_jacobian_singular_values": final_jac.tolist(),
              "point_jacobian_condition": float(final_jac[0]/final_jac[-1])}
    return result, fitted

def projection(mult, opd, archive, mask, reference, instrument, geometry):
    optical = PecFilon(mult, opd, *reference, *instrument)
    ac = optical.ac(np.ones((5,len(optical.wavelengths))))
    ref = rfft(ac[:, :-1], axis=1, workers=2)
    stored_ac, stored_ref = archive
    closure = {"ac": float(np.max(abs(ac-stored_ac))/np.max(abs(stored_ac))),
               "complex_spectrum": float(np.max(abs(ref-stored_ref))/np.max(abs(stored_ref)))}
    if max(closure.values()) > 1e-11:
        raise ValueError(f"PEC unit response differs from the independent archive: {closure}")
    ref = ref[:, mask]
    weight = ref.conj()/abs(ref)**2
    model = PointModel(optical.wavelengths, geometry)
    def predict(params):
        s = rfft(optical.ac(model.evaluate(params))[:, :-1], axis=1, workers=2)
        return (s[:, mask]*weight).real
    return predict, closure

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    sha = hash_file(OBSERVATION)
    if sha != load(OBSERVATION.with_name("report.json"))["data_sha256"]:
        raise ValueError("Incorrect input NPZ hash")
    geometry = load(GEOMETRY)
    with np.load(OBSERVATION, allow_pickle=False) as archive:
        opd = archive["opd_m"]
        if len(opd) != 200001 or not np.allclose(np.diff(opd), STEP_M, rtol=0, atol=5e-17):
            raise ValueError("Unexpected acquisition grid")
        mask = np.all(archive["mask_4x"] & archive["mask_8x"], axis=0)
        wave = 1e9/rfftfreq(len(opd)-1, STEP_M)[mask]
        observations = {m: archive[f"ratio_{m}x"][:, mask] for m in (4,8)}
        refs = {m: (archive[f"reference_ac_{m}x"], archive[f"reference_spectrum_{m}x"]) for m in (4,8)}
    keep = {k: (wave>=lo)&(wave<=hi) for k,(lo,hi) in BANDS.items()}
    model, points, searched, grid, traces = point_search(wave, observations[8], geometry, keep)
    (args.output/"point_fit.json").write_text(json.dumps({"fits":points,"basins":searched}, indent=2)+"\n")
    np.savez_compressed(args.output/"search.npz", cavity_um=grid, rms=traces)
    spline, slow_opd, knots, hashes = read_reference()
    reference = (knots,spline,slow_opd)
    with np.load(INSTRUMENT, allow_pickle=False) as archive:
        instrument = (archive["internal_nm"], archive["electron_weight"])
    project, closure8 = projection(8,opd,refs[8],mask,reference,instrument,geometry)
    fits, curves = {}, {}
    for band, selection in keep.items():
        fits[band], curves[band] = refine(project,model,points[band]["parameters"],observations[8],selection)
    del project
    project, closure4 = projection(4,opd,refs[4],mask,reference,instrument,geometry)
    checks = {}
    for band, selection in keep.items():
        y4 = project(fits[band]["parameters"])
        checks[band] = {"same_parameters_rms_4x": rms((y4-observations[4])[:,selection]),
                        "prediction_rms_difference_4x_8x": rms((y4-curves[band])[:,selection])}
    np.savez_compressed(args.output/"fit_arrays.npz", wavelength_nm=wave, observed=observations[8],
                        full_fit=curves["full"], trim_fit=curves["trim"])
    final = {
        "parameters": NAMES, "lower": LOWER.tolist(), "upper": UPPER.tolist(),
        "point_jacobian_parameter_scales": SCALE.tolist(), "input_sha256": sha,
        "source_sha256": hash_file(Path(__file__)), "geometry_sha256": hash_file(GEOMETRY),
        "instrument_sha256": hash_file(INSTRUMENT), "pec_node_file_hashes": hashes,
        "bands_nm": BANDS, "method": "13-path TMM circular average, point-frequency multiple starts, "
        "8x Filon finite-scan residual refined with scaled point-frequency Jacobian.",
        "point_fit": points, "closure_8x": closure8, "closure_4x": closure4,
        "finite_scan_8x": fits, "grid_checks": checks, "elapsed_seconds": time.perf_counter()-start,
    }
    file = args.output/"fit.json"
    file.write_text(json.dumps(final, indent=2)+"\n")
    (args.output/"fit.sha256").write_text(hash_file(file)+"  fit.json\n")

if __name__=="__main__":
    main()
