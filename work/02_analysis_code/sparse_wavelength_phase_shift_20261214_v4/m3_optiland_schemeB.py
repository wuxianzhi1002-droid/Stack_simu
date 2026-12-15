"""Module V4-M3: Native Optiland 0.6.1 3D optical-mechanical, diffraction crosstalk, ghost reflection,
and convex-hull clearance verification for Scheme B1 (pinhole + monolithic 5-PD) and
Scheme B2 (folded 16x/24x relay + 5 discrete TO-18/SMD PDs), compared against Scheme B3 (MMF).
"""
from __future__ import annotations

import json
import os
import sys
import time
from itertools import combinations, product
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OPT_V2_CODE = ROOT / "work/02_analysis_code/external_fts_high_throughput_optiland_20261208_v2"
OPT_V2_OUT = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2"
OUT_DIR_V4 = ROOT / "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4"

if str(OPT_V2_CODE) not in sys.path:
    sys.path.insert(0, str(OPT_V2_CODE))

import optiland  # noqa: E402
from optiland.materials import IdealMaterial  # noqa: E402
from optiland.optic import Optic  # noqa: E402
from optiland.physical_apertures import RadialAperture  # noqa: E402
from optiland.rays import RealRays  # noqa: E402

from audit_v1 import segment_closest, unit  # noqa: E402
from geometry_solids import Box, Capsule, Cylinder, OAP, UZ, clearance  # noqa: E402
from mechanical_audit import build_beams, build_components, load_geometry, oap_pass_radius  # noqa: E402
from optiland_primitives import (  # noqa: E402
    COS_45,
    SIN_45,
    RayBundle,
    _to_global,
    _to_local,
    build_orthonormal_frame,
    load_c79_indices,
    oap45_geometry,
    trace_flat_mirror,
    trace_flat_plate,
    trace_oap45,
    trace_plane_aperture,
)
import return_fts_relay_optiland as relay  # noqa: E402

assert optiland.__version__ == "0.6.1", f"Expected Optiland 0.6.1, got {optiland.__version__}"

WAVELENGTHS_4 = (200.0, 300.0, 400.0, 600.0)
GAPS_MM = (0.0, 0.3, 0.5, 1.0, 1.5)
PD_TILTS_DEG = (0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0)


def c79_index_sellmeier(wl_nm: float) -> float:
    """Corning 7980 Sellmeier refractive index matching frozen stage1/fit_seven_v1."""
    u = (wl_nm / 1000.0) ** 2
    terms = ((0.683740494, 0.004603528690), (0.420323613, 0.01339688560), (0.585027480, 64.49327320))
    return float(np.sqrt(1.0 + sum(b * u / (u - c) for b, c in terms)))



def _trace_plane_full(b: RayBundle, center_global: np.ndarray, normal_global: np.ndarray, x_hint: np.ndarray) -> np.ndarray:
    idx_before = np.flatnonzero(b.alive)
    xy_full = np.full((len(b.alive), 2), np.nan, dtype=float)
    if len(idx_before) == 0:
        return xy_full
    pl = trace_plane_aperture(b, center_global, normal_global, radius_mm=None, x_hint=x_hint)
    xy_full[idx_before] = pl["local_xy"]
    return xy_full


def build_base_bundles_at_pdet(
    geom: dict,
    det_centers: np.ndarray,
    c79_map: dict[float, float],
    *,
    na: float = 0.015,
    n_rays: int = 20_000,
    dz_scan_mm: float = 0.0,
) -> dict[float, list[tuple[RayBundle, np.ndarray]]]:
    """Trace Arm A and Arm B from wafer cavity through OAP5 onto p_det 5-pinhole plane."""
    d_out5 = np.array([1.0, 0.0, 0.0])
    p_det = geom["p_oap5"] + relay.EFL5_MM * d_out5
    x_hint = np.cross(np.array([0.0, 0.0, 1.0]), d_out5)
    out: dict[float, list[tuple[RayBundle, np.ndarray]]] = {}

    for wl in WAVELENGTHS_4:
        ng = c79_map.get(round(wl, 6), c79_index_sellmeier(wl))
        roi_list = []
        for idx, (rx, ry) in enumerate(relay.ROI_CENTERS_MM):
            b_in = relay.make_roi_disk_bundle((rx, ry), na, wl, n_rays=n_rays, seed=20261214 + idx)
            bA, infA = relay.trace_arm_branch(b_in, geom, ng, "A_fixed", dz_scan_mm, d_out5)
            # Clip strictly at the 5-pinhole mask (R = 0.100 mm centered at det_centers[idx])
            xy = infA["plane"]["local_xy"]
            in_pin = bA.alive & (((xy[:, 0] - det_centers[idx, 0]) ** 2 + (xy[:, 1] - det_centers[idx, 1]) ** 2) <= 0.100 ** 2)
            b_pin = RayBundle(
                x=bA.x[in_pin].copy(), y=bA.y[in_pin].copy(), z=bA.z[in_pin].copy(),
                L=bA.L[in_pin].copy(), M=bA.M[in_pin].copy(), N=bA.N[in_pin].copy(),
                opd=bA.opd[in_pin].copy(), weight=bA.weight[in_pin].copy(),
                alive=np.ones(int(np.sum(in_pin)), dtype=bool), wavelength_um=bA.wavelength_um,
            )
            roi_list.append((b_pin, infA["plane"]["B"]))
        out[wl] = roi_list
    return out


def run_scheme_b1_geometric_and_ghost(
    geom: dict,
    det_centers: np.ndarray,
    c79_map: dict[float, float],
    base_bundles: dict[float, list[tuple[RayBundle, np.ndarray]]],
) -> dict:
    """Scheme B1 Optiland 3D geometric gap/window crosstalk + PD chip tilt ghost retro-reflection."""
    d_out5 = np.array([1.0, 0.0, 0.0])
    p_det = geom["p_oap5"] + relay.EFL5_MM * d_out5
    x_hint = np.cross(np.array([0.0, 0.0, 1.0]), d_out5)

    # 1) Geometric gap propagation (air gap 0..1.5 mm + optional 0.3/0.5/1.0 mm C79 window)
    geom_rows = []
    for wl in WAVELENGTHS_4:
        ng = c79_map.get(round(wl, 6), c79_index_sellmeier(wl))
        for z_gap in GAPS_MM:
            for d_win in (0.0, 0.5) if z_gap in (0.5, 1.0) else (0.0,):
                if d_win > z_gap:
                    continue
                z_air_rem = z_gap - d_win
                mat_200 = np.zeros((5, 5), dtype=float)
                mat_230 = np.zeros((5, 5), dtype=float)
                max_spot_r_um = 0.0
                for idx, (b_mask, _) in enumerate(base_bundles[wl]):
                    b = b_mask.copy()
                    n_mask = max(int(np.sum(b.alive)), 1)
                    if d_win > 0.0:
                        trace_flat_plate(b, p_det, d_out5, d_win, ng, clear_radius_mm=5.0)
                    p_pd = p_det + z_gap * d_out5
                    xy = _trace_plane_full(b, p_pd, d_out5, x_hint)
                    r_self = np.hypot(xy[b.alive, 0] - det_centers[idx, 0], xy[b.alive, 1] - det_centers[idx, 1])
                    if len(r_self):
                        max_spot_r_um = max(max_spot_r_um, float(np.max(r_self) * 1000.0))
                    for j in range(5):
                        d2 = (xy[:, 0] - det_centers[j, 0]) ** 2 + (xy[:, 1] - det_centers[j, 1]) ** 2
                        mat_200[idx, j] = float(np.sum(b.alive & (d2 <= 0.100 ** 2)) / n_mask)
                        mat_230[idx, j] = float(np.sum(b.alive & (d2 <= 0.115 ** 2)) / n_mask)
                off_200 = mat_200.copy(); np.fill_diagonal(off_200, 0.0)
                off_230 = mat_230.copy(); np.fill_diagonal(off_230, 0.0)
                geom_rows.append({
                    "wave_nm": float(wl),
                    "z_gap_mm": float(z_gap),
                    "d_win_mm": float(d_win),
                    "z_air_mm": float(z_air_rem),
                    "min_self_200um": float(np.min(np.diag(mat_200))),
                    "min_self_230um": float(np.min(np.diag(mat_230))),
                    "max_geom_xt_200um": float(np.max(off_200)),
                    "max_geom_xt_230um": float(np.max(off_230)),
                    "max_spot_radius_um": max_spot_r_um,
                })

    # 2) Parasitic ghost back-reflection off tilted PD chip at 400 nm (and spot blur on PD due to tilt)
    ghost_rows = []
    wl_g = 400.0
    ng_g = c79_map[400.0]
    for z_gap in (0.3, 0.5, 1.0):
        for tilt_deg in PD_TILTS_DEG:
            th_rad = np.deg2rad(tilt_deg)
            # Normal pointing back toward OAP5 (-X, tilted in X-Z plane)
            n_pd_back = np.array([-np.cos(th_rad), 0.0, np.sin(th_rad)])
            p_pd = p_det + z_gap * d_out5
            pinhole_surv = []
            oap5_surv = []
            arm_rt_surv = []
            max_tilt_blur_um = 0.0
            for idx, (b_mask, _) in enumerate(base_bundles[wl_g]):
                b = b_mask.copy()
                n0 = max(int(np.sum(b.alive)), 1)
                # Forward to tilted PD plane
                xy_pd = _trace_plane_full(b, p_pd, n_pd_back, x_hint)
                if np.any(b.alive):
                    c_pd = xy_pd[b.alive].mean(axis=0)
                    r_pd = np.hypot(xy_pd[b.alive, 0] - c_pd[0], xy_pd[b.alive, 1] - c_pd[1])
                    max_tilt_blur_um = max(max_tilt_blur_um, float(np.max(r_pd) * 1000.0))

                # Reflect off tilted PD surface (Optiland flat mirror)
                trace_flat_mirror(b, p_pd, n_pd_back, clear_radius_mm=5.0)
                # Backward to 5-pinhole mask at p_det
                xy_b = _trace_plane_full(b, p_det, -d_out5, x_hint)
                in_any_pin = np.zeros(len(b.alive), dtype=bool)
                for j in range(5):
                    in_any_pin |= ((xy_b[:, 0] - det_centers[j, 0]) ** 2 + (xy_b[:, 1] - det_centers[j, 1]) ** 2) <= 0.100 ** 2
                b.alive &= in_any_pin
                pinhole_surv.append(float(np.sum(b.alive) / n0))

                # Backward through OAP5 (focus_to_collimated: d_in = -d_out5, d_out = -d_to_oap5)
                trace_oap45(b, geom["p_oap5"], -d_out5, -geom["d_to_oap5"], relay.EFL5_MM, relay.R_CA_1IN_MM, "focus_to_collimated")
                oap5_surv.append(float(np.sum(b.alive) / n0))

                # Backward along Arm A: OAP5 -> transmit BS2 (-X to +X) -> Comp -> M_fixed -> Comp -> reflect BS2 (+X) -> OAP4
                trace_flat_plate(b, geom["p_bs2_front"] - relay.THICK_BS2_MM * geom["n_bs2"], geom["n_bs2"], relay.THICK_BS2_MM, ng_g, relay.R_CUT_FTS_MM)
                trace_flat_plate(b, geom["p_comp_front"] - relay.THICK_COMP_MM * geom["n_bs2"], geom["n_bs2"], relay.THICK_COMP_MM, ng_g, relay.R_CUT_FTS_MM)
                trace_flat_mirror(b, geom["p_mfixed"], -geom["u_armA"], relay.R_CUT_FTS_MM)
                trace_flat_plate(b, geom["p_comp_front"], -geom["n_bs2"], relay.THICK_COMP_MM, ng_g, relay.R_CUT_FTS_MM)
                trace_flat_mirror(b, geom["p_bs2_front"], geom["n_bs2"], relay.R_CUT_FTS_MM)
                trace_oap45(b, geom["p_oap4"], -geom["d_col_fts"], -geom["d_in4"], relay.EFL4_MM, relay.R_CA_1IN_MM, "collimated_to_focus")
                arm_rt_surv.append(float(np.sum(b.alive) / n0))

            t_pin = float(np.mean(pinhole_surv))
            t_oap5 = float(np.mean(oap5_surv))
            t_oap4 = float(np.mean(arm_rt_surv))
            # Bare Si UV reflectance ~ 55% (range 40-70%), AR coated ~ 7.5% (range 5-10%)
            # Return through BS2 (0.5x0.5=0.25) & BS1 (0.5) before reaching sample cavity
            ghost_rows.append({
                "z_gap_mm": float(z_gap),
                "pd_tilt_deg": float(tilt_deg),
                "fwd_tilt_max_spot_r_um": max_tilt_blur_um,
                "geom_return_thru_pinhole": t_pin,
                "geom_return_thru_oap5": t_oap5,
                "geom_return_to_oap4": t_oap4,
                "bare_si_55pct_power_thru_oap5": 0.55 * t_oap5,
                "ar_8pct_power_thru_oap5": 0.08 * t_oap5,
                "bare_si_double_pass_cavity_ghost": 0.55 * 0.25 * 0.50 * t_oap4,
                "ar_8pct_double_pass_cavity_ghost": 0.08 * 0.25 * 0.50 * t_oap4,
            })

    return {"geom_gap_records": geom_rows, "ghost_tilt_records": ghost_rows}


def run_scheme_b1_diffraction() -> list[dict]:
    """Exact 2D Angular Spectrum (Fresnel/Helmholtz) pinhole diffraction spillover into adjacent PD."""
    N = 1024
    L_box = 1.600  # mm
    dx = L_box / N
    x = (np.arange(N) - N / 2.0) * dx
    X, Y = np.meshgrid(x, x)
    R2 = X ** 2 + Y ** 2
    pinhole = (R2 <= 0.100 ** 2).astype(np.complex128)
    self_200 = R2 <= 0.100 ** 2
    adj_200 = ((X - 0.250) ** 2 + Y ** 2) <= 0.100 ** 2
    adj_230 = ((X - 0.250) ** 2 + Y ** 2) <= 0.115 ** 2

    fx = np.fft.fftfreq(N, d=dx)
    FX, FY = np.meshgrid(fx, fx)
    F2 = FX ** 2 + FY ** 2

    # Incoherent angular cone average across NA = 0.015 (19 plane-wave angles)
    angles = [(0.0, 0.0)]
    for r_f, n_phi in ((0.0075, 6), (0.014, 12)):
        for phi in np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False):
            angles.append((r_f * np.cos(phi), r_f * np.sin(phi)))

    z_list = (0.0, 0.15, 0.30, 0.40, 0.50, 0.75, 1.00, 1.50)
    rows = []
    for wl_nm in WAVELENGTHS_4:
        lam_mm = wl_nm * 1e-6
        k2 = (1.0 / lam_mm) ** 2 - F2
        kz = 2.0 * np.pi * np.sqrt(np.maximum(k2, 0.0))
        evan = k2 <= 0.0
        for z_gap in z_list:
            if z_gap == 0.0:
                I_tot = np.abs(pinhole) ** 2
            else:
                I_tot = np.zeros((N, N), dtype=float)
                for ux, uy in angles:
                    u_in = pinhole * np.exp(1j * (2.0 * np.pi / lam_mm) * (ux * X + uy * Y))
                    U_f = np.fft.fft2(u_in)
                    prop = np.exp(1j * kz * z_gap)
                    prop[evan] = 0.0
                    u_out = np.fft.ifft2(U_f * prop)
                    I_tot += np.abs(u_out) ** 2
            I_tot /= float(np.sum(I_tot))
            rows.append({
                "wave_nm": float(wl_nm),
                "z_gap_mm": float(z_gap),
                "fresnel_number": float((0.100 ** 2) / (lam_mm * z_gap)) if z_gap > 0 else float("inf"),
                "self_capture_200um": float(np.sum(I_tot[self_200])),
                "adj_xt_200um": float(np.sum(I_tot[adj_200])),
                "adj_xt_230um": float(np.sum(I_tot[adj_230])),
            })
    return rows


def run_scheme_b2_relays(
    geom: dict,
    det_centers: np.ndarray,
    c79_map: dict[float, float],
    base_bundles: dict[float, list[tuple[RayBundle, np.ndarray]]],
) -> dict:
    """
    Trace and compare three B2 discrete-PD magnification relays in Optiland 0.6.1:
      1) B2_OAP_16x: OAP_R1 (EFL=19.05mm) + OAP_R2 (EFL=304.8mm), |M|=16.0x -> 4.00 mm pitch
      2) B2_OAP_24x: OAP_R1 (EFL=12.70mm) + OAP_R2 (EFL=304.8mm), |M|=24.0x -> 6.00 mm pitch (TO-18)
      3) B2_Lens_15x: 45-deg fold -> C79-80 plano-convex singlet (f_400=16.875mm), |M|=15.0x -> 3.75 mm pitch
    """
    d_out5 = np.array([1.0, 0.0, 0.0])
    p_det = geom["p_oap5"] + relay.EFL5_MM * d_out5
    d_col_r = np.array([-COS_45, 0.0, -SIN_45])
    d_out_r = np.array([1.0, 0.0, 0.0])
    x_hint_r = np.array([0.0, -1.0, 0.0])

    # A) All-reflective U-type OAP relays (16x & 24x)
    oap_configs = [
        ("B2_OAP_12x", 25.40, 304.8, 80.0, 4.00, 6.00, 1.30),   # 3.0 mm pitch, R_PD = 1.30 mm (Ø2.6 mm)
        ("B2_OAP_16x", 25.40, 406.4, 80.0, 4.00, 6.00, 1.75),   # 4.0 mm pitch, R_PD = 1.75 mm (Ø3.5 mm)
        ("B2_OAP_24x", 25.40, 609.6, 80.0, 4.00, 6.00, 2.50),   # 6.0 mm pitch, R_PD = 2.50 mm (Ø5.0 mm, fits TO-18 Ø5.4)
    ]
    b2_records = []
    b2_spot_data = {}
    b2_geoms = {}

    for label, efl1, efl2, s_col, r_ca1, r_ca2, r_pd in oap_configs:
        mag = efl2 / efl1
        p_r1 = p_det + efl1 * d_out5
        p_r2 = p_r1 + s_col * d_col_r
        p_det2 = p_r2 + efl2 * d_out_r
        # Calibrate 400 nm centroids
        c_400 = []
        for idx in range(5):
            b = base_bundles[400.0][idx][0].copy()
            trace_oap45(b, p_r1, d_out5, d_col_r, efl1, r_ca1, "focus_to_collimated")
            trace_oap45(b, p_r2, d_col_r, d_out_r, efl2, r_ca2, "collimated_to_focus")
            xy = _trace_plane_full(b, p_det2, d_out_r, x_hint_r)
            c_400.append(xy[b.alive].mean(axis=0))
        c_400_arr = np.asarray(c_400)
        pitch_mm = float(np.mean([np.linalg.norm(c_400_arr[j] - c_400_arr[0]) for j in range(1, 5)]))

        b2_geoms[label] = {
            "efl_r1_mm": efl1, "efl_r2_mm": efl2, "s_col_mm": s_col, "mag": mag,
            "r_ca1_mm": r_ca1, "r_ca2_mm": r_ca2, "r_pd_mm": r_pd, "pitch_mm": pitch_mm,
            "p_det_mask": p_det.tolist(), "p_r1": p_r1.tolist(), "p_r2": p_r2.tolist(), "p_det2": p_det2.tolist(),
            "d_col_r": d_col_r.tolist(), "d_out_r": d_out_r.tolist(),
            "det2_centers_400_mm": c_400_arr.tolist(),
        }

        for wl in WAVELENGTHS_4:
            mat = np.zeros((5, 5), dtype=float)
            counts = np.zeros((5, 5), dtype=int)
            max_r_mm = 0.0
            chrom_shift_mm = 0.0
            for idx in range(5):
                b = base_bundles[wl][idx][0].copy()
                n0 = max(int(np.sum(b.alive)), 1)
                trace_oap45(b, p_r1, d_out5, d_col_r, efl1, r_ca1, "focus_to_collimated")
                trace_oap45(b, p_r2, d_col_r, d_out_r, efl2, r_ca2, "collimated_to_focus")
                xy = _trace_plane_full(b, p_det2, d_out_r, x_hint_r)
                if np.any(b.alive):
                    cent = xy[b.alive].mean(axis=0)
                    chrom_shift_mm = max(chrom_shift_mm, float(np.linalg.norm(cent - c_400_arr[idx])))
                    max_r_mm = max(max_r_mm, float(np.max(np.hypot(xy[b.alive, 0] - c_400_arr[idx, 0], xy[b.alive, 1] - c_400_arr[idx, 1]))))
                for j in range(5):
                    hit = b.alive & (((xy[:, 0] - c_400_arr[j, 0]) ** 2 + (xy[:, 1] - c_400_arr[j, 1]) ** 2) <= r_pd ** 2)
                    counts[idx, j] = int(np.count_nonzero(hit))
                    mat[idx, j] = float(counts[idx, j] / n0)
                if wl in (200.0, 400.0, 600.0):
                    b2_spot_data[f"{label}_w{int(wl)}_roi{idx}"] = xy[b.alive][::10]
            off = mat.copy(); np.fill_diagonal(off, 0.0)
            off_c = counts.copy(); np.fill_diagonal(off_c, 0)
            b2_records.append({
                "design": label,
                "wave_nm": float(wl),
                "mag": mag,
                "pitch_mm": pitch_mm,
                "pd_radius_mm": r_pd,
                "min_self_capture": float(np.min(np.diag(mat))),
                "max_offdiag_crosstalk": float(np.max(off)),
                "max_offdiag_ray_count": int(np.max(off_c)),
                "max_spot_radius_mm": max_r_mm,
                "chrom_shift_from_400_mm": chrom_shift_mm,
            })

    # B) Refractive comparison: 45-deg fold (+X -> -Z) + C79-80 plano-convex lens (f_400 = 16.875 mm, |M|=15x)
    n400 = c79_map[400.0]
    f_nom = 16.875
    r1_lens = f_nom * (n400 - 1.0)
    t_lens = 2.5
    d_fold_gap = 8.0
    d_lens_after_fold = 10.0  # s1 = 18.0 mm
    s2_lens = 270.0
    p_fold = p_det + d_fold_gap * d_out5
    n_fold = np.array([-COS_45, 0.0, -COS_45])  # reflects (+1,0,0) -> (0,0,-1)
    d_down = np.array([0.0, 0.0, -1.0])
    p_lens = p_fold + d_lens_after_fold * d_down
    p_det2_lens = p_lens + (t_lens + s2_lens) * d_down
    B_down = build_orthonormal_frame(d_down, x_hint=np.array([0.0, -1.0, 0.0]))

    def _trace_b2_lens(b_mask: RayBundle, ng: float) -> np.ndarray:
        b = b_mask.copy()
        trace_flat_mirror(b, p_fold, n_fold, clear_radius_mm=6.35)
        pos_loc, dir_loc = _to_local(b.pos, b.dir, p_lens, B_down)
        idx_a = np.flatnonzero(b.alive)
        o = Optic()
        o.surfaces.add(index=0, z=-18.0)
        o.surfaces.add(index=1, z=0.0, radius=r1_lens, material=IdealMaterial(n=ng), aperture=RadialAperture(6.35))
        o.surfaces.add(index=2, z=t_lens, radius=np.inf, material="air", aperture=RadialAperture(6.35))
        rays = RealRays(
            x=pos_loc[idx_a, 0], y=pos_loc[idx_a, 1], z=pos_loc[idx_a, 2],
            L=dir_loc[idx_a, 0], M=dir_loc[idx_a, 1], N=dir_loc[idx_a, 2],
            intensity=np.ones(len(idx_a)), wavelength=np.full(len(idx_a), b.wavelength_um),
        )
        o.surfaces[1].trace(rays); o.surfaces[2].trace(rays)
        ok = np.asarray(rays.i) > 0.0
        t_p = np.zeros(len(idx_a))
        t_p[ok] = ((t_lens + s2_lens) - rays.z[ok]) / rays.N[ok]
        xi = rays.x + t_p * rays.L
        yi = rays.y + t_p * rays.M
        xy_all = np.full((len(b.alive), 2), np.nan)
        xy_all[idx_a[ok]] = np.column_stack([xi[ok], yi[ok]])
        b.alive[idx_a] = ok
        return xy_all, b

    c_400_lens = []
    for idx in range(5):
        xy_l, b_l = _trace_b2_lens(base_bundles[400.0][idx][0], n400)
        c_400_lens.append(xy_l[b_l.alive].mean(axis=0))
    c_400_lens = np.asarray(c_400_lens)
    pitch_lens = float(np.mean([np.linalg.norm(c_400_lens[j] - c_400_lens[0]) for j in range(1, 5)]))
    r_pd_lens = 1.65  # max radius for 3.75 mm pitch (gap 0.45 mm)

    for wl in WAVELENGTHS_4:
        ng = c79_map.get(round(wl, 6), c79_index_sellmeier(wl))
        mat = np.zeros((5, 5), dtype=float)
        counts = np.zeros((5, 5), dtype=int)
        max_r_mm = 0.0
        chrom_shift_mm = 0.0
        for idx in range(5):
            b_in = base_bundles[wl][idx][0]
            n0 = max(int(np.sum(b_in.alive)), 1)
            xy_l, b_l = _trace_b2_lens(b_in, ng)
            if np.any(b_l.alive):
                cent = xy_l[b_l.alive].mean(axis=0)
                chrom_shift_mm = max(chrom_shift_mm, float(np.linalg.norm(cent - c_400_lens[idx])))
                max_r_mm = max(max_r_mm, float(np.max(np.hypot(xy_l[b_l.alive, 0] - c_400_lens[idx, 0], xy_l[b_l.alive, 1] - c_400_lens[idx, 1]))))
            for j in range(5):
                hit = b_l.alive & (((xy_l[:, 0] - c_400_lens[j, 0]) ** 2 + (xy_l[:, 1] - c_400_lens[j, 1]) ** 2) <= r_pd_lens ** 2)
                counts[idx, j] = int(np.count_nonzero(hit))
                mat[idx, j] = float(counts[idx, j] / n0)
        off = mat.copy(); np.fill_diagonal(off, 0.0)
        off_c = counts.copy(); np.fill_diagonal(off_c, 0)
        b2_records.append({
            "design": "B2_C79_Singlet_15x",
            "wave_nm": float(wl),
            "mag": 15.0,
            "pitch_mm": pitch_lens,
            "pd_radius_mm": r_pd_lens,
            "min_self_capture": float(np.min(np.diag(mat))),
            "max_offdiag_crosstalk": float(np.max(off)),
            "max_offdiag_ray_count": int(np.max(off_c)),
            "max_spot_radius_mm": max_r_mm,
            "chrom_shift_from_400_mm": chrom_shift_mm,
        })

    return {"b2_records": b2_records, "b2_geometries": b2_geoms, "b2_spot_data": b2_spot_data}


def run_3d_convex_hull_audits(b2_geoms: dict) -> dict:
    """Strict 3D primal-dual convex-hull mechanical clearance audits for Scheme B1 and Scheme B2."""
    k, r = load_geometry()
    d_out5 = r["d_out5"]
    p_det = r["p_det"]

    def audit_variant(variant_name: str, extra_components: dict, extra_beams: dict, replace_det: bool = True) -> dict:
        pos, comps = build_components(k, r)
        beams = build_beams(pos, r, k, comps)
        if replace_det:
            comps.pop("Detector", None)
            beams.pop(("OAP5", "Detector"), None)
        comps.update(extra_components)
        beams.update(extra_beams)

        air = {}
        for name, item in comps.items():
            air[name] = {
                "outer_surface_z_max_mm": float(item["outer_surface"].support(UZ)[2]),
                "blank_z_max_mm": float(item["blank"].support(UZ)[2]),
                "holder_z_max_mm": max((float(g.support(UZ)[2]) for g in item["holder"]), default=None),
            }
        optics_ok = all(max(row["outer_surface_z_max_mm"], row["blank_z_max_mm"]) <= -15.0 for nm, row in air.items() if nm != "RF_Sample")
        holders_ok = all(row["holder_z_max_mm"] <= -3.0 for nm, row in air.items() if nm != "RF_Sample")

        beam_pairs, solid_pairs, blank_beam, holder_beam = [], [], [], []
        for ((a, b), (_, b1)), ((c, d), (_, b2)) in combinations(beams.items(), 2):
            if {a, b} & {c, d}:
                continue
            dist, _, _ = segment_closest(b1.start, b1.end, b2.start, b2.end)
            lo, hi = clearance(b1, b2)
            beam_pairs.append({"first": f"{a}->{b}", "second": f"{c}->{d}", "lower_mm": lo, "upper_mm": hi, "axis_dist_mm": dist})
        for (a, f1), (b, f2) in combinations(comps.items(), 2):
            p1 = [f1["blank"], *f1["holder"]]
            p2 = [f2["blank"], *f2["holder"]]
            lo, hi = min(clearance(x, y) for x, y in product(p1, p2))
            solid_pairs.append({"first": a, "second": b, "lower_mm": lo, "upper_mm": hi})
        for name, el in comps.items():
            for (a, b), (_, bm) in beams.items():
                if name in (a, b):
                    continue
                # Exclude physical apertures of adjacent shared beam endpoints if optical surface
                lo_b, hi_b = clearance(el["blank"], bm)
                blank_beam.append({"solid": name, "beam": f"{a}->{b}", "lower_mm": lo_b, "upper_mm": hi_b})
                if el["holder"]:
                    lo_h, hi_h = min(clearance(h, bm) for h in el["holder"])
                    holder_beam.append({"solid": name, "beam": f"{a}->{b}", "lower_mm": lo_h, "upper_mm": hi_h})

        beam_pairs.sort(key=lambda x: x["lower_mm"])
        solid_pairs.sort(key=lambda x: x["lower_mm"])
        blank_beam.sort(key=lambda x: x["lower_mm"])
        holder_beam.sort(key=lambda x: x["lower_mm"])

        gates = {
            "optics_z_max_le_minus_15": optics_ok,
            "fixtures_z_max_le_minus_3": holders_ok,
            "beams_disjoint": beam_pairs[0]["lower_mm"] > 0.0,
            "solid_pairs_disjoint": solid_pairs[0]["lower_mm"] > 0.0,
            "blanks_to_beams_disjoint": blank_beam[0]["lower_mm"] > 0.0,
            "holders_to_beams_disjoint": holder_beam[0]["lower_mm"] > 0.0,
        }
        return {
            "variant": variant_name,
            "gates": gates,
            "all_gates_pass": all(gates.values()),
            "min_beam_to_beam_top5": beam_pairs[:5],
            "min_solid_to_solid_top5": solid_pairs[:5],
            "min_blank_to_beam_top5": blank_beam[:5],
            "min_holder_to_beam_top5": holder_beam[:5],
            "air_side_new": {k_n: air[k_n] for k_n in extra_components},
        }

    # Variant 1: Scheme B1 (20x20x15 mm ceramic/PCB + shielded housing + 20x20x1 mm pinhole mask at p_det)
    frame_b1 = np.column_stack([d_out5, np.cross(UZ, d_out5), UZ])
    b1_comps = {
        "B1_PD_Module": {
            "clear_surface": Cylinder(p_det, d_out5, 0.5, 0.0),
            "outer_surface": Cylinder(p_det, d_out5, 10.0, 1.0),
            "blank": Box(p_det + 0.5 * d_out5, frame_b1, np.array([1.0, 10.0, 10.0])),
            "holder": [Box(p_det + 7.5 * d_out5, frame_b1, np.array([7.5, 10.0, 10.0]))],
        }
    }
    b1_beams = {
        ("OAP5", "B1_PD_Module"): ("return", Capsule(r["p_oap5"], p_det, oap_pass_radius(build_components(k, r)[1]["OAP5"]["clear_surface"]), 1.0)),
    }
    audit_b1 = audit_variant("Scheme_B1_20x20x15mm", b1_comps, b1_beams)

    # Variant 2, 3, 4: Scheme B2_OAP_12x, B2_OAP_16x, B2_OAP_24x
    audits_b2 = {}
    for label in ("B2_OAP_12x", "B2_OAP_16x", "B2_OAP_24x"):
        g = b2_geoms[label]
        p_r1 = np.array(g["p_r1"])
        p_r2 = np.array(g["p_r2"])
        p_det2 = np.array(g["p_det2"])
        d_col_r = np.array(g["d_col_r"])
        d_out_r = np.array(g["d_out_r"])
        efl1, efl2 = g["efl_r1_mm"], g["efl_r2_mm"]
        r_ca1, r_ca2 = g["r_ca1_mm"], g["r_ca2_mm"]

        g1 = oap45_geometry(p_r1, d_out5, d_col_r, efl1, "focus_to_collimated")
        ax1 = unit(d_out5 - d_col_r)
        r_out1 = 6.35
        g2 = oap45_geometry(p_r2, d_col_r, d_out_r, efl2, "collimated_to_focus")
        ax2 = unit(d_col_r - d_out_r)
        r_out2 = 12.7

        oap_r1_ca = OAP(p_r1, g1["B"], g1["f_p"], g1["x_patch"], r_ca1, ax1)
        oap_r2_ca = OAP(p_r2, g2["B"], g2["f_p"], g2["x_patch"], r_ca2, ax2)
        frame_r = np.column_stack([d_out_r, np.cross(UZ, d_out_r), UZ])

        b2_comps = {
            "B2_Mask": {
                "clear_surface": Cylinder(p_det, d_out5, 0.5, 0.0),
                "outer_surface": Cylinder(p_det, d_out5, 5.0, 0.0),
                "blank": Cylinder(p_det, d_out5, 5.0, 1.0),
                "holder": [Cylinder(p_det, d_out5, 7.5, 2.0, -1.0)],
            },
            "OAP_R1": {
                "clear_surface": oap_r1_ca,
                "outer_surface": OAP(p_r1, g1["B"], g1["f_p"], g1["x_patch"], r_out1, ax1),
                "blank": OAP(p_r1, g1["B"], g1["f_p"], g1["x_patch"], r_out1, ax1, 6.0),
                "holder": [Cylinder(p_r1, ax1, 10.0, 16.0, -1.0)],
            },
            "OAP_R2": {
                "clear_surface": oap_r2_ca,
                "outer_surface": OAP(p_r2, g2["B"], g2["f_p"], g2["x_patch"], r_out2, ax2),
                "blank": OAP(p_r2, g2["B"], g2["f_p"], g2["x_patch"], r_out2, ax2, 8.0),
                "holder": [Cylinder(p_r2, ax2, 18.0, 22.0, -1.0)],
            },
            "B2_DetArray": {
                "clear_surface": Cylinder(p_det2, d_out_r, g["pitch_mm"] + g["r_pd_mm"], 0.0),
                "outer_surface": Cylinder(p_det2, d_out_r, 14.0, 0.0),
                "blank": Box(p_det2 + 2.0 * d_out_r, frame_r, np.array([2.0, 16.0, 16.0])),
                "holder": [Box(p_det2 + 12.5 * d_out_r, frame_r, np.array([12.5, 18.0, 18.0]))],
            },
        }
        r_oap5_pass = oap_pass_radius(build_components(k, r)[1]["OAP5"]["clear_surface"])
        b2_beams = {
            ("OAP5", "B2_Mask"): ("return", Capsule(r["p_oap5"], p_det, r_oap5_pass, 0.5)),
            ("B2_Mask", "OAP_R1"): ("return", Capsule(p_det, p_r1, 0.5, oap_pass_radius(oap_r1_ca))),
            ("OAP_R1", "OAP_R2"): ("return", Capsule(p_r1, p_r2, oap_pass_radius(oap_r1_ca), oap_pass_radius(oap_r2_ca))),
            ("OAP_R2", "B2_DetArray"): ("return", Capsule(p_r2, p_det2, oap_pass_radius(oap_r2_ca), g["pitch_mm"] + g["r_pd_mm"])),
        }
        audits_b2[label] = audit_variant(label, b2_comps, b2_beams)

    # Unfolded straight +X lens relay collision diagnostic (if extended 290 mm straight along +X)
    straight_beam = Capsule(p_det, p_det + 290.0 * d_out5, 1.0, 6.0)
    oap4_bs2_beam = build_beams(build_components(k, r)[0], r, k, build_components(k, r)[1])[("OAP4", "BS2")][1]
    straight_vs_oap4bs2 = clearance(straight_beam, oap4_bs2_beam)

    return {
        "scheme_b1": audit_b1,
        "scheme_b2": audits_b2,
        "unfolded_straight_plusX_vs_oap4_bs2_clearance_mm": straight_vs_oap4bs2,
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR_V4.mkdir(parents=True, exist_ok=True)
    k_json = json.loads((OPT_V2_OUT / "kohler_verification.json").read_text(encoding="utf-8"))
    r_json = json.loads((OPT_V2_OUT / "return_fts_verification.json").read_text(encoding="utf-8"))
    c79_map = load_c79_indices()
    geom = relay.build_return_geometry(k_json, c79_map[400.0])
    det_centers = np.asarray(r_json["geometry"]["det_centers_mm"], dtype=float)

    print("1) Tracing 20,000 rays/ROI base bundles at p_det across 200/300/400/600 nm...")
    base_bundles = build_base_bundles_at_pdet(geom, det_centers, c79_map, na=0.015, n_rays=20_000)

    print("2) Running Scheme B1 geometric gap/window & tilted-PD ghost retro-reflection...")
    b1_geom_ghost = run_scheme_b1_geometric_and_ghost(geom, det_centers, c79_map, base_bundles)

    print("3) Running Scheme B1 2D Angular Spectrum pinhole diffraction spillover...")
    b1_diff = run_scheme_b1_diffraction()

    print("4) Running Scheme B2 (OAP 16x, OAP 24x, and C79 Singlet 15x) 3D Optiland tracing...")
    b2_res = run_scheme_b2_relays(geom, det_centers, c79_map, base_bundles)

    print("5) Running 3D convex-hull clearance audits for B1 & B2...")
    hull_audits = run_3d_convex_hull_audits(b2_res["b2_geometries"])

    # Interpolate z_gap_max for diffraction crosstalk < 1e-4 at 600 nm
    df_diff = pd.DataFrame(b1_diff)
    sub600 = df_diff[df_diff["wave_nm"] == 600.0].sort_values("z_gap_mm")
    zs = sub600["z_gap_mm"].to_numpy()
    xt200 = sub600["adj_xt_200um"].to_numpy()
    xt230 = sub600["adj_xt_230um"].to_numpy()
    zmax_200 = float(np.interp(1e-4, xt200, zs))
    zmax_230 = float(np.interp(1e-4, xt230, zs))

    # Save spot data for plotting
    np.savez_compressed(
        OUT_DIR_V4 / "m3_schemeB_spots.npz",
        det_centers=det_centers,
        **b2_res["b2_spot_data"],
    )
    pd.DataFrame(b1_geom_ghost["geom_gap_records"]).to_csv(OUT_DIR_V4 / "m3_b1_geom_gap.csv", index=False)
    pd.DataFrame(b1_geom_ghost["ghost_tilt_records"]).to_csv(OUT_DIR_V4 / "m3_b1_ghost_tilt.csv", index=False)
    df_diff.to_csv(OUT_DIR_V4 / "m3_b1_diffraction_gap.csv", index=False)
    pd.DataFrame(b2_res["b2_records"]).to_csv(OUT_DIR_V4 / "m3_b2_relay_comparison.csv", index=False)

    # Scheme B3 summary numbers from V3/V2 frozen physics
    b3_summary = {
        "fiber_core_um": 200.0,
        "na": 0.0125,
        "optiland_3d_layout_change": "None (0 mm)",
        "mode_count_M1_200_to_597nm": [192.8, 21.6],
        "raw_speckle_contrast_M1_pct": [7.20, 21.50],
        "required_independent_speckle_states_for_0p5pct": [int(np.ceil((7.20 / 0.5) ** 2)), int(np.ceil((21.50 / 0.5) ** 2))],
    }

    summary = {
        "elapsed_s": time.perf_counter() - t0,
        "optiland_version": optiland.__version__,
        "b1_z_gap_max_for_1e4_xt_600nm_mm": {"pd_200um": zmax_200, "pd_230um": zmax_230},
        "b1_geom_gap_records": b1_geom_ghost["geom_gap_records"],
        "b1_ghost_tilt_records": b1_geom_ghost["ghost_tilt_records"],
        "b1_diffraction_records": b1_diff,
        "b2_geometries": b2_res["b2_geometries"],
        "b2_records": b2_res["b2_records"],
        "b3_control_summary": b3_summary,
        "convex_hull_audits": hull_audits,
    }
    (OUT_DIR_V4 / "m3_optiland_schemeB_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"V4-M3 completed in {summary['elapsed_s']:.2f} s.")
    print(f"  B1 z_gap_max (<1e-4 at 600nm): 200um PD -> {zmax_200:.3f} mm; 230um PD -> {zmax_230:.3f} mm")
    print(f"  B1 hull gates pass: {hull_audits['scheme_b1']['all_gates_pass']} | min_solid={hull_audits['scheme_b1']['min_solid_to_solid_top5'][0]}")
    for k_b2, au in hull_audits["scheme_b2"].items():
        print(f"  {k_b2} hull gates pass: {au['all_gates_pass']} | min_solid={au['min_solid_to_solid_top5'][0]}")
    print(f"  Unfolded straight +X vs OAP4->BS2 clearance: {hull_audits['unfolded_straight_plusX_vs_oap4_bs2_clearance_mm']}")


if __name__ == "__main__":
    main()
