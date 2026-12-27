"""M1, M2, and M3 L2 Verification Suite for 405-905 nm Optiland 0.6.1 3D Model (v1).

Executes:
  - M1: 18-wavelength (+400 nm boundary) x 2 NA x 5 cores x 2 arms 20k vs 60k Sobol convergence,
        unfolded vs independent physical-coordinate ray-by-ray cross-check, and 405 nm/OD5 filter AOI audit.
  - M2: 3D (s, p) vector polarization, Metal vs Diel cube, independent event-ledger re-multiplication,
        real vs prior analytical throughput comparison (eta_illum=0.141, return_trans=0.306, slit_coupling=0.35),
        full 3D Optiland grating spectrometer audit (FWHM, smile/keystone, 5-core crosstalk, 2nd-order & LP550),
        and Backend 2 8-line CW laser combiner (FS vs F1) 3D geometric tolerance comparison.
  - M3: Full-solid 3D convex-hull mechanical clearance & wafer-side height gate audit (v5_ctrl vs opt_v1,
        Backend 1 Fiber & Backend 2 C24, tol <= 2e-6 mm).
"""
from __future__ import annotations

from itertools import combinations
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation

from config_and_base import (
    K10_GRATING,
    K8_LASER,
    NA_LIST,
    NA_MARGIN,
    NA_NOMINAL,
    OUT_DIR,
    ROI_CENTERS_MM,
    ROI_RADIUS_MM,
    W18,
    W_ALL,
    W_BOUNDARY,
    cb,
    load_filter_405nm,
    load_hardware_4b,
    load_sources_4b,
    load_uv_verification,
    mirror_reflectance_ag,
    mirror_reflectance_al,
    n_fs7980,
    op,
    write_json,
)
from host_optiland_3d import (
    C_BS,
    E_B1,
    G_B2,
    H_BS,
    J_B2,
    N_DIAG,
    POL_MODES,
    Q,
    U_RELAY,
    X,
    Y,
    Z,
    PhysicalBeam,
    illum_geometry,
    layout_cube,
    roi_transfer_matrix,
    trace_kohler_with_lp405,
    unfolded_arm,
    unfolded_detect,
    unfolded_launch,
    unfolded_relay,
    unfolded_screen,
    variant_params,
)
from spectrometer_3d import run_spectrometer_audit
from laser_combiner_3d import run_laser_combiner_audit
from geometry_solids import Box, Capsule, Cylinder, OAP, clearance


# ===========================================================================
# M1: Broadband 405-905 nm Imaging, 20k vs 60k Convergence, Cross-Check, AOI
# ===========================================================================

def _trace_point_summary(w: float, na: float, n_rays: int, variant: str = "opt_v1") -> list[dict]:
    seed = 20261225 + n_rays  # Independent Sobol sequence for 20k vs 60k
    src, _ = unfolded_launch(w, na, n_rays, point=True, seed=seed)
    arms = [unfolded_arm(src, ref=r, variant=variant) for r in (False, True)]
    for b in arms:
        unfolded_relay(b, m=1, variant=variant)
    a_h, b_h = [unfolded_screen(b, m=1, variant=variant) for b in arms]
    opd_diff_nm = (arms[1].opd - arms[0].opd) * 1e6

    def _grp(arr):
        return arr.reshape(5, n_rays, *arr.shape[1:])

    rows = []
    for m in (1, 24):
        if m == 1:
            u, ok_a = a_h, arms[0].alive
            v, ok_b = b_h, arms[1].alive
        else:
            (u, ok_a), (v, ok_b) = [unfolded_detect(b, m=m, variant=variant) for b in arms]
        rad = ROI_RADIUS_MM if m == 1 else (2.5 / m)
        ua = _grp(u)
        vb = _grp(v)
        cent_a = ua.mean(axis=1)
        cent_b = vb.mean(axis=1)
        rms_a_um = np.sqrt(np.mean(np.sum((ua - cent_a[:, None, :]) ** 2, axis=2), axis=1)) * 1000.0
        rms_b_um = np.sqrt(np.mean(np.sum((vb - cent_b[:, None, :]) ** 2, axis=2), axis=1)) * 1000.0
        reg_um = np.linalg.norm(cent_a - cent_b, axis=1) * 1000.0
        opd_mean = _grp(opd_diff_nm).mean(axis=1)
        wfe_std = _grp(opd_diff_nm).std(axis=1)
        ok_both = (ok_a & ok_b).reshape(5, n_rays)
        in_a = (np.linalg.norm(u[:, None] - Q, axis=2) <= rad)
        in_b = (np.linalg.norm(v[:, None] - Q, axis=2) <= rad)
        joint = (in_a & in_b & (ok_a & ok_b)[:, None]).reshape(5, n_rays, 5).mean(axis=1)
        for z_idx in range(5):
            rows.append({
                "variant": variant,
                "wavelength_nm": float(w),
                "is_boundary_400": bool(w == 400.0),
                "NA": float(na),
                "n_rays": int(n_rays),
                "M": int(m),
                "roi": int(z_idx),
                "Ax_mm": float(cent_a[z_idx, 0]),
                "Ay_mm": float(cent_a[z_idx, 1]),
                "Bx_mm": float(cent_b[z_idx, 0]),
                "By_mm": float(cent_b[z_idx, 1]),
                "rmsA_um": float(rms_a_um[z_idx]),
                "rmsB_um": float(rms_b_um[z_idx]),
                "reg_um": float(reg_um[z_idx]),
                "opd_mean_nm": float(opd_mean[z_idx]),
                "wfe_std_nm": float(wfe_std[z_idx]),
                "joint_self": float(joint[z_idx, z_idx]),
                "alive": float(ok_both[z_idx].mean()),
            })
    return rows


def run_m1() -> dict:
    print("[M1] Running 405-905 nm imaging, 20k vs 60k convergence, cross-check, and 405 nm filter AOI...", flush=True)
    # 1) 18 wavelengths + 400 nm boundary check x 2 NAs x 5 cores x 2 arms (20k vs 60k)
    conv_rows = []
    for n_rays in (20000, 60000):
        for na in NA_LIST:
            for w in W_ALL:
                conv_rows.extend(_trace_point_summary(w, na, n_rays, variant="opt_v1"))
    df_conv = pd.DataFrame(conv_rows)
    df_conv.to_csv(OUT_DIR / "m1_imaging_convergence.csv", index=False)

    # Also compute v5_ctrl (400 nm focus) at 20k on W_ALL for broadband RMS comparison
    ctrl_rows = []
    for na in NA_LIST:
        for w in W_ALL:
            ctrl_rows.extend(_trace_point_summary(w, na, 20000, variant="v5_ctrl"))
    df_ctrl = pd.DataFrame(ctrl_rows)
    df_ctrl.to_csv(OUT_DIR / "m1_v5_ctrl_focus_compare.csv", index=False)

    # Pair 20k vs 60k differences
    d20 = df_conv[df_conv["n_rays"] == 20000].sort_values(["wavelength_nm", "NA", "M", "roi"]).reset_index(drop=True)
    d60 = df_conv[df_conv["n_rays"] == 60000].sort_values(["wavelength_nm", "NA", "M", "roi"]).reset_index(drop=True)
    rms_diff_um = np.maximum(np.abs(d60["rmsA_um"] - d20["rmsA_um"]), np.abs(d60["rmsB_um"] - d20["rmsB_um"]))
    cent_diff_um = np.hypot(d60["Ax_mm"] - d20["Ax_mm"], d60["Ay_mm"] - d20["Ay_mm"]) * 1000.0

    # Extended-disk (200 um core) nominal trace at 20k across W18 x 2 NAs
    ext_rows = []
    for na in NA_LIST:
        for w in W18:
            src, _ = unfolded_launch(w, na, 8192, point=False, seed=20261225)
            arms = [unfolded_arm(src, ref=r, variant="opt_v1") for r in (False, True)]
            for b in arms:
                unfolded_relay(b, m=1, variant="opt_v1")
            ah = unfolded_screen(arms[0], m=1, variant="opt_v1")
            bh = unfolded_screen(arms[1], m=1, variant="opt_v1")
            for m in (1, 24):
                if m == 1:
                    (u, ok_a), (v, ok_b) = (ah, arms[0].alive), (bh, arms[1].alive)
                else:
                    (u, ok_a), (v, ok_b) = [unfolded_detect(b, m=m, variant="opt_v1") for b in arms]
                rad = ROI_RADIUS_MM if m == 1 else (2.5 / m)
                ok = ok_a & ok_b & (np.linalg.norm(ah[:, None] - Q, axis=2) <= ROI_RADIUS_MM).any(axis=1)
                mat = roi_transfer_matrix(u, ok, rad)
                for z_idx in range(5):
                    ext_rows.append({
                        "wavelength_nm": float(w),
                        "NA": float(na),
                        "M": int(m),
                        "roi": int(z_idx),
                        "self_collect": float(mat[z_idx, z_idx]),
                        "max_xt": float(np.max(np.delete(mat[z_idx], z_idx))),
                    })
    df_ext = pd.DataFrame(ext_rows)
    df_ext.to_csv(OUT_DIR / "m1_extended_nominal.csv", index=False)

    # 2) Unfolded vs Independent Physical-Coordinate ray-by-ray cross-check (all 18 wavelengths, >=256 rays/core)
    xcheck_rows = []
    for w in W18:
        src, _ = unfolded_launch(w, NA_MARGIN, 256, point=False, seed=20261225)
        for ref in (False, True):
            u_arm = unfolded_arm(src, ref=ref, variant="opt_v1")
            p_arm = PhysicalBeam(src.copy(), variant="opt_v1")
            p_arm.port_cube(ref)
            p_arm.terminal_arm(ref)
            p_arm.combine_cube(ref)
            assert np.array_equal(u_arm.alive, p_arm.b.alive)
            dp = float(np.max(np.abs(u_arm.pos - p_arm.b.pos)))
            dk = float(np.max(np.abs(u_arm.dir - p_arm.b.dir)))
            do = float(np.max(np.abs(u_arm.opd - p_arm.b.opd)))
            assert dp < 1e-10, f"Position mismatch at {w} nm ref={ref}: {dp}"
            assert dk < 1e-12, f"Direction mismatch at {w} nm ref={ref}: {dk}"
            assert do < 1e-10, f"OPD mismatch at {w} nm ref={ref}: {do}"
            xcheck_rows.append({
                "wavelength_nm": float(w),
                "arm": "Ref_B" if ref else "Sample_A",
                "n_rays_total": int(len(u_arm.alive)),
                "alive_frac": float(u_arm.alive.mean()),
                "max_pos_diff_mm": dp,
                "max_dir_diff": dk,
                "max_opd_diff_mm": do,
                "max_pol_err": float(p_arm.max_pol_err),
            })
    df_xc = pd.DataFrame(xcheck_rows)
    df_xc.to_csv(OUT_DIR / "m1_crosscheck_unfolded_vs_physical.csv", index=False)

    # 3) 405 nm / OD 5 Filter real AOI distribution & thin-film blue-shift impact on sub-400 nm UV ratio
    flt_df = load_filter_405nm()
    src_df = load_sources_4b()
    uv_ref = load_uv_verification()
    w_grid = src_df["wavelength_nm"].to_numpy(dtype=float)  # 200..1100 nm
    rad_eq = src_df["EQ99X_LDLS_W_m2_sr_nm"].to_numpy(dtype=float)
    flt_w = flt_df["wavelength_nm"].to_numpy(dtype=float)
    flt_t = flt_df["transmittance"].to_numpy(dtype=float)

    m_sub400 = (w_grid >= 200.0) & (w_grid <= 400.0)
    m_inband = (w_grid >= 200.0) & (w_grid <= 905.0)
    mech_bypass = float(uv_ref["blue_shift_+0nm"]["mechanical_bypass_modeled"])

    aoi_summary = {}
    for na in NA_LIST:
        res_k = trace_kohler_with_lp405(406.0, na, n_rays=100000, variant="opt_v1", seed=20261204)
        for loc_key, aoi_arr in [
            ("collimated_FS_OAP2", res_k["aoi_lp405_deg"]),
            ("post_OAP3_diagnostic", res_k["aoi_post_oap3_deg"]),
        ]:
            th_rad = np.deg2rad(aoi_arr)
            stats = {
                "n_rays": int(len(aoi_arr)),
                "mean_deg": float(np.mean(aoi_arr)),
                "p50_deg": float(np.percentile(aoi_arr, 50)),
                "p95_deg": float(np.percentile(aoi_arr, 95)),
                "p99_deg": float(np.percentile(aoi_arr, 99)),
                "max_deg": float(np.max(aoi_arr)),
                "hist_deg_edges": np.linspace(0.0, max(2.5, float(np.max(aoi_arr)) * 1.05), 51).tolist(),
            }
            hist_c, _ = np.histogram(aoi_arr, bins=stats["hist_deg_edges"], density=True)
            stats["hist_density"] = hist_c.tolist()

            # Compute ray-averaged thin-film blue shift and sub-400 nm ratio for n_eff = 1.65 (and 1.50, 2.00)
            # Sample 2000 rays deterministically for fast exact ray-averaged transmittance integral
            th_sub = th_rad[:: max(1, len(th_rad) // 2000)]
            neff_results = {}
            for n_eff in (1.50, 1.65, 2.00):
                scale = np.sqrt(1.0 - (np.sin(th_sub) ** 2) / (n_eff ** 2))
                dl_mean_nm = float(405.0 * (np.mean(scale) - 1.0))
                dl_p95_nm = float(405.0 * (np.percentile(scale, 5) - 1.0))
                dl_max_nm = float(405.0 * (np.min(scale) - 1.0))
                # Shifted filter transmittance: T_eff(lam) = mean_i [ T_0(lam / scale_i) ]
                # (blue shift means edge 405 -> 405*scale < 405, so at lam it reads T_0(lam / scale))
                w_eval = w_grid[:, None] / scale[None, :]
                t_eff = np.mean(np.interp(w_eval, flt_w, flt_t, left=flt_t[0], right=flt_t[-1]), axis=1)
                t_0deg = np.interp(w_grid, flt_w, flt_t, left=flt_t[0], right=flt_t[-1])
                p_sub_0 = float(np.trapz(rad_eq[m_sub400] * t_0deg[m_sub400], w_grid[m_sub400]))
                p_tot_0 = float(np.trapz(rad_eq[m_inband] * t_0deg[m_inband], w_grid[m_inband]))
                p_sub_aoi = float(np.trapz(rad_eq[m_sub400] * t_eff[m_sub400], w_grid[m_sub400]))
                p_tot_aoi = float(np.trapz(rad_eq[m_inband] * t_eff[m_inband], w_grid[m_inband]))
                neff_results[f"neff_{n_eff:.2f}"] = {
                    "delta_lambda_mean_nm": dl_mean_nm,
                    "delta_lambda_p95_nm": dl_p95_nm,
                    "delta_lambda_max_nm": dl_max_nm,
                    "sub400_optical_0deg": p_sub_0 / p_tot_0,
                    "sub400_optical_with_aoi": p_sub_aoi / p_tot_aoi,
                    "sub400_total_with_bypass_0deg": p_sub_0 / p_tot_0 + mech_bypass,
                    "sub400_total_with_bypass_aoi": p_sub_aoi / p_tot_aoi + mech_bypass,
                    "pass_lt_1e4": bool((p_sub_aoi / p_tot_aoi + mech_bypass) < 1e-4),
                    "t_eff_at_400nm": float(np.interp(400.0, w_grid, t_eff)),
                    "t_eff_at_406nm": float(np.interp(406.0, w_grid, t_eff)),
                }
            stats["blue_shift_by_neff"] = neff_results
            aoi_summary[f"{loc_key}_NA{na:.4f}"] = stats

    write_json(OUT_DIR / "m1_filter_aoi_audit.json", aoi_summary)

    m1_summary = {
        "n_wavelengths_main": int(len(W18)),
        "boundary_wavelengths_nm": W_BOUNDARY.tolist(),
        "max_20k_vs_60k_rms_diff_um": float(rms_diff_um.max()),
        "max_20k_vs_60k_centroid_diff_um": float(cent_diff_um.max()),
        "opt_v1_max_rms_NA0125_M1_um": float(d60[(d60["NA"] == NA_NOMINAL) & (d60["M"] == 1) & (~d60["is_boundary_400"])][["rmsA_um", "rmsB_um"]].to_numpy().max()),
        "opt_v1_max_rms_NA0150_M1_um": float(d60[(d60["NA"] == NA_MARGIN) & (d60["M"] == 1) & (~d60["is_boundary_400"])][["rmsA_um", "rmsB_um"]].to_numpy().max()),
        "opt_v1_max_rms_NA0150_M24_um": float(d60[(d60["NA"] == NA_MARGIN) & (d60["M"] == 24) & (~d60["is_boundary_400"])][["rmsA_um", "rmsB_um"]].to_numpy().max()),
        "v5_ctrl_max_rms_NA0150_M1_um": float(df_ctrl[(df_ctrl["NA"] == NA_MARGIN) & (df_ctrl["M"] == 1) & (~df_ctrl["is_boundary_400"])][["rmsA_um", "rmsB_um"]].to_numpy().max()),
        "crosscheck_max_pos_diff_mm": float(df_xc["max_pos_diff_mm"].max()),
        "crosscheck_max_dir_diff": float(df_xc["max_dir_diff"].max()),
        "crosscheck_max_opd_diff_mm": float(df_xc["max_opd_diff_mm"].max()),
        "crosscheck_passed": True,
        "lp405_collimated_NA0125_mean_aoi_deg": aoi_summary["collimated_FS_OAP2_NA0.0125"]["mean_deg"],
        "lp405_collimated_NA0125_p95_aoi_deg": aoi_summary["collimated_FS_OAP2_NA0.0125"]["p95_deg"],
        "lp405_collimated_NA0125_max_aoi_deg": aoi_summary["collimated_FS_OAP2_NA0.0125"]["max_deg"],
        "lp405_collimated_NA0125_neff165_dlam_p95_nm": aoi_summary["collimated_FS_OAP2_NA0.0125"]["blue_shift_by_neff"]["neff_1.65"]["delta_lambda_p95_nm"],
        "lp405_collimated_NA0125_neff165_sub400_total": aoi_summary["collimated_FS_OAP2_NA0.0125"]["blue_shift_by_neff"]["neff_1.65"]["sub400_total_with_bypass_aoi"],
    }
    print("[M1] Done:", m1_summary, flush=True)
    return m1_summary


# ===========================================================================
# M2: Vector Polarization, Per-Interface Ledger, Real vs Prior Efficiency, Spectrometer & Laser Combiner
# ===========================================================================

def _recheck_ledger_events(events: list[tuple]) -> float:
    """Independently re-multiply step factors from event ledger and return max relative error."""
    cum = np.ones(3, dtype=float)
    max_rel = 0.0
    for evt in events:
        step = np.array(evt[3:6], dtype=float)
        recorded = np.array(evt[6:9], dtype=float)
        cum = cum * step
        rel = float(np.max(np.abs(cum - recorded) / np.maximum(np.abs(recorded), 1e-30)))
        max_rel = max(max_rel, rel)
    return max_rel


def run_m2() -> dict:
    print("[M2] Running 3D vector polarization, flux ledger, real vs prior comparison, 3D spectrometer, and laser combiner...", flush=True)
    hw4b = load_hardware_4b()
    flt_df = load_filter_405nm()
    src_df = load_sources_4b()
    bundle = cb.load_frozen_bundle()
    sample_dc = cb.ComplexCavityModel8P(W18, bundle["geometry"]).evaluate_dc(bundle["theta_opt"])  # (5, 18)
    eta_g1_map = dict(zip(hw4b["wavelengths_nm"], hw4b["grating_efficiency_at_4b"]))

    # Pre-trace geometric Köhler illuminator once per NA (chromatic index updates cleanly via n_fs7980(w))
    flux_rows = []
    ledger_rows = []
    eff_rows = []
    max_pol_err = 0.0
    max_ledger_rel_err = 0.0

    spec0 = op.load_eq99x_spectrum()
    # Analytical lossless launched étendue inside na_launch=0.095 vs ROI étendue
    # In hardware_4b: kohler_field_radius = 350 um (area 3.848e-7 m^2), sample_NA = 0.0125 -> solid angle 4.909e-4 sr
    # Incident irradiance in hardware_4b is L(lam) * Omega_sample * eta_illum_pre_filter * T_filter(lam)
    # Therefore, for a single ROI of radius 100 um (area A_roi = pi*(0.1 mm)^2), the lossless geometric power at sample
    # for unit spectral radiance (1 W/(mm^2 sr nm)) is G_roi = A_roi * pi * NA^2.
    # Comparing real Optiland ray-traced power landing in ROI i (with all mirror/AR/BS/window losses) against
    # lossless L * A_roi * pi * NA^2 directly yields the exact physical illumination efficiency eta_illum_real(lambda)!

    for na in NA_LIST:
        g_roi_mm2_sr = np.pi * (ROI_RADIUS_MM ** 2) * np.pi * (na ** 2)
        # Reference total power per unit radiance in launch cone: A_src_eff * trunc * pi * na_launch^2
        # In ko.launch_eq99x_rays, weights sum to L_inband * A_src_eff * trunc * pi * na_launch^2
        # So weight / L_inband is exact ray étendue (mm^2 * sr)!
        for iw, w in enumerate(W18):
            t_flt = float(np.interp(w, flt_df["wavelength_nm"], flt_df["transmittance"]))
            for mirror_coat in ("Ag", "Al") if na == NA_NOMINAL else ("Ag",):
                kres = trace_kohler_with_lp405(
                    w, na, n_rays=100000, variant="opt_v1", mirror_coating=mirror_coat, seed=20261204, filter_t_override=t_flt
                )
                src_after_oap3 = kres["beam_after_oap3"]
                ray_etendue = src_after_oap3.b.weight / spec0["L_inband_w_mm2_sr"]  # mm^2 * sr per ray

                # Trace illumination to wafer Z=0 (Sample A port + RF window) to measure real eta_illum
                ill = src_after_oap3.copy()
                ill.port_cube(ref=False)
                ill.plane("RF_in", "RF", -3.0 * Z, Z, 1.0, ill.n, "AR", 12.7)
                ill.plane("RF_out", "RF", np.zeros(3), Z, ill.n, 1.0, "AR", 12.7)
                max_pol_err = max(max_pol_err, ill.max_pol_err)
                max_ledger_rel_err = max(max_ledger_rel_err, _recheck_ledger_events(ill.events))

                xy_waf = ill.b.pos[:, :2]
                in_roi_waf = (np.linalg.norm(xy_waf[:, None] - Q, axis=2) <= ROI_RADIUS_MM) & ill.b.alive[:, None]
                # Pre-filter illumination efficiency (divide out t_flt so directly comparable to hardware_4b eta_illum_pre_filter=0.14112)
                # Note: hardware_4b's eta_illum_pre_filter = 0.14112 is PRE-BS1 or POST-BS1?
                # Wait: in hardware_4b, arm_power_split has sample_arm_fraction_of_incident = 0.48 AFTER sample_plane_irradiance,
                # OR wait: let's compute BOTH pre-BS1 (after OAP3 + LP405_rear AR, excluding BS1 split) AND post-BS1 (at wafer Z=0)!
                # Actually, trace a lossless-BS1 copy or divide by BS1_T * AR^2 to report BOTH clearly!
                etendue_at_wafer_lossless = np.array([ray_etendue[in_roi_waf[:, i]].sum() for i in range(5)])
                # Geometric capture fraction relative to ideal G_roi = A_roi * pi * NA^2
                geom_illum_fill = float(np.mean(etendue_at_wafer_lossless) / g_roi_mm2_sr)
                # Full physical illumination factor at wafer (Diel mode, pre-filter & post-filter)
                eta_illum_wafer_post_diel = geom_illum_fill * float(ill.factor[1])
                eta_illum_wafer_pre_diel = eta_illum_wafer_post_diel / max(t_flt, 1e-30)
                # Pre-BS1 (pure Kohler illuminator mirrors + LP405 AR, before BS1 50:50 split)
                # In ill.events, BS1 adds cube_entry (AR), cube_T (T), cube_exit (AR), RF_in (AR), RF_out (AR)
                f_kohler_only = float(src_after_oap3.factor[1]) / max(t_flt, 1e-30)
                eta_illum_kohler_pre_bs = geom_illum_fill * f_kohler_only

                # Trace full two arms (A=Sample, B=Ref) to Fiber plane (M=1) and B2 PD plane (M=24)
                arms_out = []
                for ref in (False, True):
                    c = src_after_oap3.copy()
                    c.port_cube(ref)
                    c.terminal_arm(ref)
                    # Record exact end-mirror hit coordinates for ROI tagging
                    xy_end = c.hits[-3][1]
                    if ref:
                        xy_end = (xy_end - C_BS) @ H_BS + C_BS
                    # Map alive subset back to full array length
                    # Note: c.hits[-3][1] has length == sum(alive at mirror). Let's track on full indices cleanly:
                    # Wait: check if any rays died in port/terminal; if all survived, len==len(c.b.alive)
                    c.combine_cube(ref)
                    c.train_relay(1)
                    h_xy = c.focal_plane_h(apply_5core_mask=True)
                    max_pol_err = max(max_pol_err, c.max_pol_err)
                    max_ledger_rel_err = max(max_ledger_rel_err, _recheck_ledger_events(c.events))
                    arms_out.append((c, h_xy))

                # Evaluate M=1 (5-core fiber) and M=24 (TO-18 PD)
                for m in (1, 24):
                    if mirror_coat == "Al" and m == 24:
                        continue
                    det_store = []
                    for r_idx, (c_arm, h_xy) in enumerate(arms_out):
                        v = c_arm.copy()
                        u_xy = v.detector_plane(m)
                        max_pol_err = max(max_pol_err, v.max_pol_err)
                        l_err = _recheck_ledger_events(v.events)
                        max_ledger_rel_err = max(max_ledger_rel_err, l_err)
                        assert v.max_pol_err < 1e-12, f"Pol error {v.max_pol_err}"
                        assert l_err < 1e-12, f"Ledger re-mult error {l_err}"
                        rad_acc = ROI_RADIUS_MM if m == 1 else (2.5 / m)
                        hits_det = (np.linalg.norm(u_xy[:, None] - Q, axis=2) <= rad_acc) & v.b.alive[:, None]
                        ef = np.sum(v.field ** 2, axis=(1, 2)) / 2.0
                        det_store.append((v, hits_det, ef))
                        if na == NA_NOMINAL and mirror_coat == "Ag" and w in (406.0, 659.0, 898.0, 905.0):
                            for seq_i, evt in enumerate(v.events):
                                ledger_rows.append({
                                    "wavelength_nm": float(w),
                                    "NA": float(na),
                                    "M": int(m),
                                    "arm": "Ref_B" if r_idx else "Sample_A",
                                    "seq": int(seq_i),
                                    "interface": evt[0],
                                    "kind": evt[1],
                                    "alive": int(evt[2]),
                                    "step_metal": evt[3],
                                    "step_diel": evt[4],
                                    "step_ar005": evt[5],
                                    "cum_metal": evt[6],
                                    "cum_diel": evt[7],
                                    "cum_ar005": evt[8],
                                })

                    a_det, b_det = det_store
                    # Polarization vector overlap <E_A . E_B> across surviving joint rays
                    gram = (a_det[0].field * b_det[0].field).sum(axis=(1, 2)) / 2.0

                    # Exact return optics transmission from wafer (Sample A) to detector plane:
                    # Ratio of cumulative factor at detector to cumulative factor at wafer!
                    ret_trans_diel = float(a_det[0].factor[1] / ill.factor[1])
                    ret_trans_metal = float(a_det[0].factor[0] / ill.factor[0])
                    # Include geometric survival from wafer ROI to detector ROI
                    surv_geom_a = float(np.mean([
                        ray_etendue[a_det[1][:, i] & in_roi_waf[:, i]].sum() / max(ray_etendue[in_roi_waf[:, i]].sum(), 1e-30)
                        for i in range(5)
                    ]))
                    ret_trans_eff_diel = ret_trans_diel * surv_geom_a
                    ret_trans_eff_metal = ret_trans_metal * surv_geom_a

                    # Radiance scale from frozen EQ-99X table (W / (m^2 sr nm) -> W / (mm^2 sr nm) = *1e-6)
                    rad_w_mm2_sr_nm = float(np.interp(w, src_df["wavelength_nm"], src_df["EQ99X_LDLS_W_m2_sr_nm"])) * 1e-6
                    # Spectral power per nm in pW/nm at detector for each ROI
                    for i in range(5):
                        for si, coat_name in enumerate(("Metal", "Diel")):
                            pa_pW_nm = float((ray_etendue * rad_w_mm2_sr_nm * a_det[2])[a_det[1][:, i]].sum() * a_det[0].factor[si] * 1e12)
                            pb_pW_nm = float((ray_etendue * rad_w_mm2_sr_nm * b_det[2])[b_det[1][:, i]].sum() * b_det[0].factor[si] * 1e12)
                            sa_pW_nm = pa_pW_nm * float(sample_dc[i, iw])
                            joint_mask = a_det[1][:, i] & b_det[1][:, i]
                            pol_overlap = float(np.abs(np.mean(gram[joint_mask]))) if np.any(joint_mask) else 0.0
                            flux_rows.append({
                                "wavelength_nm": float(w),
                                "NA": float(na),
                                "M": int(m),
                                "mirror_coat": mirror_coat,
                                "bs_coat": coat_name,
                                "roi": int(i),
                                "joint_rays": int(joint_mask.sum()),
                                "A_unit_pW_per_nm": pa_pW_nm,
                                "B_ref_pW_per_nm": pb_pW_nm,
                                "A_sample_pW_per_nm": sa_pW_nm,
                                "pol_overlap": pol_overlap,
                                "max_pol_err": float(max(a_det[0].max_pol_err, b_det[0].max_pol_err)),
                            })

                    if m == 1:
                        eff_rows.append({
                            "wavelength_nm": float(w),
                            "NA": float(na),
                            "mirror_coat": mirror_coat,
                            "filter_T_405nm": t_flt,
                            "geom_illum_fill": geom_illum_fill,
                            "eta_illum_kohler_pre_bs_diel": eta_illum_kohler_pre_bs,
                            "eta_illum_wafer_pre_filter_diel": eta_illum_wafer_pre_diel,
                            "eta_illum_wafer_post_filter_diel": eta_illum_wafer_post_diel,
                            "prior_eta_illum_pre_filter": float(hw4b["eta_illum_pre_filter"]),
                            "ratio_eta_illum_kohler_vs_prior": eta_illum_kohler_pre_bs / float(hw4b["eta_illum_pre_filter"]),
                            "ratio_eta_illum_wafer_vs_prior": eta_illum_wafer_pre_diel / float(hw4b["eta_illum_pre_filter"]),
                            "return_trans_eff_diel": ret_trans_eff_diel,
                            "return_trans_eff_metal": ret_trans_eff_metal,
                            "prior_return_trans": float(hw4b["return_optics_transmission"]),
                            "ratio_return_diel_vs_prior": ret_trans_eff_diel / float(hw4b["return_optics_transmission"]),
                            "ratio_return_metal_vs_prior": ret_trans_eff_metal / float(hw4b["return_optics_transmission"]),
                            "eta_grating_m1": float(eta_g1_map.get(w, np.nan)),
                            "spec_2mirror_R": float((mirror_reflectance_ag(w) if mirror_coat == "Ag" else mirror_reflectance_al(w)) ** 2),
                        })

    df_flux = pd.DataFrame(flux_rows)
    df_ledger = pd.DataFrame(ledger_rows)
    df_eff = pd.DataFrame(eff_rows)
    df_flux.to_csv(OUT_DIR / "m2_polarization_flux.csv", index=False)
    df_ledger.to_csv(OUT_DIR / "m2_interface_ledger.csv", index=False)

    # Run full 3D Optiland grating spectrometer audit (nominal NA_slit=0.04 + sensitivity NA_slit=0.08)
    spec_res = run_spectrometer_audit(na_slit=0.04, n_rays=2048)
    spec_hi_na = run_spectrometer_audit(na_slit=0.08, n_rays=1024)
    slit_direct_ar = spec_res["slit_coupling_analysis"]["direct_200um_core_with_ar_fiber"]
    slit_anam_ar = spec_res["slit_coupling_analysis"]["anamorphic_or_50um_with_ar_fiber"]
    prior_slit = spec_res["slit_coupling_analysis"]["prior_assumed_slit_coupling"]

    # Augment efficiency comparison table with slit/grating total coupling & exact deviation multiples
    df_eff["slit_coupling_direct_200um_ar"] = slit_direct_ar
    df_eff["slit_coupling_anamorphic_50um_ar"] = slit_anam_ar
    df_eff["prior_slit_coupling"] = prior_slit
    df_eff["ratio_slit_direct_vs_prior"] = slit_direct_ar / prior_slit
    df_eff["ratio_slit_anamorphic_vs_prior"] = slit_anam_ar / prior_slit
    df_eff["spec_total_direct_diel"] = slit_direct_ar * df_eff["spec_2mirror_R"] * df_eff["eta_grating_m1"]
    df_eff["spec_total_prior"] = prior_slit * df_eff["eta_grating_m1"]
    df_eff["end_to_end_ratio_direct_vs_prior_wafer_ref"] = (
        df_eff["ratio_eta_illum_wafer_vs_prior"]
        * df_eff["ratio_return_diel_vs_prior"]
        * df_eff["ratio_slit_direct_vs_prior"]
        * df_eff["spec_2mirror_R"]
    )
    df_eff["end_to_end_ratio_direct_vs_prior_kohler_ref"] = (
        df_eff["ratio_eta_illum_kohler_vs_prior"]
        * df_eff["ratio_return_diel_vs_prior"]
        * df_eff["ratio_slit_direct_vs_prior"]
        * df_eff["spec_2mirror_R"]
    )
    df_eff.to_csv(OUT_DIR / "m2_efficiency_vs_prior.csv", index=False)

    pd.DataFrame(spec_res["channel_table"]).to_csv(OUT_DIR / "m2_spectrometer_channels.csv", index=False)
    pd.DataFrame(spec_res["second_order_overlap"]).to_csv(OUT_DIR / "m2_spectrometer_second_order.csv", index=False)
    write_json(OUT_DIR / "m2_spectrometer_summary.json", {
        "nominal_na004": spec_res,
        "high_na008_sensitivity_max_fwhm_nm": float(max(r["fwhm_nm"] for r in spec_hi_na["channel_table"])),
        "high_na008_sensitivity_max_spatial_xt": float(max(r["max_adj_spatial_crosstalk"] for r in spec_hi_na["channel_table"])),
    })

    # Run Backend 2 8-line CW laser combiner frontend comparison (FS vs F1)
    comb_res = run_laser_combiner_audit(n_mc=200, seed=20261225)
    pd.DataFrame(comb_res["summary"]).to_csv(OUT_DIR / "m2_laser_combiner_summary.csv", index=False)
    pd.DataFrame(comb_res["per_line"]).to_csv(OUT_DIR / "m2_laser_combiner_per_line.csv", index=False)
    write_json(OUT_DIR / "m2_laser_combiner_audit.json", comb_res)

    eff_ag_nom = df_eff[(df_eff["NA"] == NA_NOMINAL) & (df_eff["mirror_coat"] == "Ag")]
    spec_df = pd.DataFrame(spec_res["channel_table"])
    so_df = pd.DataFrame(spec_res["second_order_overlap"])

    m2_summary = {
        "max_pol_orth_trans_err": float(max_pol_err),
        "max_ledger_remult_rel_err": float(max_ledger_rel_err),
        "pol_and_ledger_passed_lt_1e12": bool(max_pol_err < 1e-12 and max_ledger_rel_err < 1e-12),
        "min_pol_overlap_all": float(df_flux["pol_overlap"].min()),
        "eta_illum_kohler_pre_bs_ag_range": [float(eff_ag_nom["eta_illum_kohler_pre_bs_diel"].min()), float(eff_ag_nom["eta_illum_kohler_pre_bs_diel"].max())],
        "eta_illum_wafer_pre_flt_ag_range": [float(eff_ag_nom["eta_illum_wafer_pre_filter_diel"].min()), float(eff_ag_nom["eta_illum_wafer_pre_filter_diel"].max())],
        "ratio_eta_illum_kohler_vs_0p141_mean": float(eff_ag_nom["ratio_eta_illum_kohler_vs_prior"].mean()),
        "ratio_eta_illum_wafer_vs_0p141_mean": float(eff_ag_nom["ratio_eta_illum_wafer_vs_prior"].mean()),
        "return_trans_diel_ag_range": [float(eff_ag_nom["return_trans_eff_diel"].min()), float(eff_ag_nom["return_trans_eff_diel"].max())],
        "ratio_return_diel_vs_0p306_mean": float(eff_ag_nom["ratio_return_diel_vs_prior"].mean()),
        "ratio_return_metal_vs_0p306_mean": float(eff_ag_nom["ratio_return_metal_vs_prior"].mean()),
        "slit_coupling_direct_200um_ar": float(slit_direct_ar),
        "ratio_slit_direct_vs_0p35": float(slit_direct_ar / prior_slit),
        "slit_coupling_anamorphic_50um_ar": float(slit_anam_ar),
        "ratio_slit_anamorphic_vs_0p35": float(slit_anam_ar / prior_slit),
        "grating_unit_test_err": float(spec_res["grating_unit_test_max_err"]),
        "spec_fwhm_nm_min": float(spec_df["fwhm_nm"].min()),
        "spec_fwhm_nm_max": float(spec_df["fwhm_nm"].max()),
        "spec_max_smile_um": float(spec_df["smile_um"].abs().max()),
        "spec_max_keystone_um": float(spec_df["keystone_um"].abs().max()),
        "spec_max_adj_spatial_xt": float(spec_df["max_adj_spatial_crosstalk"].max()),
        "second_order_raw_max_ratio_890_898": float(so_df[so_df["lambda_m1_nm"] >= 890.0]["raw_power_ratio_blaze"].max()),
        "second_order_lp550_max_ratio_890_898": float(so_df[so_df["lambda_m1_nm"] >= 890.0]["lp550_suppressed_ratio_blaze"].max()),
        "laser_combiner_medium_FS_pupil_p95_mm": float([r for r in comb_res["summary"] if r["tier"] == "medium" and r["frontend"] == "FS"][0]["pupil_decenter_p95_mm"]),
        "laser_combiner_medium_F1_pupil_p95_mm": float([r for r in comb_res["summary"] if r["tier"] == "medium" and r["frontend"] == "F1"][0]["pupil_decenter_p95_mm"]),
    }
    print("[M2] Done:", m2_summary, flush=True)
    return m2_summary


# ===========================================================================
# M3: Full-Solid 3D Convex-Hull Mechanical Clearance & Collision Audit
# ===========================================================================

def _audit_mechanical_case(variant: str, backend: str) -> dict:
    """Compute exact 3D convex-hull clearance bounds (tol <= 2e-6 mm) for all solids & beams.

    backend:
      - 'fiber_b1': Backend 1 (5-core fiber bundle ferrule & spectrometer coupling mount at OAP5 focus h)
      - 'pd_c24':   Backend 2 (Revised-fold 24x all-reflective relay R1/R2 -> 5x TO-18 Si PD)
    """
    vp = variant_params(variant)
    g = illum_geometry(variant)
    m = 1 if backend == "fiber_b1" else 24
    p, q, h, a, c, l = layout_cube(m, variant)

    inc = ["EQ99X", "OAP1", "FS", "LP405", "OAP2", "AS", "M_illum", "OAP3"]
    centers = {k: g["p_" + k.lower()].copy() for k in inc}
    comp_center_x = 53.0 - abs(vp["comp_rf_unfolded_z"]) + 1.5  # front + half thickness (1.5 mm) along -X
    centers.update({
        "BS": C_BS.copy(),
        "RF": -1.5 * Z,
        "CompRF": C_BS - comp_center_x * X,
        "Ref": C_BS - 53.0 * X,
        "OAP4": p.copy(),
        "OAP5": q.copy(),
    })
    if backend == "fiber_b1":
        centers["FiberMount"] = h.copy()
    else:
        centers.update({"Mask": h.copy(), "R1": a.copy(), "R2": c.copy(), "PD": l.copy()})

    faces: dict[str, object] = {}
    mounts: dict[str, object] = {}
    glass: dict[str, object] = {}
    beams: dict[tuple[str, str], Capsule] = {}

    oap_specs = {
        "OAP1": (g["d_in1"], g["d_out1"], 25.4, 0),
        "OAP2": (g["d_in2"], g["d_out2"], 406.4, 1),
        "OAP3": (g["d_in3"], g["d_out3"], 101.6, 0),
        "OAP4": (X, U_RELAY, 152.4, 0),
        "OAP5": (U_RELAY, -Y, 152.4, 1),
        "R1": (-Y, J_B2, 25.4, 0),
        "R2": (J_B2, -Y, m * 25.4, 1),
    }

    for k, o in centers.items():
        ax = {
            "BS": N_DIAG,
            "Ref": -X,
            "CompRF": -X,
            "OAP1": g["d_in1"],
            "OAP2": g["d_in2"],
            "AS": g["d_out2"],
            "FS": g["d_out1"],
            "LP405": g["d_out1"],
            "M_illum": g["n_m_illum"],
            "Mask": -Y,
            "FiberMount": -Y,
            "PD": -Y,
        }.get(k, Z)

        if k == "BS":
            glass[k] = Box(o, np.eye(3), np.full(3, 12.7))
            mounts[k] = Box(o, np.eye(3), np.full(3, 20.0))
            continue

        if k in oap_specs:
            incoming, outgoing, f, mode = oap_specs[k]
            big = k == "OAP2"
            r = 25.4 if big else (9.0 if k in ("R1", "R2") else 12.7)
            gd = op.oap45_geometry(o, incoming, outgoing, f, ["focus_to_collimated", "collimated_to_focus"][mode])
            ax_o = (incoming - outgoing) / np.linalg.norm(incoming - outgoing)
            args = (o, gd["B"], gd["f_p"], gd["x_patch"], r, ax_o)
            glass[k] = OAP(*args, 12.0 if big else 8.0)
            faces[k] = OAP(*args)
            mounts[k] = Cylinder(o, ax_o, 38.0 if big else 22.0, 29.0 if big else 24.0, -1.0)
            continue

        if k == "EQ99X":
            glass[k] = Cylinder(o, -g["d_in1"], 2.0, 3.0)
            mounts[k] = Cylinder(o, -g["d_in1"], 18.0, 60.0)
            continue

        if k in ("FS", "AS"):
            glass[k] = Cylinder(o, ax, 5.0, 2.0)
            mounts[k] = Cylinder(o, ax, 15.0, 5.0, -5.0)
            continue

        if k == "LP405":
            # 25.4 mm diameter, 2.0 mm thick FS7980 405 nm/OD5 filter in Ø40 mm lens tube mount
            glass[k] = Cylinder(o, ax, 12.7, vp["lp405_thick_mm"], 0.0)
            mounts[k] = Cylinder(o, ax, 20.0, 6.0, -4.0)
            continue

        if k == "Mask":
            glass[k] = Cylinder(o, ax, 5.0, 2.0)
            mounts[k] = Cylinder(o, ax, vp["mask_mount_r"], vp["mask_mount_half_t"], -vp["mask_mount_half_t"])
            continue

        if k == "FiberMount":
            # 5-core fiber bundle Ø12.7 mm stainless ferrule (starts at focal plane h, extends along -Y)
            # plus Ø30 mm precision 5-axis fiber coupler barrel behind h + right-angle -Z fiber pigtail boot
            glass[k] = Cylinder(o, ax, 6.35, 12.0, 0.0)
            mounts[k] = Cylinder(o, ax, 15.0, 28.0, 0.0)
            # Right-angle strain-relief boot exiting toward -Z (away from wafer & PZT cable) at y = h_y - 40 mm (4 mm clear of FiberMount)
            mounts["FiberBoot"] = Cylinder(o + 40.0 * ax, -Z, 8.0, 35.0, 0.0)
            continue

        if k == "M_illum":
            glass[k] = Cylinder(o, -ax, 12.7, 6.0)
            mounts[k] = Cylinder(o, -ax, 22.0, 24.0, -1.0)
            continue

        if k == "RF":
            glass[k] = Cylinder(o, Z, 15.0, 1.5, -1.5)
            continue

        if k == "CompRF":
            glass[k] = Cylinder(o, ax, 12.7, 1.5, -1.5)
            mounts[k] = Cylinder(o, ax, 22.0, 12.5, -12.5)
            continue

        if k == "Ref":
            # Reference mirror + ±10 um PZT closed-loop sweep envelope (+0.01 mm each side)
            glass[k] = Cylinder(o, ax, 12.7, 6.01, -0.01)
            mounts[k] = Cylinder(o, ax, 22.0, 25.01, -0.01)
            continue

        if k == "PD":
            glass[k] = Cylinder(o, ax, 9.0, 1.5, -1.5)
            mounts[k] = Box(o + ax * 12.5, np.eye(3), np.array([18.0, 12.5, 18.0]))
            mounts["leads"] = Box(o + ax * vp["pd_leads_offset"], np.eye(3), np.array([18.0, 15.0, 18.0]))
            continue

    # Closed-loop PZT stage (with ±10 um sweep included in 15.01 mm half-size) + strain-relief cable box
    mounts["PZT"] = Box(C_BS - vp["pzt_x_offset"] * X, np.eye(3), np.array([15.01, 20.0, 20.0]))
    mounts["cable"] = Box(C_BS - vp["cable_x_offset"] * X, np.eye(3), np.array([15.0, 15.0, 15.0]))

    if backend == "fiber_b1":
        paths = [
            inc + ["BS", "RF"],
            ["BS", "CompRF", "Ref"],
            ["BS", "OAP4", "OAP5", "FiberMount"],
        ]
    else:
        paths = [
            inc + ["BS", "RF"],
            ["BS", "CompRF", "Ref"],
            ["BS", "OAP4", "OAP5", "Mask", "R1", "R2", "PD"],
        ]

    # Conservative physical beam envelope radii (mm) covering full 405-905 nm NA=0.015 ray bundles
    radii = {
        "EQ99X": 2.0,
        "OAP1": 3.5,
        "FS": 2.1,
        "LP405": 4.0,
        "OAP2": 10.5,
        "AS": 2.0,
        "M_illum": 4.0,
        "OAP3": 4.5,
        "BS": 15.0,
        "RF": 2.0,
        "CompRF": 2.0,
        "Ref": 2.0,
        "OAP4": 6.0,
        "OAP5": 6.0,
        "FiberMount": 0.6,
        "Mask": 0.6,
        "R1": 2.0,
        "R2": 5.0,
        "PD": 10.0,
    }
    for path in paths:
        for u_n, v_n in zip(path, path[1:]):
            beams[(u_n, v_n)] = Capsule(centers[u_n], centers[v_n], radii[u_n], radii[v_n])

    def _run_pairs(pair_iter):
        recs = []
        for i_name, j_name, obj_a, obj_b in pair_iter:
            try:
                lo, hi = clearance(obj_a, obj_b, tolerance=2e-6)
            except ArithmeticError:
                lo, hi = -1.0, -1.0
            recs.append([float(lo), float(hi), i_name, j_name])
        return sorted(recs, key=lambda r: r[0])

    # Category 0: non-co-terminal beam-to-beam
    cat0 = _run_pairs((i, j, beams[i], beams[j]) for i, j in combinations(beams, 2) if set(i).isdisjoint(j))
    # Category 1: solid-to-solid (all mounts + RF + all glass-mount & glass-glass non-self pairs)
    solid = {**mounts, "RF": glass["RF"]}
    cat1 = _run_pairs((i, j, solid[i], solid[j]) for i, j in combinations(solid, 2))
    cat1 += _run_pairs((i, j, u, v) for i, u in glass.items() for j, v in mounts.items() if i != j)
    cat1 += _run_pairs((i, j, glass[i], glass[j]) for i, j in combinations(glass, 2))
    cat1 = sorted(cat1, key=lambda r: r[0])
    # Category 2: glass-to-beam (non-incident)
    cat2 = _run_pairs((i, j, u, v) for i, u in glass.items() for j, v in beams.items() if i not in j)
    # Category 3: mount-to-beam (non-incident)
    cat3 = _run_pairs((i, j, u, v) for i, u in mounts.items() for j, v in beams.items() if i not in j)
    # Category 4: TO-18 cans (Ø5.4 mm -> radius 2.7 mm) at 24x B2 plane
    if backend == "pd_c24":
        cans = [Cylinder(l + m * (G_B2 @ q_pt), -Y, 2.7, 6.0) for q_pt in Q]
        cat4 = _run_pairs((f"TO18_{i}", f"TO18_{j}", cans[i], cans[j]) for i, j in combinations(range(5), 2))
    else:
        cat4 = []

    # Wafer air-side Z height gates: optical faces (excluding RF window [-3,0]) Z <= -15 mm; all mounts Z <= -3 mm
    z_glass_non_rf = {k: float(v.support(Z)[2]) for k, v in {**glass, **faces}.items() if k != "RF"}
    z_mounts = {k: float(v.support(Z)[2]) for k, v in mounts.items()}
    max_z_glass_non_rf = max(z_glass_non_rf.values())
    max_z_mount = max(z_mounts.values())

    # 2D projection outlines for Figure 1 plotting (X-Y and X-Z)
    shapes = {}
    angles = np.arange(72) * np.pi / 36.0
    for k, v in solid.items():
        shapes[k] = {
            "xy": [v.support(np.cos(t) * X + np.sin(t) * Y)[:2].tolist() for t in angles],
            "xz": [[float(v.support(np.cos(t) * X + np.sin(t) * Z)[0]), float(v.support(np.cos(t) * X + np.sin(t) * Z)[2])] for t in angles],
        }

    return {
        "variant": variant,
        "backend": backend,
        "M": m,
        "centers": {k: v.tolist() for k, v in centers.items()},
        "paths": paths,
        "radii": radii,
        "min_clearances_mm": {
            "cat0_beam_beam": cat0[0][0],
            "cat1_solid_solid": cat1[0][0],
            "cat2_glass_beam": cat2[0][0],
            "cat3_mount_beam": cat3[0][0],
            "cat4_to18_can_can": cat4[0][0] if cat4 else None,
        },
        "top10": {
            "cat0_beam_beam": cat0[:10],
            "cat1_solid_solid": cat1[:10],
            "cat2_glass_beam": cat2[:10],
            "cat3_mount_beam": cat3[:10],
            "cat4_to18_can_can": cat4[:10],
        },
        "z_gates": {
            "max_z_optical_non_rf_mm": max_z_glass_non_rf,
            "pass_optical_le_minus15mm": bool(max_z_glass_non_rf <= -15.0),
            "max_z_mount_mm": max_z_mount,
            "pass_mount_le_minus3mm": bool(max_z_mount <= -3.0),
            "z_optical_by_node": z_glass_non_rf,
            "z_mount_by_node": z_mounts,
        },
        "shapes": shapes,
    }


def run_m3() -> dict:
    print("[M3] Running full-solid 3D convex-hull mechanical clearance audit (v5_ctrl vs opt_v1)...", flush=True)
    cases = [
        _audit_mechanical_case("v5_ctrl", "pd_c24"),
        _audit_mechanical_case("opt_v1", "fiber_b1"),
        _audit_mechanical_case("opt_v1", "pd_c24"),
    ]
    write_json(OUT_DIR / "m3_clearance_audit.json", cases)

    top_rows = []
    for case in cases:
        for cat_idx, (cat_key, recs) in enumerate(case["top10"].items()):
            for rank, rec in enumerate(recs, start=1):
                top_rows.append({
                    "variant": case["variant"],
                    "backend": case["backend"],
                    "category_id": cat_idx,
                    "category": cat_key,
                    "rank": rank,
                    "lower_mm": rec[0],
                    "upper_mm": rec[1],
                    "gap_bound_err_mm": rec[1] - rec[0],
                    "first": str(rec[2]),
                    "second": str(rec[3]),
                })
    pd.DataFrame(top_rows).to_csv(OUT_DIR / "m3_clearance_top10.csv", index=False)

    summary = {}
    for c in cases:
        tag = f"{c['variant']}_{c['backend']}"
        summary[tag] = {
            **c["min_clearances_mm"],
            "max_z_optical_non_rf_mm": c["z_gates"]["max_z_optical_non_rf_mm"],
            "pass_optical_le_minus15mm": c["z_gates"]["pass_optical_le_minus15mm"],
            "max_z_mount_mm": c["z_gates"]["max_z_mount_mm"],
            "pass_mount_le_minus3mm": c["z_gates"]["pass_mount_le_minus3mm"],
            "pass_all_4cats_ge_2mm": bool(
                min(
                    c["min_clearances_mm"]["cat0_beam_beam"],
                    c["min_clearances_mm"]["cat1_solid_solid"],
                    c["min_clearances_mm"]["cat2_glass_beam"],
                    c["min_clearances_mm"]["cat3_mount_beam"],
                ) >= 2.0
            ),
        }
    print("[M3] Done:", summary, flush=True)
    return summary


if __name__ == "__main__":
    m1 = run_m1()
    m2 = run_m2()
    m3 = run_m3()
    write_json(OUT_DIR / "m1_m2_m3_summary.json", {"M1": m1, "M2": m2, "M3": m3})
    print("ALL M1-M3 COMPLETED SUCCESSFULLY")
