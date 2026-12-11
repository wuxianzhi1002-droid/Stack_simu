"""Independent dual-band source monitor, electronic equalization and audit."""
import numpy as np
from scipy.fft import irfft, rfft, rfftfreq

from monitor import tap_fraction, acquire_monitor
from physics_chain import Q_E, detector_circuit_params

BANDS_HZ = ((0., 10.), (10., 350.), (350., 5000.))
CUTOFF_HZ = 10000.
DELAY_S = 20e-6
RIDGE = .01

def hertz_rms(signal, dt):
    n = signal.shape[-1]
    f = rfftfreq(n, dt)
    fft = rfft(signal, axis=-1)
    power = 2. * abs(fft / n)**2
    power[..., 0] *= .5
    if n % 2 == 0:
        power[..., -1] *= .5
    return [np.sqrt(power[..., (f >= lo) & ((f < hi) if hi < 5000. else (f <= hi))].sum(axis=-1)).tolist()
            for lo, hi in BANDS_HZ]

def corrected_m1(signal, gray, color, optical, dt, rng):
    measured, audit = acquire_monitor(gray, color, optical, dt, rng)
    audit.update(bands_Hz=BANDS_HZ, gray_residual_rms=hertz_rms(gray - (measured - 1), dt),
                 color_residual_rms=hertz_rms(color, dt))
    return signal / measured[:, None], audit

def corrected_m2(signal, gray, color, optical, dt, rng):
    wave = optical.wave
    incident = optical.incident[:, optical.valid_index].sum(axis=0)
    current = incident * tap_fraction(wave) * optical.responsivity * optical.bin_nm
    arm = (wave < 400., wave >= 400.)
    currents = np.array([current[mask].sum() for mask in arm])
    colors = (wave - 400.) / 200.
    moments = np.array([current[mask] @ colors[mask] / current[mask].sum() for mask in arm])
    n = signal.shape[-1]
    f = rfftfreq(n, dt)
    h = np.sinc(f * dt) * np.exp(-2j * np.pi * f * DELAY_S) / (1. + 1j * f / CUTOFF_HZ)
    h_inverse = np.conj(h) / (abs(h)**2 + RIDGE)
    measured = []
    saturations = []
    for current_A, moment in zip(currents, moments, strict=True):
        # True gray/color enter only the photodetector forward simulation.
        monitor_input = gray + moment * color
        filtered = irfft(rfft(monitor_input, axis=-1) * h, n=n, axis=-1)
        scale = dt / Q_E
        electronics = detector_circuit_params(
            mode="continuous", dt_int_s=dt, t_throughput=1., adc_bits=16,
            i_peak_at_t1_A=current_A * 1.2, i_dark_A=10e-12)
        well_e = electronics["e_well"]
        lsb = well_e / 2**16
        mean_e = np.maximum(current_A * scale * (1 + filtered), 0.) + 10e-12 * scale
        analog = rng.poisson(mean_e) + rng.normal(0., electronics["sigma_tia_e"], mean_e.shape)
        codes = np.clip(np.rint(analog / lsb), 0., 2**16 - 1)
        normalized = (codes * lsb - 10e-12 * scale) / (current_A * scale) - 1.
        measured.append(irfft(rfft(normalized, axis=-1) * h_inverse, n=n, axis=-1))
        saturations.append(int(np.count_nonzero(analog >= well_e)))
    color_estimate = (measured[1] - measured[0]) / (moments[1] - moments[0])
    gray_estimate = measured[0] - moments[0] * color_estimate
    # The wavelength-linear modulation operator acts on the measured
    # interferogram. A calibrated source moment handles the DC term.
    f_opt = rfftfreq(n, 80e-9)
    chromatic_filter = np.zeros_like(f_opt)
    valid = (f_opt >= 1e9 / 600.) & (f_opt <= 1e9 / 200.)
    chromatic_filter[valid] = (1e9 / f_opt[valid] - 400.) / 200.
    chromatic_filter[0] = current @ colors / current.sum()
    gray_corrected = signal / (1. + gray_estimate[:, None])
    color_template = irfft(rfft(gray_corrected, axis=-1) * chromatic_filter, n=n, axis=-1)
    corrected = gray_corrected - color_estimate[:, None] * color_template
    audit = dict(bands_Hz=BANDS_HZ, gray_residual_rms=hertz_rms(gray - gray_estimate, dt),
                 color_residual_rms=hertz_rms(color - color_estimate, dt),
                 monitor_currents_A=currents.tolist(), color_moments=moments.tolist(),
                 saturation_count=saturations, f_3db_Hz=CUTOFF_HZ, delay_s=DELAY_S,
                 regularization=RIDGE, integration_s=dt)
    return corrected, audit

