"""Fit the central air gap with measured-in-simulation wedge and layers fixed."""
import argparse
import ast
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy.fft import fft, rfft, rfftfreq
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.signal import find_peaks
from scipy.special import j1

from prepare_run_v1 import ROOT, RESULTS, UPSTREAM

RUN = ROOT / RESULTS / "michelson_5roi_tilt001_20261129_v1"
BUNDLE = ROOT / UPSTREAM / "bundle"
GEOMETRY = ROOT / UPSTREAM / "collection_20261021_111120/data/known.json"
INSTRUMENT = ROOT / UPSTREAM / "data/instrument.npz"
CONFIG = RUN / "preflight_01/overrides/config.json"
COLLECTED = RUN / "collected_01/output"
OBSERVATION = COLLECTED / "guard_filon_correction_01/data.npz"
NODES = COLLECTED / "aggregate_cpu_fullband_01"
GAP_BOUNDS_UM = (95.0, 105.0)
BANDS = {"full": (200.0, 600.0), "trim": (220.0, 598.0)}
STEP_M = 80e-9

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def extract(path, names, namespace):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    functions = {
        node.name: node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    }
    if functions.keys() != set(names):
        raise ValueError(f"Missing required functions in {path}")
    module = ast.Module(body=list(functions.values()), type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace

class Cavity:
    """Same nominal 13-path p-polarized TMM and disk averaging as blind_fit_v2."""
    def __init__(self, wavelengths, config, geometry):
        mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
        carrier = extract(BUNDLE / "code/model.py", ("center_carrier",), {})["center_carrier"]
        invariant = np.linalg.norm(carrier(wavelengths, geometry["planes"], np), axis=1)
        n = mats["indices"](wavelengths)
        u = (wavelengths / 1000)**2
        constants = ((.683740494, .004603528690), (.420323613, .01339688560),
                     (.585027480, 64.49327320))
        n[0] = np.sqrt(1 + sum(b*u/(u-c) for b, c in constants))
        cos_theta = np.sqrt(1 - (invariant / n)**2 + 0j)
        admittance = n / cos_theta
        r0 = (admittance[0] - admittance[1]) / (admittance[0] + admittance[1])
        tt = 4*admittance[0]*admittance[1] / (admittance[0] + admittance[1])**2
        rstack = mats["rt"](wavelengths, n[1:], config["film_nm"], invariant)[0]
        paths = [r0, *(tt*rstack * (-r0*rstack)**i for i in range(12))]
        self.dc = sum(abs(x)**2 for x in paths)
        self.q = 4*np.pi*np.sqrt(1 - invariant**2)/wavelengths
        slope = np.tan(np.deg2rad(config["wedge_deg"]))
        offsets_nm = np.asarray(geometry["centers_nm"]) @ slope
        radius_nm = config["radius_nm"] * np.linalg.norm(slope)
        self.offset_phase = np.exp(1j*offsets_nm[:, None]*self.q)
        self.harmonics = []
        for m in range(1, 13):
            corr = sum(paths[j+m]*paths[j].conj() for j in range(13-m))
            z = m*self.q*radius_nm
            average = np.ones_like(z)
            np.divide(2*j1(z), z, out=average, where=abs(z) > 1e-14)
            self.harmonics.append(2*corr*average)

    def evaluate(self, gap_um, derivative=False):
        phase = self.offset_phase * np.exp(1j*1000*gap_um*self.q)
        power = phase.copy()
        value = np.broadcast_to(self.dc, phase.shape).copy()
        jac = np.zeros_like(value) if derivative else None
        for m, coeff in enumerate(self.harmonics, 1):
            part = power * coeff
            value += part.real
            if derivative:
                jac -= (m*1000*self.q) * part.imag
            power *= phase
        return value, jac

class PecFilon:
    """Linear finite-OPD response using only independent PEC cross terms."""
    def __init__(self, mult, opd, knots, cross_spline, slow_opd, weight_axis, electron):
        n = len(opd) - 1
        self.nfft = n*mult
        self.ds = 1/(self.nfft*STEP_M)
        low, high = 1e9/weight_axis[-1], 1e9/weight_axis[0]
        ilo, ihi = int(np.ceil(low/self.ds)), int(np.floor(high/self.ds))
        self.indices = slice(ilo, ihi+1)
        primary_sigma = self.ds * np.arange(ilo, ihi+1)
        self.nfreq = len(primary_sigma)
        self.time_indices = np.mod(np.arange(-n//2, n//2+1), self.nfft)
        self.time_basis = CubicSpline(slow_opd, np.eye(len(slow_opd)), axis=0)(opd).T.copy()
        self.filon = np.sinc(opd*self.ds)**2

        def spectrum(sigma):
            wl = 1e9/sigma
            weight = 1e9/sigma**2 * np.interp(wl, weight_axis, electron)/electron.max()
            return cross_spline(wl) * weight[:, None, None]

        self.cross = np.empty((len(slow_opd), 5, self.nfreq), complex)
        for first in range(0, self.nfreq, 4096):
            sub = slice(first, first+4096)
            self.cross[:, :, sub] = spectrum(primary_sigma[sub]).transpose(1, 2, 0)
        gl_node, gl_weight = np.polynomial.legendre.leggauss(8)

        def gl(a, b):
            return (a+b)/2+(b-a)/2*gl_node, (b-a)/2*gl_weight

        endpoints = primary_sigma[[0, -1]]
        def phase_at(sigma):
            return np.exp(-2j*np.pi*opd[:, None]*sigma[None, :])

        edge = []
        for i, c in enumerate(endpoints):
            a, b = (c-self.ds, c) if i == 0 else (c, c+self.ds)
            sigma, weight = gl(a, b)
            triangular = (sigma-a)/self.ds if i == 0 else (b-sigma)/self.ds
            kernel = phase_at(sigma) @ (weight*triangular)
            coeff = self.time_basis.T @ self.cross[:, :, 0 if i == 0 else -1]
            edge.append((-2*np.real(kernel[:, None]*coeff)).T)
        strips = []
        for a, b in ((low, endpoints[0]), (endpoints[1], high)):
            sigma, weight = gl(a, b)
            coeff = spectrum(sigma)
            phase = phase_at(sigma)
            strips.extend(sigma)
            for i in range(len(sigma)):
                cross_t = self.time_basis.T @ coeff[i]
                edge.append((2*weight[i]*np.real(phase[:, i, None]*cross_t)).T)
        self.edge_ac = np.stack(edge)
        self.wavelengths = 1e9/np.r_[primary_sigma, endpoints, strips]
        self.opd = opd

    def ac(self, rho):
        ac = np.zeros((5, len(self.opd)))
        fft_input = np.zeros((5, self.nfft), complex)
        for cross, basis in zip(self.cross, self.time_basis):
            fft_input[:, self.indices] = cross * rho[:, :self.nfreq]
            values = fft(fft_input, axis=1, workers=2)[:, self.time_indices]
            ac += 2*self.ds*values.real*basis
        return ac*self.filon + np.einsum("rj,jrt->rt", rho[:, self.nfreq:], self.edge_ac)

def read_reference():
    quality = load(COLLECTED / "postproduction_dependency_01/recovery_guard/report.json")
    holdout = {x["wavelength_nm"] for x in quality["holdouts"]}
    rows = []
    for file in sorted(NODES.glob("wave_*/node.npz")):
        wave = float(file.parent.name.removeprefix("wave_").replace("p", "."))
        if wave in holdout:
            continue
        with np.load(file, allow_pickle=False) as z:
            rows.append((wave, file, z["slow_opd_m"], z["reference_cross_slow"]))
    rows.sort(key=lambda row: row[0])
    if len(rows) != 85 or any(not np.array_equal(row[2], rows[0][2]) for row in rows):
        raise ValueError("The independent PEC archive must have 85 common-OPD training nodes")
    wave = [row[0] for row in rows]
    spline = CubicSpline(wave, np.stack([row[3] for row in rows]), axis=0)
    return spline, rows[0][2], wave, {str(row[0]): hash_file(row[1]) for row in rows}

def point_fits(wavelengths, ratio, config, geometry):
    scan_grid = np.linspace(*GAP_BOUNDS_UM, 1001)
    scan_model = Cavity(wavelengths[::16], config, geometry)
    coarse = ratio[:, ::16]
    errors = np.array([np.sqrt(np.mean((scan_model.evaluate(x)[0]-coarse)**2))
                       for x in scan_grid])
    order = sorted(set(find_peaks(-errors)[0]) | {int(errors.argmin())}, key=errors.__getitem__)
    model = Cavity(wavelengths, config, geometry)
    records = []
    for label, (lo, hi) in BANDS.items():
        keep = (wavelengths >= lo) & (wavelengths <= hi)
        for i in order[:5] if label == "full" else order[:1]:
            fit = least_squares(
                lambda x: (model.evaluate(x[0])[0] - ratio)[:, keep].ravel(),
                [scan_grid[i]],
                jac=lambda x: model.evaluate(x[0], derivative=True)[1][:, keep].reshape(-1, 1),
                bounds=GAP_BOUNDS_UM, x_scale=.05, max_nfev=28, gtol=1e-11, ftol=1e-12, xtol=1e-12,
            )
            records.append({"band": label, "initial_gap_um": float(scan_grid[i]),
                            "gap_um": float(fit.x[0]), "rmse": float(np.sqrt(np.mean(fit.fun**2))),
                            "bins_per_roi": int(keep.sum()), "status": int(fit.status)})
    if not any(row["status"] > 0 for row in records if row["band"] == "full"):
        raise ValueError("No converged full-band point-frequency solution")
    return records, scan_grid, errors

def gap_fit(calc, points, ratio, selections, starts):
    results, fits = {}, {}
    @lru_cache(maxsize=3)
    def evaluate(gap):
        value, jac = calc(gap)
        return value, jac
    for label, keep in selections.items():
        gap = float(starts[label])
        trajectory = []
        for _ in range(7):
            value, jac = evaluate(gap)
            error = value[:, keep] - ratio[:, keep]
            gradient = jac[:, keep]
            update = -float(np.vdot(error, gradient).real/np.vdot(gradient, gradient).real)
            trajectory.append({"gap_um": gap, "rmse": float(np.sqrt(np.mean(error**2))),
                               "gauss_newton_update_nm": 1000*update})
            if abs(update) < 1e-7:
                break
            if abs(update) >= .01 or not GAP_BOUNDS_UM[0] <= gap+update <= GAP_BOUNDS_UM[1]:
                raise ValueError(f"Finite-scan {label} update left the local basin: {update}")
            gap += update
        else:
            raise ValueError(f"Finite-scan {label} fit did not converge")
        fits[label] = value
        row = trajectory[-1]
        results[label] = {**row, "range_nm": list(BANDS[label]), "bins_per_roi": int(keep.sum()),
                          "per_roi_rmse": np.sqrt(np.mean(error**2, axis=1)).tolist(),
                          "trajectory": trajectory}
        print(f"Filon {points}x {label}: L={gap:.10f} um RMS={row['rmse']:.8g}", flush=True)
    return results, fits

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--factors", nargs="+", type=int, choices=(4, 8), default=[4, 8])
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    observation_sha = hash_file(OBSERVATION)
    if observation_sha != load(OBSERVATION.with_name("report.json"))["data_sha256"]:
        raise ValueError("Observation SHA-256 mismatch")
    settings = load(CONFIG)
    case = settings["case"]
    fixed = {"wedge_deg": [case["beta_x_deg"], case["beta_y_deg"]],
             "film_nm": case["film_nm"],
             "radius_nm": settings["spatial"]["roi_diameter_m"]*0.5e9}
    geometry = load(GEOMETRY)
    with np.load(OBSERVATION, allow_pickle=False) as obs:
        opd = obs["opd_m"]
        if len(opd) != 200001 or not np.allclose(np.diff(opd), STEP_M, rtol=0, atol=5e-17):
            raise ValueError("Unexpected OPD grid")
        native_sigma = rfftfreq(len(opd)-1, STEP_M)
        mask = np.all(obs["mask_8x"] & obs["mask_4x"], axis=0)
        wavelengths = 1e9/native_sigma[mask]
        selections = {k: (wavelengths >= lo) & (wavelengths <= hi) for k, (lo, hi) in BANDS.items()}
        ratios = {m: obs[f"ratio_{m}x"][:, mask] for m in args.factors}
        obs8 = obs["ratio_8x"][:, mask]
        refs = {m: (obs[f"reference_ac_{m}x"], obs[f"reference_spectrum_{m}x"]) for m in args.factors}
    started = time.perf_counter()
    point, scan_gap, scan_rmse = point_fits(wavelengths, obs8, fixed, geometry)
    starts = {label: min((row for row in point if row["band"] == label and row["status"] > 0),
                         key=lambda row: row["rmse"])["gap_um"] for label in BANDS}
    print(f"Point-frequency seeds: {starts}", flush=True)
    spline, slow_opd, knots, node_hashes = read_reference()
    with np.load(INSTRUMENT, allow_pickle=False) as inst:
        instrument = (inst["internal_nm"], inst["electron_weight"])
    answer, arrays = {}, {"wavelength_nm": wavelengths, "period_scan_gap_um": scan_gap,
                         "period_scan_rmse": scan_rmse}
    for m in dict.fromkeys(args.factors):
        optical = PecFilon(m, opd, knots, spline, slow_opd, *instrument)
        ref_ac = optical.ac(np.ones((5, len(optical.wavelengths))))
        ref_spec = rfft(ref_ac[:, :-1], axis=1, workers=2)
        obs_ac, obs_fft = refs[m]
        closure = {
            "ac": float(np.max(abs(ref_ac-obs_ac))/np.max(abs(obs_ac))),
            "complex_spectrum": float(np.max(abs(ref_spec-obs_fft))/np.max(abs(obs_fft))),
        }
        if max(closure.values()) >= 1e-11:
            raise ValueError(f"Independent PEC numerical closure failed: {closure}")
        pec = ref_spec[:, mask]
        projection = pec.conj()/abs(pec)**2
        cavity = Cavity(optical.wavelengths, fixed, geometry)
        def project(rho):
            spectrum = rfft(optical.ac(rho)[:, :-1], axis=1, workers=2)
            return (spectrum[:, mask]*projection).real
        def calc(gap_um):
            rho, derivative = cavity.evaluate(gap_um, derivative=True)
            return project(rho), project(derivative)
        rows, curves = gap_fit(calc, m, ratios[m], selections, starts)
        answer[str(m)] = {"reference_closure": closure, "fits": rows}
        arrays[f"observed_{m}x"] = ratios[m]
        arrays.update({f"{band}_fit_{m}x": curve for band, curve in curves.items()})
        del calc, project, optical, cavity
    args.output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(args.output/"fit_arrays.npz", **arrays)
    result = {"method": "Single-parameter 13-path disk-averaged TMM times independent PEC; exact linear Filon finite-scan operator with GL8 endpoint strips.",
              "fixed": fixed, "bounds_um": GAP_BOUNDS_UM, "nominal_roi_assignment": ["C","X-","X+","Y-","Y+"],
              "observation_sha256": observation_sha, "config_sha256": hash_file(CONFIG),
              "instrument_sha256": hash_file(INSTRUMENT), "geometry_sha256": hash_file(GEOMETRY),
              "pec_support_sha256": node_hashes, "point_frequency_profiles": point,
              "finite_scan_fits": answer, "elapsed_seconds": time.perf_counter()-started}
    (args.output/"fit.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__":
    main()
