"""Replay the sealed v2 ray samples and trace the complementary BS2 exit."""
import numpy as np

from optiland_primitives import trace_flat_mirror, trace_flat_plate, trace_oap45, trace_plane_aperture
from return_fts_relay_optiland import (
    EFL4_MM, R_CA_1IN_MM, R_CUT_FTS_MM, ROI_CENTERS_MM, ROI_RADIUS_MM,
    THICK_BS2_MM, THICK_COMP_MM, THICK_RF_MM, make_roi_disk_bundle, trace_arm_branch,
)

NA = np.array([0.0100, 0.0125, 0.0150])
WAVE = np.array([200.0, 400.0, 600.0])
OPD = np.array([-8.0, 0.0, 8.0])
N_RAYS = 20000
SEED = 20261204
PORT2_PLANE_DISTANCE_MM = 50.0


def trace_port2(b_in, geom, index, dz):
    """Trace both exits normal to the reverse OAP4-to-BS2 chief ray."""
    b = b_in.copy()
    n = geom["n_bs2"]
    col = geom["d_col_fts"]
    arm_a = geom["u_armA"]
    bs2 = geom["p_bs2_front"]
    comp = geom["p_comp_front"]
    aperture = R_CUT_FTS_MM
    trace_flat_plate(b, geom["p_cav"], np.array([0.0, 0.0, -1.0]), THICK_RF_MM, index, 15.0)
    trace_flat_mirror(b, geom["p_bs1_hit"], geom["bs1_normal"], 12.7)
    trace_oap45(b, geom["p_oap4"], geom["d_in4"], col, EFL4_MM, R_CA_1IN_MM, "focus_to_collimated")

    a = b.copy()
    trace_flat_mirror(a, bs2, n, aperture)
    trace_flat_plate(a, comp, -n, THICK_COMP_MM, index, aperture)
    trace_flat_mirror(a, geom["p_mfixed"], -arm_a, aperture)
    trace_flat_plate(a, comp - THICK_COMP_MM * n, n, THICK_COMP_MM, index, aperture)
    trace_flat_mirror(a, bs2, n, aperture)

    trace_flat_plate(b, bs2, -n, THICK_BS2_MM, index, aperture)
    trace_flat_mirror(b, geom["p_mscan_nom"] + dz * col, -col, aperture)
    trace_flat_plate(b, bs2 - THICK_BS2_MM * n, n, THICK_BS2_MM, index, aperture)

    plane_center = bs2 - PORT2_PLANE_DISTANCE_MM * col
    for ray in (a, b):
        trace_plane_aperture(ray, plane_center, -col)
    return a, b


def residual_statistics(a, b, eligible, nominal_nm, wave_nm):
    """Use an A-arm mean piston for both arms and remove B's nominal scan."""
    a_nm = a.opd[eligible] * 1e6
    b_nm = b.opd[eligible] * 1e6 - nominal_nm
    piston = np.mean(a_nm)
    residual_nm = np.stack((a_nm - piston, b_nm - piston))
    delta_nm = residual_nm[1] - residual_nm[0]
    average = np.mean(residual_nm, axis=1)
    centered_coherence = np.mean(np.exp(2j * np.pi * (delta_nm - np.mean(delta_nm)) / wave_nm))
    return average, float(np.std(delta_nm)), centered_coherence


def local_positions(ray, plane):
    # v2 trace_plane_aperture returns only the incoming alive rays. Project the
    # full RayBundle onto its axes to preserve the original paired sample index.
    return (ray.pos - plane["p_det"]) @ plane["B_det"][:, :2]


def captures(a, b, a_xy, b_xy, centers):
    m_xy = (a_xy + b_xy) * 0.5
    a_in = (np.sum((a_xy[:, None, :] - centers)**2, axis=-1) <= ROI_RADIUS_MM**2) & a.alive[:, None]
    b_in = (np.sum((b_xy[:, None, :] - centers)**2, axis=-1) <= ROI_RADIUS_MM**2) & b.alive[:, None]
    midpoint = ((np.sum((m_xy[:, None, :] - centers)**2, axis=-1) <= ROI_RADIUS_MM**2)
                & (a.alive & b.alive)[:, None])
    return a_in, b_in, a_in & b_in, midpoint


def geometry_transfer(kohler, ret, indexes):
    """Return 27-case capture counts, signed residuals and complex coherence."""
    geometry = {key: np.asarray(value) if isinstance(value, list) else value
                for key, value in ret["geometry"].items()}
    centers = geometry["det_centers_mm"]
    wall = (len(NA), len(OPD), len(WAVE), len(ROI_CENTERS_MM))
    incident = np.empty((len(NA), len(WAVE), len(ROI_CENTERS_MM)))
    counts = np.empty(wall + (4, 5), dtype=np.int32)
    midpoint_v = np.empty(wall)
    port2_survival = np.empty(wall + (3,), dtype=np.int32)
    arm_mean = np.empty(wall + (2, 2))
    opd_std = np.empty(wall + (2,))
    coherence = np.empty(wall + (2,), dtype=np.complex128)
    incoming = {(r["na_sample"], r["wave_nm"]): r for r in kohler["cases"]}
    sealed = {(r["na_sample"], r["opd_mm"], r["wave_nm"]): r for r in ret["crosstalk_records"]}

    for i, na in enumerate(NA):
        for k, wave in enumerate(WAVE):
            incident[i, k] = [r["p_lossless_uW"] for r in incoming[na, wave]["roi_stats"]]
            for j, opd in enumerate(OPD):
                record = sealed[na, opd, wave]
                assert record["rays_per_roi"] == N_RAYS
                for roi, center in enumerate(ROI_CENTERS_MM):
                    key = (i, j, k, roi)
                    ray = make_roi_disk_bundle(center, na, wave, n_rays=N_RAYS, seed=SEED + roi)
                    a, a_plane = trace_arm_branch(ray, geometry, indexes[wave], "A_fixed", opd / 2, geometry["d_out5"])
                    b, b_plane = trace_arm_branch(ray, geometry, indexes[wave], "B_scan", opd / 2, geometry["d_out5"])
                    selected = captures(a, b, local_positions(a, a_plane), local_positions(b, b_plane), centers)
                    counts[key] = [np.count_nonzero(m, axis=0) for m in selected]
                    local = selected[3][:, roi]
                    midpoint_delta = (b.opd[local] - a.opd[local]) * 1e6 - opd * 1e6
                    midpoint_v[key] = abs(np.mean(np.exp(2j * np.pi * midpoint_delta / wave)))
                    local = selected[2][:, roi]
                    arm_mean[key + (0,)], opd_std[key + (0,)], coherence[key + (0,)] = residual_statistics(
                        a, b, local, opd * 1e6, wave)

                    a, b = trace_port2(ray, geometry, indexes[wave], opd / 2)
                    both = a.alive & b.alive
                    port2_survival[key] = [np.count_nonzero(ok) for ok in (a.alive, b.alive, both)]
                    arm_mean[key + (1,)], opd_std[key + (1,)], coherence[key + (1,)] = residual_statistics(
                        a, b, both, opd * 1e6, wave)

                case = counts[i, j, k]
                previous = np.stack((*record["per_arm_count_matrices_5x5"], record["joint_count_matrix_5x5"],
                                     np.rint(np.asarray(record["matrix_5x5"]) * N_RAYS)))
                np.testing.assert_array_equal(case.transpose(1, 0, 2), previous)
                np.testing.assert_allclose(midpoint_v[i, j, k], record["full_disk_visibility_per_roi"], atol=2e-8, rtol=0)
        print(f"Geometry replay verified at NA={na:.4f}", flush=True)

    same_core = counts[:, :, :, np.arange(5), :, np.arange(5)].transpose(1, 2, 3, 0, 4) / N_RAYS
    # Combine by path: Port 1 has verified same-core capture; Port 2 has only
    # survival to its free-beam reference plane. Preserve these separate arrays.
    joint = counts[..., 2, :]
    assert np.count_nonzero(joint[..., ~np.eye(5, dtype=bool)]) == 0
    np.testing.assert_allclose([same_core[..., 2].min(), same_core[..., 2].max()],
                               [0.98575, 0.99845], atol=1e-12, rtol=0)
    np.testing.assert_allclose(midpoint_v[:, 2, 0].min(), 0.990702, atol=5e-7, rtol=0)
    np.testing.assert_allclose(arm_mean[:, 1, :, :, :, 1], 0.0, atol=2e-5, rtol=0)
    return {
        "na_sample": NA,
        "opd_nominal_mm": OPD,
        "geometry_wavelength_nm": WAVE,
        "roi_centers_mm": np.asarray(ROI_CENTERS_MM),
        "port1_detector_centers_mm": centers,
        "kohler_lossless_anchor_uW": incident,
        "port1_core_count_matrix": counts,
        "port1_core_capture": same_core,
        "port1_midpoint_fringe_visibility": midpoint_v,
        "port2_plane_survival_count": port2_survival,
        "port2_plane_survival": port2_survival / N_RAYS,
        "arm_opd_residual_nm": arm_mean,
        "arm_phase_residual_rad": 2 * np.pi * arm_mean / WAVE[None, None, :, None, None, None],
        "differential_opd_std_nm": opd_std,
        "geometry_centered_coherence": coherence,
        "geometry_fringe_visibility": np.abs(coherence),
    }


def wavelength_interp(values, wave_nm, axis):
    """Piecewise-linear anchor interpolation with all other axes preserved."""
    if wave_nm[0] < WAVE[0] or wave_nm[-1] > WAVE[-1]:
        raise ValueError("Geometry wavelength outside the validated interpolation range")
    rows = np.moveaxis(values, axis, -1)
    interpolated = np.stack([np.interp(wave_nm, WAVE, row) for row in rows.reshape(-1, len(WAVE))])
    return np.moveaxis(interpolated.reshape(rows.shape[:-1] + (len(wave_nm),)), -1, axis)
