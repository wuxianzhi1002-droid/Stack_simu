"""M4, M5, and M6 L2 Verification Suite for 405-905 nm Optiland 0.6.1 3D Model (v1).

Executes:
  - M4: Three-tier (wide/medium/tight) 100-trial 6-DOF 3D assembly tolerance MC + P95 pose extraction +
        2D diffraction convolution convergence (512x512 vs 1024x1024) at 406/659/898/905 nm for both backends.
  - M5: Full-band explicit direct & two-pass ghost tracing (BS, RF, CompRF 0 deg vs 1 deg wedge,
        Fiber 0 deg vs 8 deg APC, B2 PD window) under 0.5% BBAR; 405-905 nm dual-window differential
        temperature redline (0.02/0.04/0.15/0.50 K + exact threshold vs v5 250-600 nm 0.04 K);
        PZT stepping tip-tilt (0/2/5/10 urad) under 6-step grating and 4-step laser demodulation.
  - M6: Standardized Layer-1 optical transfer contract (.npz + .json) export + Optiland 0.6.1
        CPU NumPy vs PyTorch/CUDA detection and lightweight ray-tracing timing benchmark.
"""
from __future__ import annotations

from runtime_lock import bootstrap

bootstrap()

import platform
import time
import numpy as np
import pandas as pd
from scipy.signal import fftconvolve
from scipy.special import j1

import optiland.backend as opt_be

from config_and_base import (
    CTE_FS7980_PER_K,
    K8_LASER,
    K10_GRATING,
    NA_LIST,
    NA_MARGIN,
    NA_NOMINAL,
    OUT_DIR,
    ROI_RADIUS_MM,
    V5_OUT_DIR,
    W18,
    cb,
    dn_dt_fs7980_ppm_per_k,
    load_filter_405nm,
    load_hardware_4b,
    n_fs7980,
    read_json,
    write_json,
)
from host_optiland_3d import (
    C_BS,
    E_B1,
    G_B2,
    N_DIAG,
    POL_MODES,
    Q,
    X,
    Y,
    Z,
    ZERO_ERR,
    PhysicalBeam,
    layout_cube,
    roi_transfer_matrix,
    unfolded_arm,
    unfolded_detect,
    unfolded_launch,
    unfolded_relay,
    unfolded_screen,
)


# ===========================================================================
# M4: Three-Tier 100-Trial MC + 2D Diffraction Convolution (512 vs 1024)
# ===========================================================================

TOLERANCE_TIERS = {
    "wide": {"trans_um": 50.0, "rot_deg": 0.020},
    "medium": {"trans_um": 15.0, "rot_deg": 0.005},
    "tight": {"trans_um": 5.0, "rot_deg": 0.001},
}

DIFF_WAVES = (406.0, 659.0, 898.0, 905.0)
DIFF_RAD = {1: ROI_RADIUS_MM, 24: 2.5 / 24.0}


def _diffraction_kernel(wave_nm: float, na: float, m: int, n_grid: int, b1_gap_mm: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """2D circular-pupil diffraction PSF on a [-1, +1] mm object-space window."""
    dx = 2.0 / n_grid
    axis = (np.arange(n_grid) - n_grid // 2) * dx
    f = np.fft.fftfreq(n_grid, dx)
    f2 = f[:, None] ** 2 + f[None, :] ** 2
    lam_mm = wave_nm * 1e-6
    f_cut2 = (na / lam_mm) ** 2
    inside = f2 <= f_cut2
    if m == 1 and b1_gap_mm > 0.0:
        ang = np.sqrt(np.maximum((1.0 / lam_mm) ** 2 - f2, 0.0))
        phase = np.exp(2j * np.pi * (ang - 1.0 / lam_mm) * b1_gap_mm)
    else:
        phase = 1.0
    pupil = inside.astype(complex) * phase
    psf = np.abs(np.fft.fftshift(np.fft.fft2(pupil))) ** 2
    psf = psf / float(psf.sum())
    return axis, psf


def _convolve_5roi(
    pts_xy: np.ndarray,
    ok_mask: np.ndarray,
    n_per_roi: int,
    wave_nm: float,
    na: float,
    m: int,
    n_grid: int,
    b1_gap_mm: float = 0.0,
) -> np.ndarray:
    """Return 5x5 diffracted power transfer matrix [source_roi, detector_roi]."""
    axis, psf = _diffraction_kernel(wave_nm, na, m, n_grid, b1_gap_mm=b1_gap_mm)
    dx = 2.0 / n_grid
    edges = np.r_[axis, 1.0 + dx] - 0.5 * dx
    rad = DIFF_RAD[m]
    masks = [((axis[:, None] - q[0]) ** 2 + (axis[None, :] - q[1]) ** 2) <= (rad ** 2) for q in Q]
    roi_ids = np.arange(len(ok_mask)) // n_per_roi
    mat = np.zeros((5, 5), dtype=float)
    for z_idx in range(5):
        sub = pts_xy[(roi_ids == z_idx) & ok_mask]
        hist, _, _ = np.histogram2d(sub[:, 0], sub[:, 1], bins=[edges, edges])
        hist /= float(n_per_roi)
        conv = fftconvolve(hist, psf, mode="full")[n_grid // 2 : n_grid + n_grid // 2, n_grid // 2 : n_grid + n_grid // 2]
        for j in range(5):
            mat[z_idx, j] = max(0.0, float(conv[masks[j]].sum()))
    return mat


def run_m4() -> dict:
    print("[M4] Running 3-tier x 100-trial 6-DOF tolerance MC and 512/1024 2D diffraction convolution...", flush=True)
    rng = np.random.default_rng(20261225)
    # 100 random normalized 6-DOF unit poses in [-1, 1] for [OAP4, OAP5, R1, R2]
    unit_poses = rng.uniform(-1.0, 1.0, size=(100, 4, 6))

    mc_rows = []
    p95_poses = {}
    diff_rows = []
    diff_matrices = {}

    for na in NA_LIST:
        for w in DIFF_WAVES:
            # 1) 100-trial geometric MC across all 3 tiers (512 rays/ROI for fast, accurate centroid bias ranking)
            src_mc, x_mc = unfolded_launch(w, na, 512, point=False, seed=20261225)
            arm_mc = unfolded_arm(src_mc, ref=False, variant="opt_v1")

            # High-density bundle (8192 rays/ROI) for exact 2D diffraction convolution at nominal + P95 poses
            src_hi, _ = unfolded_launch(w, na, 8192, point=False, seed=20261225 + 8192)
            arm_a_hi = unfolded_arm(src_hi, ref=False, variant="opt_v1")
            arm_b_hi = unfolded_arm(src_hi, ref=True, variant="opt_v1")

            for tier_name, spec in TOLERANCE_TIERS.items():
                scale = np.array([spec["trans_um"]] * 3 + [spec["rot_deg"]] * 3, dtype=float)
                rank_by_m = {1: [], 24: []}
                for idx_t in range(100):
                    err = unit_poses[idx_t] * scale
                    b1 = arm_mc.copy()
                    unfolded_relay(b1, m=1, variant="opt_v1", err=err)
                    h_xy = unfolded_screen(b1, m=1, variant="opt_v1")
                    through_h = (np.linalg.norm(h_xy[:, None] - Q, axis=2) <= ROI_RADIUS_MM).any(axis=1)
                    for m in (1, 24):
                        v_xy, ok = (h_xy, b1.alive) if m == 1 else unfolded_detect(b1, m=m, variant="opt_v1", err=err)
                        ok_eff = ok & (through_h if m == 24 else True)
                        bias_um = float(np.linalg.norm((v_xy - x_mc).reshape(5, -1, 2).mean(axis=1), axis=1).max() * 1000.0)
                        jmat = roi_transfer_matrix(v_xy, ok_eff, DIFF_RAD[m])
                        min_self = float(np.diag(jmat).min())
                        max_xt = float((jmat - np.diag(np.diag(jmat))).max())
                        mc_rows.append({
                            "wavelength_nm": float(w),
                            "NA": float(na),
                            "M": int(m),
                            "tier": tier_name,
                            "trial": int(idx_t),
                            "max_centroid_bias_um": bias_um,
                            "geom_min_self": min_self,
                            "geom_max_xt": max_xt,
                        })
                        rank_by_m[m].append((bias_um, idx_t, err))

                # Extract P95 pose (95th sorted index -> index 94) for each backend M
                for m in (1, 24):
                    sorted_list = sorted(rank_by_m[m], key=lambda item: item[0])
                    p95_bias, p95_idx, p95_err = sorted_list[94]
                    p50_bias = sorted_list[49][0]
                    tag = f"NA{na:.4f}_w{w:.0f}_M{m}_{tier_name}"
                    p95_poses[tag] = {
                        "wavelength_nm": float(w),
                        "NA": float(na),
                        "M": int(m),
                        "tier": tier_name,
                        "trial_idx": int(p95_idx),
                        "p50_bias_um": float(p50_bias),
                        "p95_bias_um": float(p95_bias),
                        "pose": p95_err.tolist(),
                    }

                    # Run 2D diffraction convolution on 512x512 and 1024x1024 grids
                    eval_cases = [(f"P95_{tier_name}", p95_err)]
                    if tier_name == "tight":
                        eval_cases.insert(0, ("nominal", ZERO_ERR))
                    for case_label, err_eval in eval_cases:
                        # Trace both Arm A and Arm B and assert exact coincidence
                        ba = arm_a_hi.copy()
                        bb = arm_b_hi.copy()
                        unfolded_relay(ba, m=1, variant="opt_v1", err=err_eval)
                        unfolded_relay(bb, m=1, variant="opt_v1", err=err_eval)
                        ha = unfolded_screen(ba, m=1, variant="opt_v1")
                        hb = unfolded_screen(bb, m=1, variant="opt_v1")
                        if m == 1:
                            va, oka = ha, ba.alive
                            vb, okb = hb, bb.alive
                            ok_joint = oka & okb
                        else:
                            va, oka = unfolded_detect(ba, m=24, variant="opt_v1", err=err_eval)
                            vb, okb = unfolded_detect(bb, m=24, variant="opt_v1", err=err_eval)
                            th_a = (np.linalg.norm(ha[:, None] - Q, axis=2) <= ROI_RADIUS_MM).any(axis=1)
                            th_b = (np.linalg.norm(hb[:, None] - Q, axis=2) <= ROI_RADIUS_MM).any(axis=1)
                            ok_joint = oka & okb & th_a & th_b
                        np.testing.assert_allclose(va[ok_joint], vb[ok_joint], atol=1e-10)

                        for n_grid in (512, 1024):
                            mat = _convolve_5roi(va, ok_joint, 8192, w, na, m, n_grid, b1_gap_mm=0.0)
                            if n_grid == 1024:
                                diff_matrices[f"NA{na:.4f}_w{w:.0f}_M{m}_{case_label}"] = mat.tolist()
                            for z_idx in range(5):
                                diff_rows.append({
                                    "wavelength_nm": float(w),
                                    "NA": float(na),
                                    "M": int(m),
                                    "case": case_label,
                                    "grid_n": int(n_grid),
                                    "roi": int(z_idx),
                                    "self_collect": float(mat[z_idx, z_idx]),
                                    "max_adj_xt": float(np.max(np.delete(mat[z_idx], z_idx))),
                                    "c0": float(mat[z_idx, 0]),
                                    "c1": float(mat[z_idx, 1]),
                                    "c2": float(mat[z_idx, 2]),
                                    "c3": float(mat[z_idx, 3]),
                                    "c4": float(mat[z_idx, 4]),
                                })
            print(f"  [M4] finished NA={na:.4f} w={w:.0f} nm", flush=True)

    df_mc = pd.DataFrame(mc_rows)
    joint = {}
    quantiles = {}
    keys = ["NA", "M", "tier"]
    for (na,m,tier,w), block in df_mc.groupby(keys+["wavelength_nm"]):
        quantiles[f"NA{na:.4f}_w{w:.0f}_M{m}_{tier}"] = {
            "self_q05": float(block.geom_min_self.quantile(.05)),
            "crosstalk_q95": float(block.geom_max_xt.quantile(.95)),
            "trial_count": len(block),
        }
    for (na,m,tier), block in df_mc.groupby(keys):
        # A single realization is ranked by its worst centroid offset over the four wavelengths.
        idx = int(block.groupby("trial").max_centroid_bias_um.max().sort_values(kind="stable").index[94])
        spec = TOLERANCE_TIERS[tier]
        err = unit_poses[idx] * ([spec["trans_um"]]*3 + [spec["rot_deg"]]*3)
        matrices = []
        for w in DIFF_WAVES:
            src, _ = unfolded_launch(w,na,8192,point=False,seed=20261225+8192)
            arm = unfolded_arm(src,ref=False,variant="opt_v1")
            unfolded_relay(arm,m=1,variant="opt_v1",err=err)
            xy = unfolded_screen(arm,m=1,variant="opt_v1")
            alive = arm.alive
            if m == 24:
                hit, ok = unfolded_detect(arm,m=24,variant="opt_v1",err=err)
                alive = ok & (np.linalg.norm(xy[:,None]-Q,axis=2)<=ROI_RADIUS_MM).any(axis=1)
                xy = hit
            matrices.append(_convolve_5roi(xy,alive,8192,w,na,m,1024).tolist())
        joint[f"NA{na:.4f}_M{m}_{tier}"] = {
            "trial_idx":idx,"pose":err.tolist(),"wavelengths_nm":DIFF_WAVES,"matrices":matrices,
        }
    write_json(OUT_DIR/"m4_joint_same_pose.json",joint)
    write_json(OUT_DIR/"m4_mc_quantiles.json",quantiles)
    df_diff = pd.DataFrame(diff_rows)
    df_mc.to_csv(OUT_DIR / "m4_tolerance_mc.csv", index=False)
    df_diff.to_csv(OUT_DIR / "m4_diffraction_crosstalk.csv", index=False)
    write_json(OUT_DIR / "m4_p95_poses.json", p95_poses)
    write_json(OUT_DIR / "m4_diffraction_matrices_1024.json", diff_matrices)

    # Check 512 vs 1024 grid convergence
    d512 = df_diff[df_diff["grid_n"] == 512].sort_values(["wavelength_nm", "NA", "M", "case", "roi"]).reset_index(drop=True)
    d1024 = df_diff[df_diff["grid_n"] == 1024].sort_values(["wavelength_nm", "NA", "M", "case", "roi"]).reset_index(drop=True)
    max_grid_diff_self = float(np.max(np.abs(d1024["self_collect"] - d512["self_collect"])))
    max_grid_diff_xt = float(np.max(np.abs(d1024["max_adj_xt"] - d512["max_adj_xt"])))

    summary_table = {}
    for na in NA_LIST:
        for m in (1, 24):
            for case_label in ("nominal", "P95_tight", "P95_medium", "P95_wide"):
                sub = d1024[(d1024["NA"] == na) & (d1024["M"] == m) & (d1024["case"] == case_label)]
                sub905 = sub[sub["wavelength_nm"] == 905.0]
                summary_table[f"NA{na:.4f}_M{m}_{case_label}"] = {
                    "min_self_all4w": float(sub["self_collect"].min()),
                    "max_xt_all4w": float(sub["max_adj_xt"].max()),
                    "min_self_905nm": float(sub905["self_collect"].min()),
                    "max_xt_905nm": float(sub905["max_adj_xt"].max()),
                }

    m4_summary = {
        "n_mc_trials_per_tier": 100,
        "tiers": TOLERANCE_TIERS,
        "wavelengths_nm": list(DIFF_WAVES),
        "max_grid_512_vs_1024_self_diff": max_grid_diff_self,
        "max_grid_512_vs_1024_xt_diff": max_grid_diff_xt,
        "summary_1024": summary_table,
    }
    print("[M4] Done: grid_diff_self=", f"{max_grid_diff_self:.3e}", "grid_diff_xt=", f"{max_grid_diff_xt:.3e}", flush=True)
    return m4_summary


# ===========================================================================
# M5: Explicit Ghosts, Dual-Window Thermal Redline (405-905 nm), PZT Tip-Tilt
# ===========================================================================

def _run_m5_ghosts() -> dict:
    print("[M5.1] Tracing explicit direct and two-pass ghost branches across 405-905 nm...", flush=True)
    rows = []
    ghost_waves = (406.0, 659.0, 898.0, 905.0)
    n_per_roi = 512

    def _finish_and_log(c: PhysicalBeam, w: float, m: int, branch: str, first_arm: int, second_arm: int, angle_deg: float, base_e: np.ndarray):
        if c.b.alive.any():
            c.detector_plane(m)
        geom_cap = float(c.b.alive.mean())
        en = c.energy()
        rel = en / np.maximum(base_e, 1e-30)
        for idx_m, mode_name in enumerate(POL_MODES):
            r_val = float(rel[idx_m])
            rows.append({
                "wavelength_nm": float(w),
                "M": int(m),
                "branch": branch,
                "first_arm": "Ref_B" if first_arm == 1 else "Sample_A",
                "second_arm": "None" if second_arm < 0 else ("Ref_B" if second_arm == 1 else "Sample_A"),
                "angle_or_wedge_deg": float(angle_deg),
                "mode": mode_name,
                "geom_capture": geom_cap,
                "ghost_power_ratio": r_val,
                "coherent_mod_bound": float(2.0 * np.sqrt(max(r_val, 0.0))),
                "max_pol_err": float(c.max_pol_err),
            })

    def _make_direct_branch(src, w, r, path="", tilt_deg=0.0, wedge_deg=0.0):
        c = PhysicalBeam(src.copy(), variant="opt_v1", ghost=True)
        internal = path == "BS_in_back"
        c.port_cube(ref=bool(r), backghost=internal)
        if not internal:
            c.terminal_arm(ref=bool(r), ghost=path, tilt_deg=tilt_deg, wedge_deg=wedge_deg)
        c.combine_cube(ref=bool(r), internal=internal)
        c.train_relay(1)
        c.focal_plane_h(apply_5core_mask=True)
        return c

    for w in ghost_waves:
        src, _ = unfolded_launch(w, NA_MARGIN, n_per_roi, point=False, seed=20261225)
        n_g = n_fs7980(w)
        for r in (0, 1):
            std = _make_direct_branch(src, w, r)
            base_e = {}
            for m in (1, 24):
                det = std.copy()
                det.detector_plane(m)
                base_e[m] = det.energy()
                assert np.min(base_e[m]) > 0.0
                _finish_and_log(std.copy(), w, m, "signal", r, -1, 0.0, base_e[m])

            # 1) Direct ghosts: BS entrance/exit back-reflection, RF front/rear, CompRF 0 deg vs 1 deg wedge
            direct_specs = [
                ("BS_in_back", "BS_in_back", 0.0, 0.0),
                ("RF_front" if r == 0 else "CompRF_front_0deg", "front", 0.0, 0.0),
                ("RF_rear" if r == 0 else "CompRF_rear_0deg", "rear", 0.0, 0.0),
            ]
            if r == 1:
                direct_specs.extend([
                    ("CompRF_front_1deg_wedge", "front", 0.5, 1.0),
                    ("CompRF_rear_1deg_wedge", "rear", 0.5, 1.0),
                    ("CompRF_front_1deg_tilt", "front", 1.0, 0.0),
                    ("CompRF_rear_1deg_tilt", "rear", 1.0, 0.0),
                ])
            for label, path_code, tilt_d, wedge_d in direct_specs:
                b = _make_direct_branch(src, w, r, path=path_code, tilt_deg=tilt_d, wedge_deg=wedge_d)
                for m in (1, 24):
                    _finish_and_log(b.copy(), w, m, label, r, -1, tilt_d + wedge_d, base_e[m])

            # 2) Two-pass BS output face internal reflection back into Arm j and returning
            c_out = PhysicalBeam(src.copy(), variant="opt_v1", ghost=True)
            c_out.port_cube(ref=bool(r))
            c_out.terminal_arm(ref=bool(r))
            c_out.combine_cube(ref=bool(r), output_ghost=True)
            for j in (0, 1):
                b = c_out.copy()
                if j == 1:
                    b.plane("cube_int_T", "BS", C_BS, -N_DIAG, n_g, n_g, "T", 18.0)
                else:
                    b.mirror_at("cube_int_R", "BS", C_BS, N_DIAG, "R", n_g, n_g, 18.0)
                t_dir = -X if j == 1 else Z
                b.plane("cube_int_exit", "BS", C_BS + 12.7 * t_dir, t_dir, n_g, 1.0, "AR", 12.7)
                b.terminal_arm(ref=bool(j))
                b.combine_cube(ref=bool(j))
                b.train_relay(1)
                b.focal_plane_h(apply_5core_mask=True)
                for m in (1, 24):
                    _finish_and_log(b.copy(), w, m, "BS_out_internal", r, j, 0.0, base_e[m])

            # 3) Backend 1 fiber end-face retro-reflection: 0 deg flat vs 4 deg vs 8 deg APC
            for ang_deg in (0.0, 4.0, 8.0):
                retro = std.copy()
                # Step upstream 0.5 mm along -dir so tilted 8 deg APC plane intersects all 5 cores with t > 0
                retro.b.set_pos_dir(retro.b.pos - 0.5 * retro.b.dir, retro.b.dir)
                retro.b.opd -= 0.5
                retro.detector_plane(1, retro_rad=np.deg2rad(ang_deg), retro_kind="fiber_end")
                retro.train_relay(1, reverse=True)
                for j in (0, 1):
                    c = retro.copy()
                    if c.b.alive.any():
                        c.port_cube(ref=bool(j), reverse=True)
                        c.terminal_arm(ref=bool(j))
                        c.combine_cube(ref=bool(j))
                        c.train_relay(1)
                        c.focal_plane_h(apply_5core_mask=True)
                    _finish_and_log(c, w, 1, f"Fiber_end_{ang_deg:.0f}deg", r, j, ang_deg, base_e[1])

            # 4) Backend 2 protective window front & rear retro-reflection (0 deg normal vs 3 deg tilt)
            for ang_deg in (0.0, 3.0):
                # Front surface of B2 protective window
                retro_f = std.copy()
                retro_f.detector_plane(24, retro_rad=np.deg2rad(ang_deg))
                retro_f.train_relay(24, reverse=True)
                retro_f.focal_plane_h(apply_5core_mask=True)
                retro_f.train_relay(1, reverse=True)
                for j in (0, 1):
                    c = retro_f.copy()
                    if c.b.alive.any():
                        c.port_cube(ref=bool(j), reverse=True)
                        c.terminal_arm(ref=bool(j))
                        c.combine_cube(ref=bool(j))
                        c.train_relay(1)
                        c.focal_plane_h(apply_5core_mask=True)
                    _finish_and_log(c, w, 24, f"B2_win_front_{ang_deg:.0f}deg", r, j, ang_deg, base_e[24])

                # Rear surface of B2 protective window (0.5 mm fused silica cover glass)
                retro_r = std.copy()
                retro_r.train_relay(24)
                l_det = layout_cube(24, "opt_v1")[-1]
                d_ax = -Y
                u_n = d_ax * np.cos(np.deg2rad(ang_deg)) + G_B2[:, 0] * np.sin(np.deg2rad(ang_deg))
                p_w = l_det - d_ax
                retro_r.plane("B2_cover_in", "PD", p_w, u_n, 1.0, n_g, "AR", 18.0)
                retro_r.mirror_at("B2_cover_rear_R", "PD", p_w + 0.5 * u_n, u_n, "ghost", n_g, 1.0, 18.0)
                retro_r.plane("B2_cover_out", "PD", p_w, -u_n, n_g, 1.0, "AR", 18.0)
                xy_w = (retro_r.b.pos - p_w) @ G_B2 / 24.0
                retro_r.b.alive &= (np.linalg.norm(xy_w[:, None] - Q, axis=2) <= (2.5 / 24.0)).any(axis=1)
                retro_r.train_relay(24, reverse=True)
                retro_r.focal_plane_h(apply_5core_mask=True)
                retro_r.train_relay(1, reverse=True)
                for j in (0, 1):
                    c = retro_r.copy()
                    if c.b.alive.any():
                        c.port_cube(ref=bool(j), reverse=True)
                        c.terminal_arm(ref=bool(j))
                        c.combine_cube(ref=bool(j))
                        c.train_relay(1)
                        c.focal_plane_h(apply_5core_mask=True)
                    _finish_and_log(c, w, 24, f"B2_win_rear_{ang_deg:.0f}deg", r, j, ang_deg, base_e[24])

    df_ghost = pd.DataFrame(rows)
    df_ghost.to_csv(OUT_DIR / "m5_ghost_branches.csv", index=False)

    ar = df_ghost[(df_ghost["mode"] == "AR005") & (df_ghost["branch"] != "signal")]
    b1_ar = ar[ar["M"] == 1]
    b2_ar = ar[ar["M"] == 24]
    by_branch_b1 = b1_ar.groupby("branch")[["ghost_power_ratio", "coherent_mod_bound"]].max().to_dict("index")
    by_branch_b2 = b2_ar.groupby("branch")[["ghost_power_ratio", "coherent_mod_bound"]].max().to_dict("index")

    return {
        "max_ghost_ar005_b1_all": float(b1_ar["ghost_power_ratio"].max()),
        "max_mod_ar005_b1_all": float(b1_ar["coherent_mod_bound"].max()),
        "max_ghost_ar005_b1_with_8deg_apc": float(b1_ar[~b1_ar["branch"].isin(["Fiber_end_0deg", "Fiber_end_4deg"])]["ghost_power_ratio"].max()),
        "max_ghost_ar005_b2_all": float(b2_ar["ghost_power_ratio"].max()),
        "by_branch_b1_ar005": by_branch_b1,
        "by_branch_b2_ar005": by_branch_b2,
    }


def _run_m5_thermal() -> dict:
    print("[M5.2] Computing 405-905 nm dual-window differential temperature redline vs v5 250-600 nm...", flush=True)
    bundle = cb.load_frozen_bundle()
    p0 = np.r_[bundle["theta_opt"], 0.0]

    # Also load v5 250-600 nm K10 wavelengths for direct apples-to-apples comparison
    v5_jac = read_json(V5_OUT_DIR / "jacobian.json")
    k10_v5 = np.array(v5_jac["K"], dtype=float)

    band_configs = [
        ("K10_4b_406_898nm", K10_GRATING),
        ("K8_5a_413_905nm", K8_LASER),
        ("v5_ctrl_250_600nm", k10_v5),
    ]

    rows = []
    redlines = {}
    vec = lambda y: np.r_[y.real.ravel(), y.imag.ravel()]

    for band_name, K in band_configs:
        model = cb.ComplexCavityModel8P(K, bundle["geometry"])
        f_eval = lambda t: model.evaluate_complex(t, linewidth_fwhm_nm=0.05)

        def _jac(h: float) -> np.ndarray:
            return np.stack([vec(f_eval(p0 + d) - f_eval(p0 - d)) / (2.0 * h) for d in h * np.diag(1.0 / cb.UNIT_TO_REPORT_8P)], axis=1)

        J = _jac(1e-5)
        J_half = _jac(5e-6)
        jac_rel_diff = float(np.linalg.norm(J - J_half) / np.linalg.norm(J))
        jac_rank = int(np.linalg.matrix_rank(J))
        assert jac_rank == 8

        n_k = n_fs7980(K)
        dn_ppm = dn_dt_fs7980_ppm_per_k(K)
        # Double-pass 3.0 mm RF window OPD change per +1 K (in nm/K):
        # 2 * 3.0 mm = 6e6 nm -> * 1e-6 (ppm) = 6.0 nm/K * (dn_ppm + cte_ppm*(n - 1))
        cte_ppm = CTE_FS7980_PER_K * 1e6  # 0.55 ppm/K
        d_opd_per_k_nm = 6.0 * (dn_ppm + cte_ppm * (n_k - 1.0))
        r_per_k_nm = d_opd_per_k_nm - float(np.mean(d_opd_per_k_nm))

        # Linearized 8-parameter estimation per +1 K of RF-window-only heating
        dy_per_k = vec(f_eval(p0) * (-2j * np.pi * r_per_k_nm / K))
        est_per_k = np.linalg.lstsq(J, dy_per_k, rcond=None)[0]
        gap_per_k = float(abs(est_per_k[0]))
        film_per_k = float(np.max(np.abs(est_per_k[3:7])))
        dz_per_k = float(abs(est_per_k[7]))
        # Strict acceptance limits: |gap| <= 1.0 nm, |film_i| <= 0.5 nm
        dt_redline_film = 0.5 / max(film_per_k, 1e-30)
        dt_redline_gap = 1.0 / max(gap_per_k, 1e-30)
        dt_redline = min(dt_redline_film, dt_redline_gap)

        redlines[band_name] = {
            "wavelengths_nm": K.tolist(),
            "jacobian_rank": jac_rank,
            "jacobian_step_rel_diff": jac_rel_diff,
            "disp_residual_max_nm_per_K": float(np.max(np.abs(r_per_k_nm))),
            "disp_residual_std_nm_per_K": float(np.std(r_per_k_nm)),
            "gap_err_nm_per_K": gap_per_k,
            "max_film_err_nm_per_K": film_per_k,
            "extra_dz_nm_per_K": dz_per_k,
            "redline_dT_K_for_0p5nm_film": float(dt_redline_film),
            "redline_dT_K_for_1p0nm_gap": float(dt_redline_gap),
            "redline_dT_K_strict": float(dt_redline),
        }

        for dt_k in (0.02, 0.04, 0.15, 0.50, 1.00):
            d_opd = d_opd_per_k_nm * dt_k
            r_nm = r_per_k_nm * dt_k
            est = est_per_k * dt_k
            rows.append({
                "band": band_name,
                "delta_T_K": float(dt_k),
                "mean_opd_nm": float(np.mean(d_opd)),
                "max_disp_resid_nm": float(np.max(np.abs(r_nm))),
                "std_disp_resid_nm": float(np.std(r_nm)),
                "max_phase_resid_rad": float(np.max(np.abs(2.0 * np.pi * r_nm / K))),
                "gap_err_nm": float(est[0]),
                "max_film_err_nm": float(np.max(np.abs(est[3:7]))),
                "HSQ_err_nm": float(est[3]),
                "PSS_err_nm": float(est[4]),
                "SOC_err_nm": float(est[5]),
                "TiO2_err_nm": float(est[6]),
                "extra_dz_arm_nm": float(est[7]),
                "pass_strict_1nm_0p5nm": bool(abs(est[0]) <= 1.0 and np.max(np.abs(est[3:7])) <= 0.5),
            })

    pd.DataFrame(rows).to_csv(OUT_DIR / "m5_thermal_redline.csv", index=False)
    write_json(OUT_DIR / "m5_thermal_summary.json", redlines)
    return redlines


def _run_m5_pzt_tip_tilt() -> dict:
    print("[M5.3] Computing PZT stepping tip-tilt visibility and demodulated spurious tilt (6-step & 4-step)...", flush=True)
    hw4b = load_hardware_4b()
    opd_steps_6 = np.array(hw4b["opd_steps_nm"], dtype=float)  # [0, 154, 308, 462, 616, 770] nm
    n_per_roi = 512

    vis_rows = []
    demod_rows = []
    step_rows = []

    for na in NA_LIST:
        for w in W18:
            src, _ = unfolded_launch(w, na, n_per_roi, point=False, seed=20261225)
            arm_a = unfolded_arm(src, ref=False, variant="opt_v1")
            unfolded_relay(arm_a, m=1, variant="opt_v1")
            u_a = unfolded_screen(arm_a, m=1, variant="opt_v1")
            keep_a = (np.linalg.norm(u_a - np.repeat(Q, n_per_roi, axis=0), axis=1) <= ROI_RADIUS_MM) & arm_a.alive

            def _eval_step(axis: int, tilt_urad: float, dz_nm: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
                arm_b = unfolded_arm(src, ref=True, variant="opt_v1", dz_mm=dz_nm * 1e-6, tilt_rad=tilt_urad * 1e-6, axis=axis)
                unfolded_relay(arm_b, m=1, variant="opt_v1")
                v_b = unfolded_screen(arm_b, m=1, variant="opt_v1")
                keep_b = (np.linalg.norm(v_b - np.repeat(Q, n_per_roi, axis=0), axis=1) <= ROI_RADIUS_MM) & arm_b.alive
                drift_3d = (v_b - u_a) @ E_B1.T
                ph_nm = (arm_b.opd - arm_a.opd - np.sum(drift_3d * 0.5 * (arm_a.dir + arm_b.dir), axis=1)) * 1e6
                shear_mm = np.linalg.norm(drift_3d, axis=1)
                arg = 2.0 * np.pi * na * (shear_mm * 1e6) / w
                coh_k = np.divide(2.0 * j1(arg), arg, out=np.ones_like(arg), where=arg > 1e-12)
                avg = lambda arr: arr.reshape(5, n_per_roi).mean(axis=1)
                cross = avg(coh_k * np.exp(2j * np.pi * ph_nm / w) * keep_a * keep_b)
                dc = avg(keep_a.astype(float)) + avg(keep_b.astype(float))
                vis = 2.0 * np.abs(cross) / np.maximum(dc, 1e-30)
                intensity = dc + 2.0 * cross.real
                return intensity, vis, avg(shear_mm) * 1000.0, avg(ph_nm)

            def record_step(scheme,axis,peak,step,opd,values):
                _,vis,shear,phase = values
                for roi in range(5):
                    step_rows.append(dict(scheme=scheme,wavelength_nm=w,NA=na,axis="XY"[axis],
                                          peak_tilt_urad=peak,step=step,roi=roi,
                                          nominal_opd_nm=opd,opd_nm=phase[roi],
                                          visibility=vis[roi],shear_um=shear[roi]))

            # Static visibility sweep at dz=0 for tilt = 0, 2, 5, 10 urad
            base_i, base_v, base_sh, base_ph = _eval_step(0, 0.0, 0.0)
            for axis in (0, 1):
                for t_urad in (0.0, 2.0, 5.0, 10.0):
                    if axis == 1 and t_urad == 0.0:
                        continue
                    _, vis_t, sh_um, ph_nm = _eval_step(axis, t_urad, 0.0)
                    beta = np.linalg.lstsq(np.c_[np.ones(5), Q], ph_nm / 2.0, rcond=None)[0]
                    for z_idx in range(5):
                        vis_rows.append({
                            "wavelength_nm": float(w),
                            "NA": float(na),
                            "axis": "X" if axis == 0 else "Y",
                            "tilt_urad": float(t_urad),
                            "roi": int(z_idx),
                            "visibility": float(vis_t[z_idx]),
                            "shear_um": float(sh_um[z_idx]),
                            "opd_nm": float(ph_nm[z_idx]),
                            "static_bx_urad": float(beta[1]),
                            "static_by_urad": float(beta[2]),
                        })

            # Demodulation under linear PZT tip-tilt ramp (peak in 0, 2, 5, 10 urad)
            is_k10 = bool(np.any(np.isclose(w, K10_GRATING)))
            is_k8 = bool(np.any(np.isclose(w, K8_LASER)))

            for axis in (0, 1):
                for peak_urad in (0.0, 2.0, 5.0, 10.0):
                    # 1) Common 6-step grating demodulation (for K10 wavelengths)
                    if is_k10:
                        imgs = np.zeros((6, 5), dtype=float)
                        vis_steps = np.zeros((6, 5), dtype=float)
                        for k_s, opd_s in enumerate(opd_steps_6):
                            dz_s = opd_s / 2.0
                            t_s = peak_urad * (k_s / 5.0)
                            values = _eval_step(axis, t_s, dz_s)
                            imgs[k_s], vis_steps[k_s] = values[:2]
                            record_step("grating_6step",axis,peak_urad,k_s,opd_s,values)
                        phi_k = 2.0 * np.pi * opd_steps_6 / w
                        A_mat = np.column_stack([np.ones(6), np.cos(phi_k), -np.sin(phi_k)])
                        coeff, _, _, _ = np.linalg.lstsq(A_mat, imgs, rcond=None)
                        # I_k = dc + 2*amp*cos(phi_k + delta_phi) = dc + c1*cos(phi_k) - c2*sin(phi_k)
                        # so c1 = 2*amp*cos(delta_phi), c2 = 2*amp*sin(delta_phi)
                        opd_est = np.arctan2(coeff[2], coeff[1]) * w / (2.0 * np.pi)
                        slope = np.linalg.lstsq(np.c_[np.ones(5), Q], opd_est / 2.0, rcond=None)[0]
                        demod_rows.append({
                            "scheme": "grating_6step",
                            "wavelength_nm": float(w),
                            "NA": float(na),
                            "axis": "X" if axis == 0 else "Y",
                            "peak_tilt_urad": float(peak_urad),
                            "min_step_visibility": float(vis_steps.min()),
                            "piston_err_nm": float(slope[0]),
                            "spurious_bx_urad": float(slope[1]),
                            "spurious_by_urad": float(slope[2]),
                            "spurious_tilt_norm_urad": float(np.hypot(slope[1], slope[2])),
                            "spurious_tilt_norm_deg": float(np.rad2deg(np.hypot(slope[1], slope[2]) * 1e-6)),
                        })

                    # 2) Per-line 4-step laser demodulation (for K8 wavelengths)
                    if is_k8:
                        line_idx = int(np.searchsorted(K8_LASER,w))
                        for scheme in ("laser_4step","laser_shared32"):
                            imgs4 = np.zeros((4, 5), dtype=float)
                            vis4 = np.zeros((4, 5), dtype=float)
                            for k_s in range(4):
                                dz_s = w*k_s/8
                                frac = k_s/3 if scheme=="laser_4step" else (4*line_idx+k_s)/31
                                values = _eval_step(axis,peak_urad*frac,dz_s)
                                imgs4[k_s],vis4[k_s] = values[:2]
                                record_step(scheme,axis,peak_urad,k_s,2*dz_s,values)
                            opd_est = np.angle((imgs4[0]-imgs4[2])+1j*(imgs4[3]-imgs4[1]))*w/(2*np.pi)
                            slope = np.linalg.lstsq(np.c_[np.ones(5),Q],opd_est/2,rcond=None)[0]
                            demod_rows.append({
                                "scheme":scheme,"wavelength_nm":w,"NA":na,"axis":"XY"[axis],
                                "peak_tilt_urad":peak_urad,"min_step_visibility":float(vis4.min()),
                                "piston_err_nm":float(slope[0]),"spurious_bx_urad":float(slope[1]),
                                "spurious_by_urad":float(slope[2]),
                                "spurious_tilt_norm_urad":float(np.hypot(slope[1],slope[2])),
                                "spurious_tilt_norm_deg":float(np.rad2deg(np.hypot(slope[1],slope[2])*1.e-6)),
                            })
    pd.DataFrame(step_rows).to_csv(OUT_DIR/"m5_pzt_steps.csv",index=False)

    df_vis = pd.DataFrame(vis_rows)
    df_demod = pd.DataFrame(demod_rows)
    df_vis.to_csv(OUT_DIR / "m5_pzt_tip_tilt_visibility.csv", index=False)
    df_demod.to_csv(OUT_DIR / "m5_pzt_tip_tilt_demod.csv", index=False)

    pzt_summary = {}
    for scheme in ("grating_6step", "laser_4step", "laser_shared32"):
        pzt_summary[scheme] = {}
        for peak in (0.0, 2.0, 5.0, 10.0):
            sub = df_demod[(df_demod["scheme"] == scheme) & (df_demod["peak_tilt_urad"] == peak) & (df_demod["NA"] == NA_NOMINAL)]
            pzt_summary[scheme][f"peak_{peak:.0f}urad"] = {
                "min_visibility": float(sub["min_step_visibility"].min()),
                "max_spurious_tilt_urad": float(sub["spurious_tilt_norm_urad"].max()),
                "max_spurious_tilt_deg": float(sub["spurious_tilt_norm_deg"].max()),
                "max_piston_err_nm": float(sub["piston_err_nm"].abs().max()),
            }
    return pzt_summary


if __name__ == "__main__":
    import sys
    steps = {"M4":run_m4,"M5_ghosts":_run_m5_ghosts,"M5_hsq":_run_m5_thermal,"M5_pzt":_run_m5_pzt_tip_tilt}
    for step in (sys.argv[1:] or steps):
        write_json(OUT_DIR/f"{step.lower()}_summary.json",steps[step]())
