"""Chief-ray flux-normalized Fresnel and coating transfers for the two FTS ports."""
import numpy as np

SCENARIOS = ("Metal_5050", "Diel_5050", "Uncoated_Control")
PORTS = ("Port_1", "Port_2")
ARMS = ("A_fixed", "B_scan")
POLS = ("s", "p")
# The active BS2 face is the +X face. The back face and Comp are passive.
# One fold mirror per arm. OAP5 applies at the detector port only.
PATHS = (
    (
        ("BS2_front_R_air", "Comp_T_in", "Comp_T_out", "arm_mirror",
         "Comp_T_in", "Comp_T_out", "BS2_front_T_in", "BS2_back_T_out", "OAP5"),
        ("BS2_front_T_in", "BS2_back_T_out", "arm_mirror", "BS2_back_T_in",
         "BS2_front_R_glass", "BS2_back_T_out", "OAP5"),
    ),
    (
        ("BS2_front_R_air", "Comp_T_in", "Comp_T_out", "arm_mirror",
         "Comp_T_in", "Comp_T_out", "BS2_front_R_air"),
        ("BS2_front_T_in", "BS2_back_T_out", "arm_mirror", "BS2_back_T_in",
         "BS2_front_T_out"),
    ),
)
INTERFACES = (
    "BS1_back_T_in", "BS1_front_T_out", "RF_T_in", "RF_T_out", "BS1_front_R_air",
    "BS2_front_R_air", "BS2_front_R_glass", "BS2_front_T_in", "BS2_front_T_out",
    "BS2_back_T_in", "BS2_back_T_out", "Comp_T_in", "Comp_T_out",
    "arm_mirror", "OAP5",
)


def unit(v):
    return v / np.linalg.norm(v)


def basis(s, k):
    return np.stack((s, np.cross(s, k)))


def polarization_transfer(geometry):
    """Transport the transverse BS1 exit basis through the nominal OAP4 fold."""
    k_rf = np.array([0.0, 0.0, -1.0])
    k_oap4 = unit(np.asarray(geometry["d_in4"]))
    k_bs2 = unit(np.asarray(geometry["d_col_fts"]))
    n_bs1 = unit(np.asarray(geometry["bs1_normal"]))
    n_bs2 = unit(np.asarray(geometry["n_bs2"]))
    s_bs1 = unit(np.cross(k_rf, n_bs1))
    s_bs2 = unit(np.cross(k_bs2, n_bs2))
    n_oap4 = unit(k_oap4 - k_bs2)
    reflection = np.eye(3) - 2 * np.outer(n_oap4, n_oap4)
    np.testing.assert_allclose(reflection @ k_oap4, k_bs2, atol=1e-14)
    np.testing.assert_allclose(k_rf - 2 * (k_rf @ n_bs1) * n_bs1, k_oap4, atol=1e-14)
    bs1 = basis(s_bs1, k_oap4)
    bs2 = basis(s_bs2, k_bs2)
    mixing = bs2 @ reflection @ bs1.T
    np.testing.assert_allclose(np.abs(mixing), [[0, 1], [1, 0]], atol=1e-14)
    np.testing.assert_allclose(mixing @ mixing.T, np.eye(2), atol=1e-14)
    return {
        "basis_bs1_exit_sp_xyz": bs1.tolist(),
        "basis_bs2_incident_sp_xyz": bs2.tolist(),
        "oap4_chief_normal_xyz": n_oap4.tolist(),
        "bs1_exit_to_bs2_incident_sp": mixing.tolist(),
        "cos_incidence_bs1_air": float(abs(k_rf @ n_bs1)),
        "cos_incidence_bs2_air": float(abs(k_bs2 @ n_bs2)),
    }


def fresnel(n, ci):
    """Lossless air-to-glass pair with fixed s and p=s cross k; reverse r=-r."""
    ct = np.sqrt(1.0 - (1.0 - ci**2) / n**2)
    r = np.stack(((ci - n * ct) / (ci + n * ct), (n * ci - ct) / (n * ci + ct)))
    t = np.sqrt(1.0 - r**2)
    return r, t


def solve_paths(wave_nm, index, pol):
    """Return interface and path fields, excluding bulk phase and capture."""
    r1, t1 = fresnel(index, pol["cos_incidence_bs1_air"])
    r2, t2 = fresnel(index, pol["cos_incidence_bs2_air"])
    _, t_normal = fresnel(index, 1.0)
    reflectance = np.interp(wave_nm, [200, 220, 250, 300, 400, 500, 600],
                            [0.85, 0.865, 0.88, 0.90, 0.91, 0.91, 0.90])
    mirror = np.array([[-1.0], [1.0]]) * np.sqrt(reflectance)
    mixing = np.asarray(pol["bs1_exit_to_bs2_incident_sp"])
    interface_spectra = []
    bs2_launch = []
    system = []
    for split, ar in ((0.38, 0.99), (0.47, 0.995), (None, None)):
        split_r1, split_r2 = r1, r2
        split_t1, split_t2 = t1, t2
        ar_oblique1, ar_oblique2, ar_normal = t1, t2, t_normal
        if split is not None:
            # Effective reciprocal splitter with opposite reflection signs and
            # real transmission in the local scattering basis. Vendor phase absent.
            split_r1, split_r2 = np.sign(r1) * np.sqrt(split), np.sign(r2) * np.sqrt(split)
            split_t1 = split_t2 = np.full_like(t1, np.sqrt(split))
            ar_oblique1 = ar_oblique2 = ar_normal = np.full_like(t1, np.sqrt(ar))
        coefficients = dict(zip(INTERFACES, (
            ar_oblique1, split_t1, ar_normal, ar_normal, split_r1,
            split_r2, -split_r2, split_t2, split_t2, ar_oblique2, ar_oblique2,
            ar_oblique2, ar_oblique2, mirror, mirror,
        ), strict=True))
        # Kohler irradiance is lossless at the sample. Cross BS1 in illumination,
        # RF twice (two surfaces each way), then reflect at BS1 and fold at OAP4.
        common_bs1 = (ar_oblique1 * split_t1 * ar_normal**4 * split_r1
                      * reflectance**2.5)
        # Retain the OAP4 basis sign while reindexing the orthogonal input modes
        # in BS2 order. The factor 1/2 for unpolarized input is applied in power.
        source_col = np.argmax(np.abs(mixing), axis=1)
        launch = mixing[np.arange(2), source_col, None] * common_bs1[source_col]
        arms = np.stack([
            np.stack([np.prod([coefficients[event] for event in path], axis=0) for path in port])
            for port in PATHS
        ])
        for coefficient in coefficients.values():
            assert np.all(np.abs(coefficient) <= 1.0)
        # Reciprocal nominal air-port phase relations. Port 1 gives arm products
        # of opposite sign and Port 2 gives same-sign products.
        assert np.all(arms[0, 0] * arms[0, 1] < 0.0)
        assert np.all(arms[1, 0] * arms[1, 1] > 0.0)
        # The sum of the four selected arm powers obeys the incident power bound.
        assert np.max(np.sum(np.abs(arms)**2, axis=(0, 1))) <= 1.0 + 1e-14
        interface_spectra.append(np.stack(list(coefficients.values())))
        bs2_launch.append(launch)
        system.append(arms * launch)
    return {
        "interface_field": np.array(interface_spectra, dtype=np.complex128),
        "bs2_launch_field": np.array(bs2_launch, dtype=np.complex128),
        "system_arm_field": np.array(system, dtype=np.complex128),
    }


def historical_uncoated(wave_nm, index, pol, lossless_w):
    """Reproduce the three audit steps on the original midpoint/5 nm/RF convention."""
    r, t = fresnel(index, pol["cos_incidence_bs1_air"])
    _, rf = fresnel(index, 1.0)
    R, T = r**2, t**2
    aluminum = np.interp(wave_nm, [200, 220, 250, 300, 400, 500, 600],
                         [0.85, 0.865, 0.88, 0.90, 0.91, 0.91, 0.90])
    base = T**2 * R * rf**4 * aluminum**7
    old_arm_sum = 2 * R * T**3
    physical_arm_sum = R * (T**6 + T**4)
    steps = (
        np.mean(base * old_arm_sum, axis=0),
        np.mean(base[::-1] * old_arm_sum, axis=0),
        np.mean(base[::-1] * physical_arm_sum, axis=0),
    )
    values = [float(np.trapz(lossless_w * step, wave_nm)) for step in steps]
    np.testing.assert_allclose(values, [0.180690, 0.038766, 0.035388], rtol=6e-5, atol=5e-7)
    return dict(zip(("legacy_same_basis_symmetric", "bs1_bs2_swap_only",
                     "swap_and_interface_order"), values, strict=True))
