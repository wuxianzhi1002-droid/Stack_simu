"""V3 interferometer power and phase on the exact frozen Stage 1 FFT grid."""
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy.fft import irfft
from scipy.interpolate import interp1d

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
V3 = OUT.with_name("external_fts_high_throughput_optiland_20261208_v3")
WORKPOINT = V3 / "radiometric_stage2_workpoint_v3.json"
SPECTRAL = V3 / "spectral_transfer_v3.npz"
SHA256 = "6c45b86e4904c374c9b25f76c91e6346bb2e3a0f4d62c9c9b47f206200f41e8e"
POINTS = {"main": "Diel_5050", "low": "Metal_5050"}
PORT = "Port_1"
NA = 0.0125
GEOMETRY_ARRAYS = (
    "port1_core_capture", "arm_opd_residual_nm", "geometry_centered_coherence",
)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def validate_contract():
    manifest = json.loads((V3 / "v3_verification_manifest.json").read_text(encoding="utf-8"))
    config = json.loads(WORKPOINT.read_text(encoding="utf-8"))
    transfer = config["spectral_transfer"]
    hashes = manifest["v3_files"]
    if (config["schema_version"] != 3 or transfer["filename"] != SPECTRAL.name
        or transfer["sha256"] != SHA256 or digest(SPECTRAL) != SHA256
        or digest(WORKPOINT) != hashes[WORKPOINT.relative_to(ROOT).as_posix()]):
        raise ValueError("Invalid v3 contract or SHA-256")
    acq = config["stage2_acquisition"]
    selected = tuple(acq[k] for k in ("na_sample", "scan_mode", "dt_int_s", "scan_wall_s", "adc_bits", "detector_port"))
    if selected != (NA, "continuous", .0001, 20., 24, PORT):
        raise ValueError(f"Unexpected v3 acquisition: {selected}")
    return config


def lagrange_weights(x, nodes):
    return np.stack([np.prod([(x - other) / (anchor - other)
                              for j, other in enumerate(nodes) if j != i], axis=0)
                     for i, anchor in enumerate(nodes)])


class SpectralAcquisition:
    def __init__(self, bundle, config, responsivity, electrical_response):
        contract = config["spectral_transfer"]
        self.opd = bundle["opd_m"][:-1]
        self.wave = bundle["wave_valid"]
        self.freq = bundle["freq_valid"]
        self.mask = bundle["mask"]
        self.n = self.opd.size
        self.df = bundle["freq_all"][1]
        self.response = electrical_response[self.mask]
        self.bin_nm = self.df * 1e9 / self.freq**2
        self.responsivity = responsivity
        self.phase0 = np.exp(2j * np.pi * self.freq * self.opd[0])
        axes = contract["axes"]
        for label, expected in (
            ("arm", ["A_fixed", "B_scan"]), ("pol", ["s", "p"]),
            ("capture", ["A_fixed", "B_scan", "joint", "midpoint"]),
            ("roi", list(range(5))),
        ):
            if axes[label] != expected:
                raise ValueError(f"Unexpected {label} axis order")
        with np.load(SPECTRAL, allow_pickle=False) as data:
            na = np.flatnonzero(data["na_sample"] == NA).item()
            port = axes["port"].index(PORT)
            chosen = [axes["scenario"].index(point) for point in POINTS.values()]
            self.optical_wave = data["wavelength_nm"]
            self.valid_index = data["stage1_valid_wavelength_index"]
            np.testing.assert_array_equal(data["stage1_valid_wavenumber_m_inv"], self.freq)
            np.testing.assert_array_equal(self.optical_wave[self.valid_index], self.wave)
            assert self.freq.size == 53334
            self.h = dict(zip(POINTS, data["system_arm_field"][chosen, port], strict=True))
            self.incident = data["kohler_lossless_uW_per_nm"][na] * 1e-6
            anchor = data["geometry_wavelength_nm"]
            self.scan_m = data["opd_nominal_mm"] * 1e-3
            g_capture, g_opd, g_center = (data[key][na] for key in GEOMETRY_ARRAYS)
            self.capture = interp1d(anchor, g_capture[..., :3], axis=1, bounds_error=True)
            arm_opd = g_opd[..., port, :]
            self.mean_delta = interp1d(anchor, (arm_opd[..., 1] - arm_opd[..., 0]) * 1e-9,
                                       axis=1, bounds_error=True)
            self.centered = interp1d(anchor, g_center[..., port], axis=1, bounds_error=True)
            np.testing.assert_array_equal(self.scan_m, [-.008, 0, .008])
            if not np.allclose([self.opd[0], bundle["opd_m"][-1]], self.scan_m[[0, 2]], atol=1e-15):
                raise ValueError("Unexpected scan grid")
            assert np.all(np.diff(self.opd) > 0)
            assert np.all(g_capture[..., 2] <= np.min(g_capture[..., :2], axis=-1))

        # Five Chebyshev-Lobatto samples per half scan. Each sample produces one
        # FFT across optical frequency. Interpolate the slow envelope, not the fringes.
        fractions = (1 - np.cos(np.linspace(0, np.pi, 5))) * 0.5
        self.nodes = np.concatenate((-.008 + .008 * fractions, .008 * fractions[1:]))
        self.basis = self.scan_basis(self.opd)
        self.kernels = {
            point: self.optical_at(point, self.wave, self.nodes, self.valid_index)
            for point in POINTS
        }

    def scan_basis(self, opd):
        result = np.zeros((self.nodes.size, len(opd)))
        left = opd < 0.
        result[:5, left] = lagrange_weights(opd[left], self.nodes[:5])
        result[4:, ~left] = lagrange_weights(opd[~left], self.nodes[4:])
        return result

    def optical_at(self, point, wave, opd, index=None):
        interp_scan = lambda value: interp1d(self.scan_m, value, axis=0, bounds_error=True)(opd)
        capture = interp_scan(self.capture(wave)).transpose(0, 2, 3, 1)
        delta = interp_scan(self.mean_delta(wave)).transpose(0, 2, 1)
        centered = interp_scan(self.centered(wave)).transpose(0, 2, 1)
        if index is None:
            h = interp1d(self.optical_wave, self.h[point], axis=-1, bounds_error=True)(wave)
            incident = interp1d(self.optical_wave, self.incident, axis=-1, bounds_error=True)(wave)
        else:
            h = self.h[point][..., index]
            incident = self.incident[..., index]
        arm_dc = 0.5 * incident[None, :, None, :] * capture[:, :, :2] * np.sum(abs(h)**2, axis=1)
        cross = (incident * capture[:, :, 2] * centered
                 * np.exp(2j * np.pi * delta / (wave * 1e-9)) * np.sum(h[1] * h[0].conj(), axis=0))
        if not np.all(abs(cross) <= 2 * np.sqrt(arm_dc[:, :, 0] * arm_dc[:, :, 1]) + 1e-18):
            raise ValueError("Nonphysical interpolated modulation")
        return arm_dc, cross

    def photoac(self, cross, response):
        spectra = np.zeros((5, self.n // 2 + 1), dtype=np.complex128)
        coefficient = self.n / 2 * self.bin_nm * self.responsivity * self.phase0 * self.response
        photoac = np.zeros((5, self.n))
        for c, basis in zip(cross, self.basis, strict=True):
            spectra[:, self.mask] = coefficient * c * response
            photoac += irfft(spectra, n=self.n, axis=-1) * basis
        return photoac

    def photodc(self, arms, response):
        # The contract interpolates arm capture linearly on each half scan.
        anchor = np.sum(arms[[0, 4, 8]] * (response * self.responsivity * self.bin_nm)[:, None, :], axis=(2, 3))
        return np.stack([np.interp(self.opd, self.scan_m, a) for a in anchor.T])

    def audit(self):
        indices = [10237, 42739, 78127, 99997, 100003, 133371, 171615, 193117]
        opd = self.opd[indices]
        basis = self.scan_basis(opd)
        phase = np.exp(2j * np.pi * opd[:, None] * self.freq)
        details = {}
        for point, (dc, cross) in self.kernels.items():
            exact_dc, exact_cross = self.optical_at(point, self.wave, opd, self.valid_index)
            approx = np.einsum("kt,krw->trw", basis, cross, optimize=True)
            relative_error = np.max(abs(approx - exact_cross)) / np.max(abs(exact_cross))
            direct = np.einsum("trw,tw,w->rt", exact_cross, phase,
                               self.response * self.responsivity * self.bin_nm, optimize=True).real
            fft = self.photoac(cross, 1.)[:, indices]
            # The direct sum can have near-zero fringes, so use the zero-lag
            # envelope as a meaningful normalization.
            scale = np.max(np.sum(abs(exact_cross) * self.responsivity * self.bin_nm, axis=-1))
            np.testing.assert_allclose(fft, direct, rtol=0, atol=2e-6 * scale)
            predicted_dc = self.photodc(dc, np.ones((5, self.freq.size)))[:, indices]
            np.testing.assert_allclose(predicted_dc, np.einsum("traw,w->rt", exact_dc,
                                                              self.responsivity * self.bin_nm),
                                       rtol=1e-10, atol=0)
            if relative_error > 2e-6:
                raise ValueError("Slow scan envelope interpolation failed")
            details[point] = {"relative_max_complex_envelope_error": float(relative_error),
                              "relative_max_interferogram_error": float(np.max(abs(fft-direct)) / scale)}
        return details
