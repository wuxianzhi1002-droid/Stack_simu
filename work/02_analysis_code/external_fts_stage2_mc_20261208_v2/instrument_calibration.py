"""Derive a per-ROI optical frequency axis from the independent v3 unit reference."""
import argparse
import io
from pathlib import Path

import numpy as np
from scipy.fft import rfftfreq
from scipy.interpolate import CubicSpline

from spectral_acquisition import (
    OUT, POINTS, PORT, SHA256, SPECTRAL, SpectralAcquisition, validate_contract,
)

CALIBRATION = OUT / "instrument_frequency_calibration.npz"
SAMPLE_COUNT = 200000
OPD_STEP_M = 80e-9


def unit_reference_frequency(optical):
    """Map true optical wavenumber to measured frequency by PEC phase slope."""
    frequencies = []
    shifts = []
    for point in POINTS:
        # No sample response, generated parameters, detector noise or test data
        # is applied to these unit-reference cross coefficients.
        _, cross = optical.kernels[point]
        phase = np.unwrap(np.angle(cross * cross[4].conj()), axis=0)
        # The nine OPD knots resolve phase without ambiguity. Fit the slope at
        # all knots and check it against the independent endpoint estimate.
        opd = optical.nodes
        centered = opd - opd.mean()
        phase_slope = np.einsum("t,trf->rf", centered, phase) / (centered @ centered)
        endpoint_slope = (phase[-1] - phase[0]) / (opd[-1] - opd[0])
        np.testing.assert_allclose(phase_slope, endpoint_slope, atol=1e-3, rtol=3e-4)
        mapped = optical.freq + phase_slope / (2 * np.pi)
        if not np.all(np.diff(mapped, axis=-1) > 0):
            raise ValueError("Non-monotonic unit-reference frequency mapping")
        # Invert the calibration, not the data. Extrapolation at the two grid
        # ends is limited to less than half a bin; the observations stay intact.
        edge_offset = np.maximum(mapped[:, 0] - optical.freq[0], optical.freq[-1] - mapped[:, -1])
        if edge_offset.max() >= .5 * optical.df:
            raise ValueError("Unit-reference requires excessive extrapolation")
        effective = np.stack([CubicSpline(row, optical.freq)(optical.freq) for row in mapped])
        frequencies.append(effective)
        shifts.append(phase_slope / (2 * np.pi))
    return np.stack(frequencies), np.stack(shifts)


def generate_calibration():
    config = validate_contract()
    # Build the grid from instrument schedule and v3 valid bins only. No frozen
    # sample archive or truth file is opened by the calibration process.
    full = rfftfreq(SAMPLE_COUNT, OPD_STEP_M)
    with np.load(SPECTRAL, allow_pickle=False) as archive:
        valid = archive["stage1_valid_wavenumber_m_inv"]
    index = np.searchsorted(full, valid)
    np.testing.assert_array_equal(full[index], valid)
    mask = np.zeros(full.size, dtype=bool)
    mask[index] = True
    opd = OPD_STEP_M * np.arange(-SAMPLE_COUNT // 2, SAMPLE_COUNT // 2 + 1)
    optical = SpectralAcquisition(
        {"opd_m": opd, "wave_valid": 1e9 / valid, "freq_valid": valid, "freq_all": full, "mask": mask},
        config, np.ones(valid.size), np.ones(full.size),
    )
    effective, shift = unit_reference_frequency(optical)
    return {
        "v3_sha256": np.array(SHA256), "port": np.array(PORT), "scenario": np.array(tuple(POINTS)),
        "roi": np.arange(5), "nominal_wavenumber_m_inv": valid,
        "effective_wavenumber_m_inv": effective, "forward_shift_m_inv": shift,
    }


def load_calibration(nominal, path=CALIBRATION):
    with np.load(path, allow_pickle=False) as data:
        if (data["v3_sha256"].item() != SHA256 or data["port"].item() != PORT
            or tuple(data["scenario"]) != tuple(POINTS)):
            raise ValueError("Unexpected calibration source or axes")
        np.testing.assert_array_equal(data["roi"], np.arange(5))
        np.testing.assert_array_equal(data["nominal_wavenumber_m_inv"], nominal)
        effective = data["effective_wavenumber_m_inv"]
    if (effective.shape != (len(POINTS), 5, len(nominal))
        or not np.all(np.isfinite(effective)) or not np.all(np.diff(effective, axis=-1) > 0)):
        raise ValueError("Invalid calibrated frequencies")
    if np.max(abs(effective - nominal)) >= .5 * np.min(np.diff(nominal)):
        raise ValueError("Calibration correction exceeds half a bin")
    return dict(zip(POINTS, effective, strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=CALIBRATION, type=Path)
    args = parser.parse_args()
    from stage2_runner import atomic_bytes

    grid = generate_calibration()
    content = io.BytesIO()
    np.savez_compressed(content, **grid)
    atomic_bytes(args.output, content.getvalue())
    load_calibration(grid["nominal_wavenumber_m_inv"], args.output)
    fractional_ppm = 1e6 * (grid["effective_wavenumber_m_inv"] / grid["nominal_wavenumber_m_inv"] - 1)
    print("Per-ROI median relative corrections, ppm:", np.median(fractional_ppm, axis=-1).tolist())
    print(args.output)


if __name__ == "__main__":
    main()
