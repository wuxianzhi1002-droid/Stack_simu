"""Stage 2 acquisition and deterministic paired Monte Carlo design."""
import os
from pathlib import Path
import sys
from functools import cached_property

for thread_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_var] = "1"
sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "external_fts_noise_budget_20261203_v1"))

import numpy as np
from scipy.fft import rfft, irfft, rfftfreq
from scipy.interpolate import CubicSpline
from scipy.special import j1

from physics_chain import (
    N_FFT, Q_E, PointModel, load_frozen_bundle, responsivity_a_per_w, uv_si_qe,
    scan_and_tia_response, detector_circuit_params,
)
from stage1_bias_sweep import (
    air_refractive_index_uv, c79_refractive_index,
    eval_point_with_custom_layers_and_centers,
)
from stage1_random_covariance import build_orthonormal_poly_basis

from spectral_acquisition import OUT, WORKPOINT, SpectralAcquisition, validate_contract
from monitor import acquire_monitor, colored_lamp, tap_fraction
SEED = 20261204
ESTIMATORS = ("real_proj", "mag_ratio", "phase_corr_cal")
TOP = ("E1", "C2a", "A1_unmon", "C1", "C3", "C5_B1b_E2")
LEVELS = {
    "A1": (.0005,.0015,.005), "A2a": (.005,.02,.1), "A2b": (.001,.003,.01),
    "A3": (.001,.003,.01), "B1a": (.0002,.0005,.002),
    "B1b": ((.005,1e-4),(.01,3e-4),(.05,.001)),
    "B2a": ((.2,.1),(.5,.3),(2.,1.)),
    "B2b": ((2e-4,1e-4),(5e-4,3e-4),(.002,.001)),
    "B3": (1.,3.,10.), "B4": (.05,.15,.5), "B5": (1e-5,5e-5,2e-4),
    "C1": (2.,5.,15.), "C2a": (.5,1.5,4.), "C2b": (.5,1.5,5.),
    "C3": (2.,5.,15.), "C4a": (.5,1.5,5.), "C4b": (.02,.05,.15),
    "C4c": ((.01,1e-4),(.03,5e-4),(.1,.002)),
    "C5": (2.,5.,30.), "D1": ((1.,.001,.1),(3.,.003,.3),(10.,.01,1.)),
    "D2a": (.001,.003,.01), "D2b": (.0005,.0015,.005),
    "D3": (.001,.005,.02), "E2": (.002,.005,.015),
    "ENV_COMMON": ((.2,100.),(.5,300.),(2.,1000.)), "E1": (1.,1.,1.),
}


def case(batch, seed, tier=1, point="main", factor="all", strategy="delayed", zpd=None, c4="drift"):
    label = f"{batch}_{point}_{tier}_{factor}_{strategy}_{c4}_{seed:02d}"
    if zpd is not None:
        label += f"_z{zpd:+g}"
    return dict(case_id=label, batch=batch, seed=seed, tier=tier, point=point,
                factor=factor, strategy=strategy, zpd=zpd, c4=c4)


def cases(batch):
    if batch == "mc1":
        return [case(batch, s, t, point="low" if f == "E1" and t == 2 else "main", factor=f)
                for f in TOP for t in (1, 2) for s in range(10)]
    if batch == "mc2":
        return [case(batch, s, t, point=p, c4=ablation)
                for p, t, ablation in (("main", 0, "drift"), ("main", 1, "drift"),
                                       ("main", 2, "drift"), ("low", 1, "drift"),
                                       ("main", 1, "cancel"), ("main", 1, "full_differential"))
                for s in range(10)]
    if batch == "mc3":
        return [case(batch, s, strategy=m)
                for m in ("fixed", "delayed", "simultaneous_power_monitor") for s in range(10)]
    if batch == "mc4":
        return [case(batch, s, factor="zpd", zpd=sign*z)
                for z in (.5, 2., 5., 10., 30.) for sign in (-1, 1) for s in range(10)]
    if batch == "finite_audit":
        criteria = {
            "mc1": {"factor": "E1", "point": "main", "tier": 1, "seed": 0},
            "mc2": {"point": "main", "tier": 1, "c4": "drift", "seed": 0},
            "mc3": {"strategy": "simultaneous_power_monitor", "seed": 0},
            "mc4": {"zpd": 30., "seed": 0},
        }
        selected = []
        for source, filters in criteria.items():
            match, = [spec for spec in cases(source)
                      if all(spec[key] == value for key, value in filters.items())]
            selected.append(match)
        return selected
    if batch == "smoke":
        return [case(batch, 0, factor="E1"), case(batch, 1),
                case(batch, 2, strategy="simultaneous_power_monitor"),
                case(batch, 3, factor="zpd", zpd=-5.)]
    raise ValueError(batch)


def draw_perturbations(spec, rng, zero):
    factor = spec["factor"]
    selected = {"A1_unmon": {"A1"}, "C5_B1b_E2": {"C5", "B1b", "E2"}}.get(factor, {factor})
    positive = {"A1", "B5", "C2a", "C3", "D2a", "D2b", "D3", "E1", "E2"}
    signed_parts = {"B1b": {0}, "B2a": {0}, "B2b": {0}, "C4c": {0}}
    values = {}
    for key, levels in LEVELS.items():
        value = np.asarray(levels[spec["tier"]], dtype=float)
        sign = rng.choice((-1., 1.), size=value.shape)
        if key in positive:
            sign = np.ones_like(value)
        elif key in signed_parts:
            sign[1:] = 1
        active = not zero and (factor == "all" or key in selected)
        values[key] = (value * sign * active).tolist()
    if factor == "all":
        scale = {"drift": .01, "cancel": 0., "full_differential": 1.}[spec["c4"]]
        values["C4a"] *= scale
        values["C4b"] *= scale
    if spec["zpd"] is not None and not zero:
        values["C5"] = spec["zpd"]
    return values


def eval_point_film_n_k_physical(model: PointModel, wave: np.ndarray, params: np.ndarray, rel_dn: float = 0.0, rel_dk: float = 0.0, abs_dk: float = 0.0) -> np.ndarray:
    """Evaluate 13-path PointModel with perturbed film n (real) and k (imag)."""
    from fit_seven_v1 import BUNDLE, extract
    mats = extract(BUNDLE / "frozen/interfaces.py", ("indices", "silica_n", "rt"), {"np": np})
    n_arr = mats["indices"](wave).copy()
    n_arr[0] = c79_refractive_index(wave)
    n_real = n_arr.real.copy()
    n_imag = n_arr.imag.copy()
    n_real[1:] *= (1.0 + rel_dn)
    n_imag[1:] = np.maximum(n_imag[1:] * (1.0 + rel_dk) + abs_dk, 0.0)
    n_pert = n_real + 1j * n_imag

    q = n_pert / np.sqrt(1.0 - (model.transverse / n_pert) ** 2 + 0j)
    r0 = (q[0] - q[1]) / (q[0] + q[1])
    tt = 4.0 * q[0] * q[1] / ((q[0] + q[1]) ** 2)
    reflect = mats["rt"](wave, n_pert[1:], tuple(params[3:]), model.transverse)[0]
    paths = [r0, *(tt * reflect * (-r0 * reflect) ** i for i in range(12))]
    dc = sum(np.abs(p) ** 2 for p in paths)
    terms = [2.0 * sum(paths[j + m] * paths[j].conj() for j in range(13 - m)) for m in range(1, 13)]

    slope = np.tan(np.deg2rad(params[1:3]))
    local = 1000.0 * params[0] + model.centers @ slope
    radius = model.radius_nm * np.linalg.norm(slope)
    phase = np.exp(1j * local[:, None] * model.q)
    phase_m = phase.copy()
    y = np.broadcast_to(dc, phase.shape).copy()
    for m, coeff in enumerate(terms, 1):
        z = m * model.q * radius
        avg = np.ones_like(z)
        np.divide(2.0 * j1(z), z, out=avg, where=np.abs(z) > 1e-14)
        y += (coeff * avg * phase_m).real
        phase_m *= phase
    return y


class Acquisition:
    def __init__(self):
        config = validate_contract()
        self.bundle = b = load_frozen_bundle()
        wp = config["stage2_acquisition"]
        self.dt, self.bits = wp["dt_int_s"], wp["adc_bits"]
        self.mask, self.wave, self.freq = b["mask"], b["wave_valid"], b["freq_valid"]
        self.opd = b["opd_m"][:-1]
        self.basis = build_orthonormal_poly_basis(self.opd, 4)
        response = scan_and_tia_response(b["freq_all"], self.dt)[0]
        self.acq = SpectralAcquisition(b, config, responsivity_a_per_w(self.wave, uv_si_qe(self.wave)), response)
        self.model = PointModel(self.wave, b["geometry"])
        self.nominal = self.model.evaluate(b["theta_opt"])
        self.science_fraction = 1 - tap_fraction(self.wave)
        self.color = (self.wave - 400) / 200
        self.cal_sample = [100.0, 0.0, 0.0, 30.0, 10.5, 40.0, 40.0]

    def spectra(self, time_signal):
        return rfft(time_signal - (time_signal @ self.basis) @ self.basis.T, axis=-1)[..., self.mask]

    def components(self, point, response_dc, response_cross, colored=False):
        arm_dc, cross = self.acq.kernels[point]
        scale = self.science_fraction * (self.color if colored else 1.)
        dc = self.acq.photodc(arm_dc, scale * np.broadcast_to(response_dc, self.nominal.shape))
        ac = self.acq.photoac(cross, scale * response_cross)
        return dc, ac

    @cached_property
    def instrument_reference(self):
        return {point: sum(self.components(point, 1., 1.)) for point in self.acq.kernels}

    @cached_property
    def phase_calibration(self):
        check_sample = self.model.evaluate(self.cal_sample)
        calibrated = {}
        for point, reference in self.instrument_reference.items():
            sample = sum(self.components(point, check_sample, check_sample))
            calibrated[point] = self.phase_slope_dz_m(self.spectra(sample) * self.spectra(reference).conj())
        return calibrated

    def phase_slope_dz_m(self, cross):
        step_prod = cross[:, 1:] * cross[:, :-1].conj()
        spacing = self.bundle["freq_all"][1]
        adjacent = np.isclose(np.diff(self.freq), spacing)
        return -np.angle(step_prod[:, adjacent].sum(axis=1)) / (2 * np.pi * spacing)

    def estimate(self, spectra, mode, point):
        sample, ref = spectra
        cross = sample * ref.conj()
        # Maintain the same denominator rule across estimators. The floor only
        # protects numerical underflow; weak noisy bins remain in OLS.
        denom = np.maximum(abs(ref), np.max(abs(ref), axis=-1, keepdims=True) * 1e-12)
        if mode == "mag_ratio":
            return np.abs(sample) / denom
        if mode == "phase_corr_cal":
            dz = self.phase_slope_dz_m(cross) - self.phase_calibration[point]
            cross *= np.exp(2j * np.pi * self.freq * dz[:, None])
        return cross.real / denom**2

    def optical_changes(self, values):
        v = values
        wave, freq, model = self.wave, self.freq, self.model
        theta = self.bundle["theta_opt"]
        dt, dp = v["ENV_COMMON"]
        air0 = air_refractive_index_uv(wave)
        air = (air_refractive_index_uv(wave,dt,dp) + v["B3"]*1e-6)/air0
        laser = np.array([633.])
        eps = v["C1"]*1e-6 + (air_refractive_index_uv(laser,dt,dp)/
                                air_refractive_index_uv(laser)-1)[0]
        shift, scale, angle = v["D1"]
        a = np.deg2rad(angle)
        rotation = np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        centers = (1+scale)*(model.centers @ rotation.T) + [shift*1000,-shift*500]
        dl, vl = v["B2a"]
        db, vb = v["B2b"]
        rel_k, abs_k = v["B1b"]
        delta = np.zeros_like(self.nominal)
        if eps:
            delta += PointModel(wave*(1+eps),self.bundle["geometry"]).evaluate(theta)-self.nominal
        if v["B1a"] or rel_k or abs_k:
            delta += eval_point_film_n_k_physical(model,wave,theta,v["B1a"],rel_k,abs_k)-self.nominal
        if any((dt,dp,v["B3"],v["B4"],v["B5"],dl,vl,db,vb,shift,scale,angle)):
            offsets = model.centers[:,0,None]/250000 * np.full(4,v["B4"])
            delta += eval_point_with_custom_layers_and_centers(
                model,theta,centers_nm=centers,film_offsets_per_roi=offsets,
                n_air_ratio=air,rf_ghost_power_ratio=v["B5"],rf_temp_k=dt,
                vib_sigma_L_nm=vl,vib_sigma_beta_deg=vb,drift_L_nm=dl,drift_beta_deg=db,
            ) - self.nominal
        eq = self.bundle["eq_df"]
        w, rad = eq.iloc[:,0], eq["approx_spectral_radiance_mW_mm2_sr_nm"]
        gain = np.interp(wave-v["A2a"],w,rad)/np.interp(wave,w,rad)
        gain *= 1+v["A2b"]*np.sin(np.pi*(wave-200)/400)
        n = c79_refractive_index(wave)
        angle0 = np.pi/4
        cosine = lambda a: np.sqrt(1-(np.sin(a)/n)**2)
        opd = 2*v["C4a"]*1e-6*(n/cosine(angle0)-1/np.cos(angle0))
        opd += .006*n*(1/cosine(angle0+np.deg2rad(v["C4b"]))-1/cosine(angle0))
        pol, ghost = v["C4c"]
        phase = 2*np.pi*freq*(opd-v["C5"]*1e-9)
        phase += pol*400/wave + np.sqrt(ghost)*np.sin(4*np.pi*n*3e6/wave)
        tilt = 2*np.pi*freq*.003*v["C3"]*1e-6
        if v["C3"]:
            gain *= 2*j1(tilt)/tilt
        u = (wave-400)/200
        loss = 1-v["E2"]*(.6*(1-u)+.4*u*u)
        mix = np.eye(5)
        mix[0,1:] = mix[1:,0] = v["D2a"]
        mix /= mix.sum(axis=1,keepdims=True)
        sample_dc = np.maximum(self.nominal + delta, 0) * np.maximum(gain, 0)
        sample_cross = sample_dc * np.exp(1j * phase)
        return (sample_dc, loss), (sample_cross, loss), mix

    def generate(self, spec, zero=False):
        streams = np.random.SeedSequence([SEED, spec["seed"]]).spawn(7)
        rng, jitter, lamp, fiber, monitor_rng, sample_rng, ref_rng = map(np.random.default_rng, streams)
        values = draw_perturbations(spec, rng, zero)
        point = spec["point"]
        r_dc, r_cross, mix = self.optical_changes(values)
        components = [self.components(point, dc, ac) for dc, ac in zip(r_dc, r_cross, strict=True)]
        dc, ac = (np.stack(x) for x in zip(*components, strict=True))
        dc, ac = mix @ dc, mix @ ac
        if values["C2a"] or values["C2b"]:
            delta = jitter.normal(0, values["C2a"]*1e-9, N_FFT)
            delta += values["C2b"]*1e-9*np.sin(2*np.pi*self.opd/100e-6)
            full_opd = self.bundle["opd_m"]
            ac[0] = CubicSpline(full_opd, np.column_stack((ac[0], ac[0,:,0])),
                                axis=1, bc_type="periodic")(self.opd+delta)
        ac[0] += values["D3"]*1e-4*np.max(abs(ac[0]))*np.cos(2*np.pi*self.opd/610e-9)
        dc[0] *= 1 + values["D3"]
        signal = ac + dc
        a3 = 1 + values["A3"] * np.linspace(-.5, .5, N_FFT)
        signal[0] *= a3
        gray = color = np.zeros((2, N_FFT))
        if values["A1"]:
            gray, color = colored_lamp(lamp, N_FFT, self.dt, values["A1"])
            color_signal = mix @ np.stack([sum(self.components(point, d, a, colored=True))
                                           for d, a in zip(r_dc, r_cross, strict=True)])
            color_signal[0] *= a3
            signal = signal * (1 + gray[:, None]) + color[:, None] * color_signal
        if values["D2b"]:
            f = rfftfreq(N_FFT, self.dt)
            drift = irfft(rfft(fiber.standard_normal((5, N_FFT))) / (1 + (f/.5)**2))
            drift -= drift.mean(axis=-1, keepdims=True)
            signal[0] *= 1 + values["D2b"] * drift / drift.std(axis=-1, keepdims=True)

        reference = self.instrument_reference[point]
        circuit = detector_circuit_params("continuous", self.dt, 1., self.bits, float(reference.max()) * 1.15)
        scale = self.dt / Q_E
        dark = 10e-12 * scale
        lsb = circuit["e_well"] / 2**self.bits
        shot_mean = np.maximum(signal * scale, 0) + dark
        monitor_audit = None
        saturation = 0
        noisy = not zero and (spec["factor"] in ("all", "zpd", "E1"))
        if noisy:
            for i, random in enumerate((sample_rng, ref_rng)):
                analog = random.poisson(shot_mean[i]) + random.normal(0, circuit["sigma_tia_e"], shot_mean[i].shape)
                saturation += int(np.count_nonzero(analog >= circuit["e_well"]))
                signal[i] = np.clip(np.rint(analog / lsb), 0, 2**self.bits - 1) * lsb / scale - dark / scale
        if not zero and spec["strategy"] == "simultaneous_power_monitor":
            monitor, monitor_audit = acquire_monitor(gray, color, self.acq, self.dt, monitor_rng)
            signal /= monitor[:, None]
        observed = self.spectra(signal)
        variance = shot_mean[1].sum(axis=-1)/2 + N_FFT/2 * (circuit["sigma_tia_e"]**2 + lsb**2/12)
        if spec["strategy"] == "fixed":
            observed[1] = self.spectra(reference)
        # For method comparability, use the detector's nominal noise model also
        # to define fixed-reference weights. Monitor correlation is diagnosed,
        # and is not represented by the diagonal reference shot-noise weights.
        snr = np.abs(observed[1]) * scale / np.sqrt(variance[:, None])
        modes = ESTIMATORS if spec["zpd"] is not None else ESTIMATORS[:1]
        observations = [(self.estimate(observed, mode, point), snr, self.mask, mode) for mode in modes]
        return observations, {
            "perturbations": values, "main_detector_saturation_count": saturation,
            "monitor": monitor_audit, "point_current_A_peak": float(reference.max()),
            "dc_mean_A_by_roi_sample_ref": dc.mean(axis=-1).tolist(),
            "reference_spectral_abs_min": float(np.min(abs(observed[1]))),
        }
