"""Assemble the exact Stage 1 wavelength grid and document v3 NPZ axes."""
import numpy as np

from polarized_paths import ARMS, INTERFACES, PATHS, POLS, PORTS, SCENARIOS, historical_uncoated
from relay_transfer import NA, OPD, PORT2_PLANE_DISTANCE_MM, N_RAYS, SEED, wavelength_interp

FIELDS = {
    "wavelength_nm": ("wavelength", "nm", "Strictly ascending union of full 200–600 nm rFFT band, source and geometry knots."),
    "stage1_valid_wavelength_index": ("stage1_bin", "index", "Index into wavelength_nm in frozen Stage 1 order (53,334 ascending wavenumbers)."),
    "stage1_valid_wavenumber_m_inv": ("stage1_bin", "m^-1", "Frozen ascending wavenumbers."),
    "na_sample": ("na", "1", "Sample numerical aperture."),
    "opd_nominal_mm": ("scan", "mm", "Nominal B minus A scan OPD, equal to twice mirror displacement."),
    "geometry_wavelength_nm": ("geom_wave", "nm", "V2 sampling wavelengths for Kohler and relay."),
    "roi_centers_mm": ("roi,xy", "mm", "Sample ROI centers in v2 order."),
    "port1_detector_centers_mm": ("roi,xy", "mm", "Calibrated detector ROI centers in local axes."),
    "kohler_lossless_anchor_uW": ("na,geom_wave,roi", "uW", "V2 total source-band power if the anchor geometry applied at all wavelengths."),
    "kohler_lossless_uW_per_nm": ("na,roi,wavelength", "uW/nm", "Lossless geometry interpolated in wavelength times normalized EQ-99X source spectrum. Unpolarized total."),
    "port1_core_count_matrix": ("na,scan,geom_wave,roi,capture,detector_roi", "rays", "Paired v2 counts. The detector axis includes all five fiber cores."),
    "port1_core_capture": ("na,scan,geom_wave,roi,capture", "1", "Same-ROI diagonal fraction of port1_core_count_matrix."),
    "port1_midpoint_fringe_visibility": ("na,scan,geom_wave,roi", "1", "Magnitude of the mean phasor conditioned on midpoint capture; legacy geometric metric."),
    "port2_plane_survival_count": ("na,scan,geom_wave,roi,survival", "rays", "Rays reaching the complementary free-beam plane after existing apertures."),
    "port2_plane_survival": ("na,scan,geom_wave,roi,survival", "1", "Port 2 plane survival fraction. No Port 2 fiber receiver is specified."),
    "arm_opd_residual_nm": ("na,scan,geom_wave,roi,port,arm", "nm", "Arm means on paired survivors (Port 1 joint-core, Port 2 joint-plane). Subtract common A-arm mean piston and B nominal scan."),
    "arm_phase_residual_rad": ("na,scan,geom_wave,roi,port,arm", "rad", "2*pi*arm_opd_residual_nm/geometry_wavelength_nm."),
    "differential_opd_std_nm": ("na,scan,geom_wave,roi,port", "nm", "Population standard deviation of paired B minus A OPD residual."),
    "geometry_centered_coherence": ("na,scan,geom_wave,roi,port", "1", "Mean exp(+2*pi*j*(B-A residual minus mean)/lambda), conditional on joint survival."),
    "geometry_fringe_visibility": ("na,scan,geom_wave,roi,port", "1", "Magnitude of geometry_centered_coherence on the joint population."),
    "interface_field": ("scenario,interface,pol,wavelength", "1", "Complex flux-normalized interface coefficients, local s/p. No bulk phase."),
    "interface_power": ("scenario,interface,pol,wavelength", "1", "abs(interface_field)^2."),
    "bs2_launch_field": ("scenario,pol,wavelength", "1", "Field from the lossless Kohler reference to BS2 incident, in corresponding BS2 polarization order."),
    "system_arm_field": ("scenario,port,arm,pol,wavelength", "1", "Product of bs2_launch_field and listed port-arm path, excluding geometry and sample/reference response."),
    "system_arm_power": ("scenario,port,arm,pol,wavelength", "1", "abs(system_arm_field)^2. Apply unpolarized input factor 0.5 per polarization."),
    "port_arm_dc_uW_per_nm": ("na,roi,scenario,port,arm,wavelength", "uW/nm", "ZPD snapshot. Sum over incident s/p; Port 1 includes fiber capture, Port 2 includes plane survival."),
    "port_dc_uW_per_nm": ("na,roi,scenario,port,wavelength", "uW/nm", "Sum of both arm DC spectra at ZPD."),
    "port_modulation_2sqrt_uW_per_nm": ("na,roi,scenario,port,wavelength", "uW/nm", "2*sqrt(P_A*P_B) envelope at ZPD, computed after summing s/p."),
    "port_interference_cross_uW_per_nm": ("na,roi,scenario,port,wavelength", "uW/nm", "Signed complex cross coefficient at ZPD. Modulus includes polarization, joint capture and geometry. At any other scan, recompute from the corresponding geometry."),
}


def spectrum_grid(bundle):
    eq = bundle["eq_df"]
    wavelength = eq["wavelength_nm"].to_numpy(float)
    mask = (wavelength >= 200.0) & (wavelength <= 600.0)
    legacy_wave = wavelength[mask]
    legacy_radiance = eq["approx_spectral_radiance_mW_mm2_sr_nm"].to_numpy(float)[mask] * 1e-3
    band = bundle["freq_all"]
    band = band[(band >= 1e9 / 600.0) & (band <= 1e9 / 200.0)]
    valid_wave = bundle["wave_valid"]
    wave = np.unique(np.concatenate([legacy_wave, 1e9 / band, valid_wave]))
    valid_index = np.searchsorted(wave, valid_wave)
    np.testing.assert_array_equal(wave[valid_index], valid_wave)
    assert len(valid_index) == 53334 and wave[0] == 200 and wave[-1] == 600
    return wave, valid_index, legacy_wave, legacy_radiance


def port_geometry(geometry, wave_nm, scan):
    p1 = wavelength_interp(geometry["port1_core_capture"][:, scan, :, :, :3], wave_nm, axis=1)
    p2 = wavelength_interp(geometry["port2_plane_survival"][:, scan], wave_nm, axis=1)
    # Return [na, roi, port, A/B/joint, wavelength].
    capture = np.stack((p1, p2), axis=-2).transpose(0, 2, 3, 4, 1)
    mean = wavelength_interp(geometry["arm_opd_residual_nm"][:, scan], wave_nm, axis=1)
    delta_nm = (mean[..., 1] - mean[..., 0]).transpose(0, 2, 3, 1)
    centered = wavelength_interp(geometry["geometry_centered_coherence"][:, scan], wave_nm, axis=1)
    phasor = centered.transpose(0, 2, 3, 1) * np.exp(2j * np.pi * delta_nm / wave_nm)
    return capture, phasor


def spectral_powers(geometry, optical, wave, lossless):
    zero = np.flatnonzero(OPD == 0).item()
    captures, coherence = port_geometry(geometry, wave, zero)
    field = optical["system_arm_field"]
    arm_spectra = (0.5 * lossless[:, :, None, None, None, :]
                   * captures[:, :, None, :, :2] * np.sum(np.abs(field)**2, axis=-2))
    dc = np.sum(arm_spectra, axis=-2)
    envelope = 2 * np.sqrt(arm_spectra[..., 0, :] * arm_spectra[..., 1, :])
    cross = (lossless[:, :, None, None, :] * captures[:, :, None, :, 2]
             * coherence[:, :, None, :, :] * np.sum(field[:, :, 1] * field[:, :, 0].conj(), axis=-2))
    assert np.all(arm_spectra >= 0.0)
    assert np.all(np.abs(cross) <= envelope + 1e-14)
    assert np.all(envelope <= dc + 1e-14)
    return {
        "port_arm_dc_uW_per_nm": arm_spectra,
        "port_dc_uW_per_nm": dc,
        "port_modulation_2sqrt_uW_per_nm": envelope,
        "port_interference_cross_uW_per_nm": cross,
    }


def assemble(bundle, geometry, solve_optical, index, polarization):
    wave, valid_index, legacy_wave, legacy_radiance = spectrum_grid(bundle)
    legacy_index = np.interp(legacy_wave, geometry["geometry_wavelength_nm"], index)
    dense_index = np.interp(wave, geometry["geometry_wavelength_nm"], index)
    norm = np.trapz(legacy_radiance, legacy_wave)
    legacy_shape = legacy_radiance / norm
    source = np.interp(wave, legacy_wave, legacy_shape)
    assert abs(np.trapz(source, wave) - 1) < 1e-12
    incident = geometry["kohler_lossless_anchor_uW"]
    lossless = wavelength_interp(incident, wave, axis=1).transpose(0, 2, 1) * source
    nominal = np.flatnonzero(NA == 0.0125).item()
    last_scan = np.flatnonzero(OPD == 8).item()
    legacy_collection = geometry["port1_core_capture"][nominal, last_scan, :, :, 3].mean(axis=-1)
    legacy_incident_w = np.interp(legacy_wave, geometry["geometry_wavelength_nm"], incident[nominal].mean(axis=-1))
    legacy_capture_w = np.interp(legacy_wave, geometry["geometry_wavelength_nm"], legacy_collection)
    legacy = historical_uncoated(legacy_wave, legacy_index, polarization,
                                legacy_shape * legacy_incident_w * legacy_capture_w)
    optical = solve_optical(wave, dense_index, polarization)
    data = {
        "wavelength_nm": wave,
        "stage1_valid_wavelength_index": valid_index,
        "stage1_valid_wavenumber_m_inv": bundle["freq_valid"],
        **geometry,
        "kohler_lossless_uW_per_nm": lossless,
        **optical,
        "interface_power": np.abs(optical["interface_field"])**2,
        "system_arm_power": np.abs(optical["system_arm_field"])**2,
        **spectral_powers(geometry, optical, wave, lossless),
    }
    assert set(data) == set(FIELDS)
    assert all(np.isfinite(arr).all() for arr in data.values())
    return data, legacy


def field_contract(data):
    axes = {
        "scenario": SCENARIOS, "port": PORTS, "arm": ARMS, "pol": POLS,
        "interface": INTERFACES, "na": "na_sample", "scan": "opd_nominal_mm",
        "geom_wave": "geometry_wavelength_nm", "wavelength": "wavelength_nm",
        "stage1_bin": "stage1_valid_wavenumber_m_inv", "roi": list(range(5)),
        "detector_roi": list(range(5)), "xy": ["x", "y"],
        "capture": ["A_fixed", "B_scan", "joint", "midpoint"],
        "survival": ["A_fixed", "B_scan", "joint"],
    }
    fields = {
        key: {"axes": dims.split(","), "shape": data[key].shape, "dtype": str(data[key].dtype),
              "unit": unit, "description": description}
        for key, (dims, unit, description) in FIELDS.items()
    }
    return {
        "axes": axes,
        "fields": fields,
        "port_arm_interface_sequences": {
            port: dict(zip(ARMS, paths, strict=True)) for port, paths in zip(PORTS, PATHS, strict=True)
        },
        "port_reference_planes": {
            "Port_1": "Calibrated five-core detector plane after OAP5",
            "Port_2": f"Virtual plane {PORT2_PLANE_DISTANCE_MM:g} mm from BS2 along reverse OAP4-to-BS2 chief ray",
        },
        "illumination": {
            "common_oap_or_mirror_bounces": 5,
            "RF_transmitting_interfaces": 4,
            "source_modes": "Incoherent, unpolarized. Half the incident density per source polarization.",
        },
        "ray_sampling": {"per_roi_per_case": N_RAYS, "seed_rule": f"{SEED} + roi"},
        "interpolation": {
            "wavelength": "Linear interpolation of each geometric quantity on geometry_wavelength_nm. Interpolate centered coherence real/imaginary parts and OPD residual separately.",
            "angles": "Fresnel uses the verified 3D chief-ray incidence and signed BS1–BS2 polarization map. Pupil variation in Fresnel coefficients is unmodeled.",
            "scan": "Three trace samples at -8/0/+8 mm. Arbitrary intermediate scan reconstruction requires an explicit interpolation model and validation.",
        },
        "power_and_phase": {
            "DC": "P_arm = incident * capture_arm * sum(abs(system_arm_field)^2 over pol)/2.",
            "cross": "C = incident * joint_capture * centered_coherence * exp(+2*pi*j*mean(B-A residual)/lambda) * sum(H_B*conj(H_A) over pol).",
            "interferogram": "P_A + P_B + Re(C * exp(+2*pi*j*nominal_OPD/lambda)). Supply sample/reference response separately.",
            "RF_and_substrates": "Bulk refraction/propagation is carried by geometric OPD, and assumed lossless. Interface coefficients carry flux-normalized Fresnel or nominal coating loss and phase. Never apply bulk OPD twice.",
            "coating_assumptions": "Metal R=T=0.38, AR T=0.99. Dielectric R=T=0.47, AR T=0.995. Effective reciprocal phase signs, scalar Al reflectance, and no measured complex coating data.",
        },
    }
