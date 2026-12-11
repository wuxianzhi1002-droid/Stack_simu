"""Stage 2 acquisition and deterministic paired Monte Carlo design."""
import os
from pathlib import Path
import sys
import json
from functools import cached_property

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "external_fts_noise_budget_20261203_v1"))

import numpy as np
from scipy.fft import rfft, irfft, rfftfreq
from scipy.interpolate import CubicSpline
from scipy.special import j1

from physics_chain import (
    ROOT, N_FFT, Q_E, PointModel, load_frozen_bundle, compute_radiometric_arrays,
    scan_and_tia_response, detector_circuit_params,
)
from stage1_bias_sweep import (
    air_refractive_index_uv, c79_refractive_index,
    eval_point_with_custom_layers_and_centers,
)
from stage1_random_covariance import build_orthonormal_poly_basis

OUT = ROOT / "work/04_results_and_datasets/external_fts_stage2_mc_20261204_v1"
WORKPOINT = OUT.parent / "external_fts_high_throughput_optiland_20261204_v1/radiometric_stage2_workpoint.json"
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


def case(batch, seed, tier=1, point="main", factor="all", strategy="delayed", zpd=None):
    label = f"{batch}_{point}_{tier}_{factor}_{strategy}_{seed:02d}"
    if zpd is not None:
        label += f"_z{zpd:g}"
    return dict(case_id=label, batch=batch, seed=seed, tier=tier, point=point,
                factor=factor, strategy=strategy, zpd=zpd)


def cases(batch):
    if batch == "mc1":
        return [case(batch, s, t, point="low" if f == "E1" and t == 2 else "main", factor=f)
                for f in TOP for t in (1, 2) for s in range(10)]
    if batch == "mc2":
        return [case(batch, s, t, point=p)
                for p,t in (("main",0),("main",1),("main",2),("low",1),("mid",1))
                for s in range(20)]
    if batch == "mc3":
        return [case(batch, s, strategy=m) for m in ("fixed","simultaneous_power_monitor")
                for s in range(20)]
    if batch == "mc4":
        return [case(batch, s, factor="zpd", zpd=z) for z in (.5,2.,5.,10.,30.) for s in range(6)]
    if batch == "finite_audit":
        return [cases("mc1")[0], cases("mc2")[20], cases("mc3")[20], cases("mc4")[-1]]
    if batch == "smoke":
        return [case(batch,0,factor="E1"), case(batch,1),
                case(batch,2,strategy="simultaneous_power_monitor"),
                case(batch,3,factor="zpd",zpd=5.)]
    raise ValueError(batch)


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
        self.bundle = b = load_frozen_bundle()
        self.radiometry = compute_radiometric_arrays(b)
        config = json.loads(WORKPOINT.read_text(encoding="utf-8"))
        wp = config["recommended_stage2_baseline"]
        old = config["old_baseline_single_core_dc_uW"]
        self.throughput = {name: wp[key]/old for name,key in (
            ("main","upside_diel_single_core_power_uW"),
            ("low","conservative_bs_coating_single_port_uW"),
            ("mid","conservative_bs_coating_dual_port_uW"),
        )}
        if (wp["na_sample"], wp["scan_mode"], wp["dt_int_s"], wp["scan_wall_s"],
            wp["adc_bits"]) != (.0125,"continuous",.0001,20.,24):
            raise ValueError("Unexpected Optiland workpoint")
        self.dt = wp["dt_int_s"]
        self.bits = wp["adc_bits"]
        self.mask = b["mask"]
        self.wave = b["wave_valid"]
        self.freq = b["freq_valid"]
        self.opd = b["opd_m"][:-1]
        self.basis = build_orthonormal_poly_basis(self.opd, 4)
        self.response = scan_and_tia_response(b["freq_all"], self.dt)[0]
        self.model = PointModel(self.wave, b["geometry"])
        self.nominal = self.model.evaluate(b["theta_opt"])
        self.base_spec = np.stack([self.radiometry[k+"_spec_A"] for k in ("sample","ref")])
        self.base_dc = np.stack([self.radiometry[k+"_dc_A"] for k in ("sample","ref")])

    def spectra(self, time_signal):
        return rfft(time_signal - (time_signal @ self.basis) @ self.basis.T, axis=-1)[..., self.mask]

    @cached_property
    def clean_spectra(self):
        return self.spectra(self.base_dc + irfft(self.base_spec*self.response, n=N_FFT))

    def phase_slope_dz_m(self, cross):
        step_prod = cross[:, 1:] * cross[:, :-1].conj()
        # Ignore discontinuities in the frozen wavelength mask.
        spacing = self.bundle["freq_all"][1]
        adjacent = np.isclose(np.diff(self.freq), spacing)
        return -np.angle(step_prod[:, adjacent].sum(axis=1)) / (2 * np.pi * spacing)

    @cached_property
    def baseline_dz0_m(self):
        sample, ref = self.clean_spectra
        return self.phase_slope_dz_m(sample * ref.conj())

    def estimate(self, spectra, mode):
        sample, ref = spectra
        cross = sample * ref.conj()
        if mode == "mag_ratio":
            return np.abs(sample)/np.abs(ref)
        if mode == "phase_corr_cal":
            dz = self.phase_slope_dz_m(cross) - self.baseline_dz0_m
            cross *= np.exp(2j*np.pi*self.freq*dz[:,None])
        return cross.real/np.abs(ref)**2

    def static(self, spec, dc, values):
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
        sample, ref = spec[:, :, self.mask]
        sample += delta * ref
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
        sample *= gain*np.exp(1j*phase)
        u = (wave-400)/200
        loss = 1-v["E2"]*(.6*(1-u)+.4*u*u)
        ref *= loss
        dc[1] *= loss.mean()
        mix = np.eye(5)
        mix[0,1:] = mix[1:,0] = v["D2a"]
        mix /= mix.sum(axis=1,keepdims=True)
        spec[...,self.mask] = mix @ np.stack((sample,ref))
        dc[:] = mix @ dc

    def generate(self, spec, zero=False):
        factor = spec["factor"]
        selected = {"A1_unmon": {"A1"}, "C5_B1b_E2": {"C5","B1b","E2"}}.get(factor,{factor})
        streams = np.random.SeedSequence([SEED,spec["seed"]]).spawn(8)
        rng, jitter, lamp, fiber, *detectors = map(np.random.default_rng,streams)
        values = {}
        positive = {"A1","B5","C2a","C3","D2a","D2b","D3","E1","E2"}
        signed_parts = {"B1b": {0}, "B2a": {0}, "B2b": {0}, "C4c": {0}}
        for key, levels in LEVELS.items():
            value = np.asarray(levels[spec["tier"]],dtype=float)
            sign = rng.choice((-1.,1.),size=value.shape)
            if key in positive:
                sign = np.ones_like(value)
            elif key in signed_parts:
                sign[1:] = 1
            active = not zero and (factor == "all" or key in selected)
            values[key] = (value*sign*active).tolist()
        if factor == "all":
            # Between-scan drift after static mismatch cancels in S/R.
            values["C4a"] *= 0.01
            values["C4b"] *= 0.01
        if spec["zpd"] is not None and not zero:
            values["C5"] = spec["zpd"]
        spectra, dc = self.base_spec.copy(), self.base_dc.copy()
        self.static(spectra,dc,values)
        ac = irfft(spectra*self.response,n=N_FFT)
        if values["C2a"] or values["C2b"]:
            # Periodic cubic interpolation on the FFT acquisition grid.
            delta = jitter.normal(0,values["C2a"]*1e-9,N_FFT)
            delta += values["C2b"]*1e-9*np.sin(2*np.pi*self.opd/100e-6)
            x = self.bundle["opd_m"]
            ac[0] = CubicSpline(x,np.column_stack((ac[0],ac[0,:,0])),
                                axis=1,bc_type="periodic")(self.opd+delta)
        ac[0] += values["D3"]*1e-4*np.max(abs(ac[0]))*np.cos(2*np.pi*self.opd/610e-9)
        dc[0] *= 1+values["D3"]
        signal = ac+dc
        signal[0] *= 1+values["A3"]*np.linspace(-.5,.5,N_FFT)
        if values["A1"]:
            f = rfftfreq(N_FFT,self.dt)
            shape = np.sqrt(1.0 + 10.0 / np.maximum(f, 0.05))
            shape[f<.1] = 0
            fluct = irfft(rfft(lamp.standard_normal((2,N_FFT)))*shape)
            fluct *= values["A1"]/fluct.std(axis=-1,keepdims=True)
            signal *= 1+fluct[:,None,:]
        if values["D2b"]:
            f = rfftfreq(N_FFT,self.dt)
            drift = irfft(rfft(fiber.standard_normal((5,N_FFT)))/(1+(f/.5)**2))
            drift -= drift.mean(axis=-1,keepdims=True)
            signal[0] *= 1+values["D2b"]*drift/drift.std(axis=-1,keepdims=True)
        scale = self.throughput[spec["point"]]*self.dt/Q_E
        circuit = detector_circuit_params("continuous",self.dt,self.throughput[spec["point"]],
                                          self.bits,float(self.radiometry["peak_total_current_A"].max()))
        dark = 10e-12*self.dt/Q_E
        lsb = circuit["e_well"]/2**self.bits
        shot_mean = np.maximum(signal*scale,0)+dark
        noisy = not zero and (factor in ("all","zpd","E1"))
        saturation = 0
        if noisy:
            for arm, rnd in enumerate(detectors[:2]):
                analog = rnd.poisson(shot_mean[arm])+rnd.normal(
                    0,circuit["sigma_tia_e"],shot_mean[arm].shape)
                saturation += int(np.count_nonzero(analog >= circuit["e_well"]))
                signal[arm] = np.clip(np.rint(analog/lsb),0,2**self.bits-1)*lsb/scale
        if spec["strategy"] == "simultaneous_power_monitor" and values["A1"]:
            monitor = 1+.95*fluct
            signal = (signal-dark/scale)/monitor[:,None,:]+dark/scale
        observed = self.spectra(signal)
        if spec["strategy"] == "fixed":
            observed[1] = self.clean_spectra[1]
        variance = shot_mean[1].sum(axis=-1)/2 + N_FFT/2*(circuit["sigma_tia_e"]**2+lsb**2/12)
        snr = np.abs(observed[1])*scale/np.sqrt(variance[:,None])
        modes = ESTIMATORS if spec["zpd"] is not None else ESTIMATORS[:1]
        observations = []
        for mode in modes:
            ratio = self.nominal + (self.estimate(observed,mode)-self.estimate(self.clean_spectra,mode))
            observations.append((ratio,snr,self.mask,mode))
        return observations, {"perturbations": values, "saturation_count": saturation,
                              "throughput": self.throughput[spec["point"]]}

