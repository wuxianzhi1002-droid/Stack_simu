"""Independent source pick-off detector and assay of monitor correction."""
import numpy as np
from scipy.fft import irfft, rfft, rfftfreq

from physics_chain import Q_E, detector_circuit_params

MONITOR = {
    "tap_fraction_400nm": 0.0025,
    "tap_spectral_tilt": 0.12,
    "f_3db_Hz": 350.0,
    "delay_s": 150e-6,
    "adc_bits": 16,
    "dark_current_A": 10e-12,
    "color_rms_to_gray_rms": 0.25,
    "relative_calibration_gain_error": .002,
}


def tap_fraction(wave):
    return MONITOR["tap_fraction_400nm"] * (1 + MONITOR["tap_spectral_tilt"] * (wave - 400) / 200)


def colored_lamp(lamp, n, dt, gray_rms):
    f = rfftfreq(n, dt)
    shape = np.sqrt(1.0 + 10.0 / np.maximum(f, 0.05))
    shape[f < .1] = 0
    base = irfft(rfft(lamp.standard_normal((2, 2, n)), axis=-1) * shape, n=n, axis=-1)
    base *= gray_rms / base.std(axis=-1, keepdims=True)
    return base[0], MONITOR["color_rms_to_gray_rms"] * base[1]


def acquire_monitor(gray, color, optical, dt, rng):
    wave = optical.wave
    incident = optical.incident[:, optical.valid_index].sum(axis=0)
    current_density = incident * tap_fraction(wave) * optical.responsivity * optical.bin_nm
    current_A = float(current_density.sum())
    mean_color = float(current_density @ ((wave - 400) / 200) / current_A)
    signal = gray + color * mean_color
    f = rfftfreq(signal.shape[-1], dt)
    h = np.sinc(f * dt) * np.exp(-2j * np.pi * f * MONITOR["delay_s"]) / (1 + 1j * f / MONITOR["f_3db_Hz"])
    filtered = irfft(rfft(signal, axis=-1) * h, n=signal.shape[-1], axis=-1)
    # Match the analog filter bandwidth used for signal and Johnson/TIA noise.
    # The frozen helper is parameterized by a detector integration time and
    # 2.5 * f200. Use its equivalent dt only to obtain the 350 Hz circuit.
    equivalent_dt = .0001 * 10000.0 / MONITOR["f_3db_Hz"]
    electronics = detector_circuit_params(
        mode="continuous", dt_int_s=equivalent_dt, t_throughput=1.,
        adc_bits=MONITOR["adc_bits"], i_peak_at_t1_A=current_A * 1.2,
        i_dark_A=MONITOR["dark_current_A"],
    )
    scale = dt / Q_E
    well_e = electronics["e_well"] * (dt / equivalent_dt)
    tia_e = electronics["sigma_tia_e"] * (dt / equivalent_dt)
    dark_e = MONITOR["dark_current_A"] * scale
    lsb = well_e / 2**MONITOR["adc_bits"]
    electron_mean = np.maximum(current_A * scale * (1 + filtered), 0) + dark_e
    analog = rng.poisson(electron_mean) + rng.normal(0, tia_e, electron_mean.shape)
    codes = np.clip(np.rint(analog / lsb), 0, 2**MONITOR["adc_bits"] - 1)
    measured = (codes * lsb - dark_e) / (current_A * scale)
    estimate = 1 + (measured - 1) * (1 + MONITOR["relative_calibration_gain_error"])
    if np.any(estimate <= 0.5):
        raise ValueError("Monitor acquisition lost signal")
    audit = {
        "power_pickoff_A": current_A, "spectral_color_moment": mean_color,
        "saturation_count": int(np.count_nonzero(analog >= well_e)),
        "rms_monitor_minus_gray": float(np.sqrt(np.mean((estimate - 1 - gray)**2))),
        "tia_sigma_e": float(tia_e), "adc_lsb_e": float(lsb), "shot_mean_e": float(electron_mean.mean()),
        "f_3db_Hz": MONITOR["f_3db_Hz"], "delay_s": MONITOR["delay_s"],
    }
    return estimate, audit
