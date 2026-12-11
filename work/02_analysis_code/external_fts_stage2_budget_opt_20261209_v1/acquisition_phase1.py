"""Registered S1-S3 acquisition, based on the frozen v2 generator.

The spatial, detector, and scan perturbation sequence follows the frozen model.
The copied generate method isolates the changed draw and monitor interfaces.
"""
import numpy as np
from scipy.fft import irfft, rfft, rfftfreq
from scipy.interpolate import CubicSpline

from gate import ObservingAcquisition
from stage2_noise_generator import (
    SEED, LEVELS, N_FFT, Q_E, detector_circuit_params, draw_perturbations,
    colored_lamp, c79_refractive_index,
)
from monitor_phase1 import corrected_m1, corrected_m2

def configured_values(spec, rng, configured):
    # The same underlying signs and independent streams are used for each paired
    # case. Use the full generator convention and bypass the old 1% proxy.
    stage2_spec = dict(spec, factor="all", c4="full_differential", zpd=None)
    draws = draw_perturbations(stage2_spec, rng, False)
    if configured is None:
        return draws
    levels = {key: LEVELS[key][spec["tier"]] for key in LEVELS}
    values = {}
    for key, value in configured.items():
        sign = np.sign(np.divide(draws[key], levels[key]))
        values[key] = (np.asarray(value) * sign).tolist()
    if spec["zpd"] is not None:
        values["C5"] = spec["zpd"]
    return values

def phase_audit(wave, freq, values):
    n = c79_refractive_index(wave)
    a0 = np.pi / 4.
    cosine = lambda angle: np.sqrt(1. - (np.sin(angle) / n)**2)
    opd = 2. * values["C4a"] * 1e-6 * (n / cosine(a0) - 1. / np.cos(a0))
    opd += .006 * n * (1. / cosine(a0 + np.deg2rad(values["C4b"])) - 1. / cosine(a0))
    q = 2. * np.pi * freq
    equivalent = float((q * opd) @ q / (q @ q))
    return dict(equivalent_opd_nm=equivalent * 1e9, maximum_abs_opd_nm=float(np.max(abs(opd)) * 1e9),
                residual_dispersion_phase_rms_rad=float(np.sqrt(np.mean((q * (opd - equivalent))**2))),
                equivalent_within_0p2_nm=abs(equivalent) * 1e9 <= .2)

class RegisteredAcquisition(ObservingAcquisition):
    def generate_registered(self, spec, configured):
        streams = np.random.SeedSequence([SEED, spec["seed"]]).spawn(7)
        rng, jitter, lamp, fiber, monitor_rng, sample_rng, ref_rng = map(np.random.default_rng, streams)
        values = configured_values(spec, rng, configured)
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
        noisy = True
        if noisy:
            for i, random in enumerate((sample_rng, ref_rng)):
                analog = random.poisson(shot_mean[i]) + random.normal(0, circuit["sigma_tia_e"], shot_mean[i].shape)
                saturation += int(np.count_nonzero(analog >= circuit["e_well"]))
                signal[i] = np.clip(np.rint(analog / lsb), 0, 2**self.bits - 1) * lsb / scale - dark / scale
        strategy = spec["strategy"]
        if strategy in ("M1", "M2"):
            correction = corrected_m1 if strategy == "M1" else corrected_m2
            signal, monitor_audit = correction(signal, gray, color, self.acq, self.dt, monitor_rng)
        observed = self.spectra(signal)
        c4 = phase_audit(self.wave, self.freq, values)
        pol, ghost = values["C4c"]
        # Resolve the known injected phase into the linear displacement plus
        # the dispersive terms; only the aggregate linear term is identifiable
        # from the observed sample/reference ratio.
        linear_net_nm = values["C5"] - c4["equivalent_opd_nm"] - pol * 400. / (2. * np.pi)
        q = 2. * np.pi * self.freq
        ghost_phase = np.sqrt(ghost) * np.sin(4. * np.pi * c79_refractive_index(self.wave) * 3e6 / self.wave)
        ghost_equivalent_nm = float((q @ ghost_phase) / (q @ q) * 1e9)
        return observed, {"monitor": monitor_audit, "main_detector_saturation_count": saturation,
                          "C4ab": c4, "linear_net_nm": linear_net_nm,
                          "net_with_ghost_projection_nm": linear_net_nm - ghost_equivalent_nm}
