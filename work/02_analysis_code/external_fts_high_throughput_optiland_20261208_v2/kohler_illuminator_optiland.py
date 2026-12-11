"""Step 2: 3D Native Optiland verification of the all-reflective Kohler illuminator
feeding BS1 (transmission) and the 3.0 mm C79-80 RF sample window.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np

from optiland_primitives import (
    ALPHA_45_RAD,
    COS_45,
    SIN_45,
    RayBundle,
    load_c79_indices,
    load_eq99x_spectrum,
    oap45_geometry,
    trace_flat_mirror,
    trace_flat_plate,
    trace_oap45,
    trace_plane_aperture,
)


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2"

# Standard commercial 45-deg OAP focal lengths (mm) and clear apertures (90% of 1-in / 2-in)
EFL1_MM = 25.4
R_CA_1IN_MM = 11.43   # 90% of 25.4 mm
M_ILLUM_R_OUTER_MM = 12.70
M_ILLUM_R_CA_MM = 11.43
R_CA_2IN_MM = 22.86   # 90% of 50.8 mm
EFL2_MM = 406.4
EFL3_MM = 101.6

D_FS_MM = 4.0         # Field stop diameter -> 1.00 mm illuminated circle at sample (4:1 demag)
THICK_BS1_MM = 3.0
THICK_RF_MM = 3.0
GAP_BS1_RF_MM = 50.0  # Distance from BS1 exit/front reference to RF front

# Five sample ROI centers at cavity back surface (mm)
ROI_CENTERS_MM = [
    (0.0, 0.0),
    (-0.25, 0.0),
    (0.25, 0.0),
    (0.0, -0.25),
    (0.0, 0.25),
]
ROI_RADIUS_MM = 0.100  # 200 um core diameter

NA_SWEEP = [0.0100, 0.0125, 0.0150]
WAVELENGTHS_NM = [200.0, 400.0, 600.0]


def duv_al_reflectance(wave_nm: float) -> float:
    """Representative MgF2-protected DUV-enhanced Al mirror reflectance."""
    knots_w = np.array([200.0, 220.0, 250.0, 300.0, 400.0, 500.0, 600.0])
    knots_r = np.array([0.85,  0.865, 0.88,  0.90,  0.91,  0.91,  0.90])
    return float(np.interp(wave_nm, knots_w, knots_r))


def build_kohler_geometry(n_400: float) -> dict:
    """Build the folded v2 illumination geometry."""
    # Sample cavity back surface at (0, 0, 0), RF window fills Z in [-3.0, 0.0]
    p_cav = np.array([0.0, 0.0, 0.0])
    d_illum_axis = np.array([0.0, 0.0, 1.0])

    # RF front at Z = -3.0; BS1 tilted at 45 deg in X-Z plane placed 50 mm upstream of RF front
    # Return beam from cavity travels along (0, 0, -1) and BS1 front reflects it toward (+1, 0, 0)
    # Normal of BS1 front facing (-X, +Z) vs (+X, +Z): wait:
    # For d_ret = (0, 0, -1) to reflect to (+1, 0, 0), dot(d_ret, n) and dot((+1,0,0), n) have opposite signs:
    # n = (+SIN_45, 0, +COS_45) or (-SIN_45, 0, -COS_45):
    # Check: (0,0,-1) - 2*(-COS_45)*(+SIN_45, 0, +COS_45) = (+1, 0, 0)! Yes!
    bs1_front_center = np.array([0.0, 0.0, -(THICK_RF_MM + GAP_BS1_RF_MM)])  # (0, 0, -53.0)
    bs1_normal = np.array([SIN_45, 0.0, COS_45])
    rf_front_center = np.array([0.0, 0.0, -THICK_RF_MM])  # (0, 0, -3.0)
    rf_normal = np.array([0.0, 0.0, 1.0])

    # Compute exact 400 nm lateral and axial shift caused by BS1 (3 mm @ 45 deg) + RF (3 mm @ 0 deg)
    # Trace one chief ray starting at (0, 0, -90) along (0, 0, +1) -> see where it hits Z=0!
    probe = RayBundle(
        x=np.array([0.0]), y=np.array([0.0]), z=np.array([-90.0]),
        L=np.array([0.0]), M=np.array([0.0]), N=np.array([1.0]),
        opd=np.zeros(1), weight=np.ones(1), alive=np.ones(1, dtype=bool), wavelength_um=0.4,
    )
    trace_flat_plate(probe, bs1_front_center, bs1_normal, THICK_BS1_MM, n_400, 20.0)
    trace_flat_plate(probe, rf_front_center, rf_normal, THICK_RF_MM, n_400, 20.0)
    trace_plane_aperture(probe, p_cav, rf_normal, radius_mm=None)
    x_shift_400 = float(probe.x[0])
    # Effective axial focus shift of plates for paraxial cone (RF: d*(1-1/n), BS1 @45: find exact z_focus)
    # Probe a small NA=0.0125 cone backward or forward to get exact paraxial focus offset dz_plate!
    ang = 0.0125
    probe_cone = RayBundle(
        x=np.full(5, -x_shift_400), y=np.zeros(5), z=np.full(5, -90.0),
        L=np.array([0.0, ang, -ang, 0.0, 0.0]),
        M=np.array([0.0, 0.0, 0.0, ang, -ang]),
        N=np.array([1.0, np.sqrt(1 - ang**2), np.sqrt(1 - ang**2), np.sqrt(1 - ang**2), np.sqrt(1 - ang**2)]),
        opd=np.zeros(5), weight=np.ones(5), alive=np.ones(5, dtype=bool), wavelength_um=0.4,
    )
    # Wait: better to aim cone at an upstream focal point z_test = -100 + 90 and measure best focus!
    # Simpler: launch collimated-like? Wait: from a point at (x_s, 0, z_s), trace through plates and find circle of least confusion Z!
    best_z_oap3 = None
    best_rms = 1e9
    for z_oap3_cand in np.linspace(-105.0, -98.0, 701):
        # Launch NA=0.0125 cone converging toward (-x_shift_400, 0, z_oap3_cand + EFL3_MM)
        p_t = np.array([-x_shift_400, 0.0, z_oap3_cand + EFL3_MM])
        dirs = np.array([[0,0,1], [ang,0,np.sqrt(1-ang**2)], [-ang,0,np.sqrt(1-ang**2)], [0,ang,np.sqrt(1-ang**2)], [0,-ang,np.sqrt(1-ang**2)]])
        starts = p_t[None, :] - (p_t[2] - (-90.0)) / dirs[:, 2:3] * dirs
        b = RayBundle(starts[:,0], starts[:,1], starts[:,2], dirs[:,0], dirs[:,1], dirs[:,2],
                      np.zeros(5), np.ones(5), np.ones(5, dtype=bool), 0.4)
        trace_flat_plate(b, bs1_front_center, bs1_normal, THICK_BS1_MM, n_400, 20.0)
        trace_flat_plate(b, rf_front_center, rf_normal, THICK_RF_MM, n_400, 20.0)
        trace_plane_aperture(b, p_cav, rf_normal, radius_mm=None)
        r = float(np.sqrt(np.mean((b.x - b.x.mean())**2 + (b.y - b.y.mean())**2)))
        if r < best_rms:
            best_rms = r
            best_z_oap3 = float(z_oap3_cand)

    # Align OAP3 patch so 400 nm chief ray hits (0, 0, 0) on sample cavity!
    p_oap3 = np.array([-x_shift_400, 0.0, best_z_oap3])
    d_out3 = np.array([0.0, 0.0, 1.0])
    d_in3 = np.array([SIN_45, 0.0, -COS_45])  # dot = -COS_45
    g3 = oap45_geometry(p_oap3, d_in3, d_out3, EFL3_MM, "collimated_to_focus")
    # Note: in "collimated_to_focus" mode, g3["focus_global"] is the focal point after OAP3 (~ (0,0,0) in air).
    # For Kohler illumination, the Aperture Stop (AS) sits at focal distance EFL3_MM *BEFORE* OAP3 along -d_in3!
    # Fold 60 mm upstream of OAP3, after the AS. The unfolded conjugates
    # are unchanged, including the 101.6 mm path from AS to OAP3.
    s_fold_oap3 = 60.0
    d_m_in = np.array([0.0, 1.0, 0.0])
    p_m_illum = p_oap3 - s_fold_oap3 * d_in3
    n_m_illum = (d_in3 - d_m_in) / np.linalg.norm(d_in3 - d_m_in)
    p_as = p_m_illum - (EFL3_MM - s_fold_oap3) * d_m_in
    p_oap2 = p_as - EFL2_MM * d_m_in
    d_out2 = d_m_in  # (0, 1, 0)
    # OAP2 receives collimated beam d_in2 with dot(d_in2, d_out2) = -COS_45 -> choose (0, -COS_45, +SIN_45)
    # so upstream OAP1 sits at smaller Z (further from wafer)!
    d_in2 = np.array([0.0, -COS_45, SIN_45])

    # Field Stop (FS) sits at front focal distance EFL2_MM before OAP2 along -d_in2!
    p_fs = p_oap2 - EFL2_MM * d_in2
    # Place OAP1 60 mm upstream of FS along -d_in2
    p_oap1 = p_fs - 60.0 * d_in2
    d_out1 = d_in2  # (0, -COS_45, SIN_45)
    # Choose OAP1 incoming chief axis d_in1 = (0, +1, 0) -> dot(d_in1, d_out1) = -COS_45!
    d_in1 = np.array([0.0, 1.0, 0.0])
    p_eq99x = p_oap1 - EFL1_MM * d_in1

    return {
        "x_shift_400_mm": x_shift_400,
        "z_oap3_mm": best_z_oap3,
        "plate_focus_rms_400_um": best_rms * 1000.0,
        "p_eq99x": p_eq99x,
        "d_in1": d_in1,
        "p_oap1": p_oap1,
        "d_out1": d_out1,
        "p_fs": p_fs,
        "p_oap2": p_oap2,
        "d_in2": d_in2,
        "d_out2": d_out2,
        "p_m_illum": p_m_illum,
        "n_m_illum": n_m_illum,
        "p_as": p_as,
        "p_oap3": p_oap3,
        "d_in3": d_in3,
        "d_out3": d_out3,
        "bs1_front": bs1_front_center,
        "bs1_normal": bs1_normal,
        "rf_front": rf_front_center,
        "rf_normal": rf_normal,
        "p_cav": p_cav,
    }


def launch_eq99x_rays(geom: dict, spec: dict, n_rays: int, wave_nm: float, na_launch: float = 0.20, seed: int = 20261204) -> RayBundle:
    """Sample EQ-99X source rays with exact physical 2D Gaussian power weight."""
    rng = np.random.default_rng(seed)
    sx, sy = spec["sx_mm"], spec["sy_mm"]
    L_in = spec["L_inband_w_mm2_sr"]
    # Exact 2D Gaussian spatial samples (accept within 4 sigma; 1 - exp(-8) = 0.99966)
    xs_list, ys_list = [], []
    need = n_rays
    while need > 0:
        cand_x = rng.normal(0.0, sx, size=need * 2)
        cand_y = rng.normal(0.0, sy, size=need * 2)
        ok = (cand_x / sx)**2 + (cand_y / sy)**2 <= 16.0
        xs_list.append(cand_x[ok])
        ys_list.append(cand_y[ok])
        need -= int(np.sum(ok))
    u_src = np.concatenate(xs_list)[:n_rays]
    v_src = np.concatenate(ys_list)[:n_rays]
    trunc_corr = 1.0 - np.exp(-8.0)  # fraction inside 4-sigma ellipse

    # Stratified/uniform disk sampling in projected direction cosines (ux^2 + uy^2 <= na_launch^2)
    # Use Golden-ratio Halton/Fibonacci-style quasi-random stratification to reduce MC variance below ~1%
    u_idx = (np.arange(n_rays, dtype=float) + 0.5) / n_rays
    rng.shuffle(u_idx)
    r_na = na_launch * np.sqrt(u_idx)
    phi = 2.0 * np.pi * ((np.arange(n_rays, dtype=float) * 0.6180339887498949 + rng.uniform(0.0, 1.0)) % 1.0)
    du = r_na * np.cos(phi)
    dv = r_na * np.sin(phi)
    dw = np.sqrt(1.0 - du**2 - dv**2)

    # Local frame at EQ-99X: w_ax = d_in1 = (0, 1, 0), u_ax = (1, 0, 0), v_ax = (0, 0, 1)
    u_ax = np.array([1.0, 0.0, 0.0])
    v_ax = np.array([0.0, 0.0, 1.0])
    w_ax = geom["d_in1"]
    pos = geom["p_eq99x"][None, :] + u_src[:, None] * u_ax[None, :] + v_src[:, None] * v_ax[None, :]
    dirs = du[:, None] * u_ax[None, :] + dv[:, None] * v_ax[None, :] + dw[:, None] * w_ax[None, :]

    # Total physical in-band power inside na_launch cone: L_in * A_src_eff * trunc_corr * pi * na_launch^2
    p_total_W = L_in * spec["A_src_eff_mm2"] * trunc_corr * np.pi * (na_launch**2)
    weights = np.full(n_rays, p_total_W / n_rays, dtype=float)

    return RayBundle(
        x=pos[:, 0], y=pos[:, 1], z=pos[:, 2],
        L=dirs[:, 0], M=dirs[:, 1], N=dirs[:, 2],
        opd=np.zeros(n_rays), weight=weights,
        alive=np.ones(n_rays, dtype=bool), wavelength_um=wave_nm * 1e-3,
    )


def trace_kohler_case(geom: dict, spec: dict, c79: dict, wave_nm: float, na_sample: float, n_rays: int, seed: int = 20261204, na_launch: float = 0.095, observe=None) -> dict:
    """Trace complete 3D Kohler illuminator -> BS1 -> RF -> Sample Cavity."""
    n_glass = c79[round(wave_nm, 6)]
    r_as = na_sample * EFL3_MM
    r_fs = D_FS_MM / 2.0
    b = launch_eq99x_rays(geom, spec, n_rays, wave_nm, na_launch=na_launch, seed=seed)
    if observe is not None:
        observe("EQ99X", b.pos[b.alive])
    p_launch_W = float(np.sum(b.weight))

    # OAP1: EQ-99X -> collimated
    trace_oap45(b, geom["p_oap1"], geom["d_in1"], geom["d_out1"], EFL1_MM, R_CA_1IN_MM, "focus_to_collimated")
    if observe is not None:
        observe("OAP1", b.pos[b.alive])
    p_after_oap1 = float(np.sum(b.weight[b.alive]))

    # Field Stop (FS)
    trace_plane_aperture(b, geom["p_fs"], geom["d_out1"], radius_mm=r_fs)
    if observe is not None:
        observe("FS", b.pos[b.alive])
    p_after_fs = float(np.sum(b.weight[b.alive]))

    # OAP2: FS -> AS
    # Note: OAP2 takes collimated beam d_in2 and focuses to AS? Wait: here OAP2 is collimated_to_focus OR focus_to_collimated?
    # OAP2 receives collimated source angular cone -> focuses source onto AS! So OAP2 is collimated_to_focus!
    trace_oap45(b, geom["p_oap2"], geom["d_in2"], geom["d_out2"], EFL2_MM, R_CA_2IN_MM, "collimated_to_focus")
    if observe is not None:
        observe("OAP2", b.pos[b.alive])
    p_after_oap2 = float(np.sum(b.weight[b.alive]))

    # The aperture stop precedes the fold in v2.
    trace_plane_aperture(b, geom["p_as"], geom["d_out2"], radius_mm=r_as)
    if observe is not None:
        observe("AS", b.pos[b.alive])
    p_after_as = float(np.sum(b.weight[b.alive]))

    trace_flat_mirror(b, geom["p_m_illum"], geom["n_m_illum"], clear_radius_mm=M_ILLUM_R_CA_MM)
    if observe is not None:
        observe("M_illum", b.pos[b.alive])
    p_after_m = float(np.sum(b.weight[b.alive]))

    # OAP3: AS -> Sample (AS is at front focal plane of OAP3 -> focus_to_collimated for source rays, i.e., telecentric!)
    # Wait: for OAP3, rays diverge from AS (each point in AS -> collimated bundle hitting sample at angle r_AS / EFL3)!
    #Wait: check! When OAP3 transforms focal point AS -> collimated space at sample, YES, OAP3 IS focus_to_collimated!
    trace_oap45(b, geom["p_oap3"], geom["d_in3"], geom["d_out3"], EFL3_MM, R_CA_1IN_MM, "focus_to_collimated")
    if observe is not None:
        observe("OAP3", b.pos[b.alive])
    p_after_oap3 = float(np.sum(b.weight[b.alive]))

    # BS1 (3 mm C79-80 @ 45 deg, transmission)
    plate = trace_flat_plate(b, geom["bs1_front"], geom["bs1_normal"], THICK_BS1_MM, n_glass, clear_radius_mm=12.7)
    if observe is not None:
        observe("BS1_front", plate["front_hits"])
        observe("BS1_rear", plate["rear_hits"])
    p_after_bs1 = float(np.sum(b.weight[b.alive]))

    # RF Window (3 mm C79-80 @ 0 deg, transmission)
    plate = trace_flat_plate(b, geom["rf_front"], geom["rf_normal"], THICK_RF_MM, n_glass, clear_radius_mm=12.7)
    # Sample Cavity plane at (0,0,0)
    trace_plane_aperture(b, geom["p_cav"], geom["rf_normal"], radius_mm=None)
    if observe is not None:
        observe("RF_Sample", plate["front_hits"])
        observe("RF_Sample", b.pos[b.alive])
    p_after_rf = float(np.sum(b.weight[b.alive]))

    alive = b.alive
    x_s, y_s, w_s = b.x[alive], b.y[alive], b.weight[alive]
    L_s, M_s, N_s = b.L[alive], b.M[alive], b.N[alive]
    # Rays leaving RF back surface enter the sample air cavity: direction cosines (L_s, M_s) are ALREADY in air
    na_air = np.sqrt(L_s**2 + M_s**2)

    spot_cent_mm = [float(np.average(x_s, weights=w_s)), float(np.average(y_s, weights=w_s))]
    r_spot = np.sqrt((x_s - spot_cent_mm[0])**2 + (y_s - spot_cent_mm[1])**2)
    spot_d95_mm = float(2.0 * np.quantile(r_spot, 0.95))

    # Per-ROI captured incident power (lossless geometric ray sum inside each 200 um core)
    roi_stats = []
    roi_powers_uW = []
    for idx, (rx, ry) in enumerate(ROI_CENTERS_MM):
        m = ((x_s - rx)**2 + (y_s - ry)**2) <= (ROI_RADIUS_MM**2)
        p_roi_uW = float(np.sum(w_s[m]) * 1e6)
        roi_powers_uW.append(p_roi_uW)
        if np.any(m):
            wm = w_s[m]
            chief_l = float(np.average(L_s[m], weights=wm))
            chief_m = float(np.average(M_s[m], weights=wm))
            chief_tilt_air_mrad = float(np.hypot(chief_l, chief_m) * 1000.0)
            na_rms = float(np.sqrt(np.average(na_air[m]**2, weights=wm)))
            na_95 = float(np.quantile(na_air[m], 0.95))
        else:
            chief_tilt_air_mrad, na_rms, na_95 = np.nan, np.nan, np.nan
        roi_stats.append({
            "roi": idx,
            "xy_mm": [rx, ry],
            "rays": int(np.sum(m)),
            "p_lossless_uW": p_roi_uW,
            "chief_tilt_air_mrad": chief_tilt_air_mrad,
            "na_air_rms": na_rms,
            "na_air_95pct": na_95,
        })

    # Analytical lossless upper bound for one 200 um core illuminated at NA_sample:
    a_core = np.pi * ROI_RADIUS_MM**2
    p_etendue_bound_uW = spec["L_inband_w_mm2_sr"] * a_core * np.pi * (na_sample**2) * 1e6
    r_al = duv_al_reflectance(wave_nm)
    # Illumination coating scenarios (4 mirrors: OAP1, OAP2, M_illum, OAP3 + BS1 rear AR + RF front AR):
    eta_illum_metal = (r_al**4) * 0.38 * 0.99 * 0.99
    eta_illum_diel = (r_al**4) * 0.47 * 0.995 * 0.995

    return {
        "wave_nm": wave_nm,
        "n_glass": n_glass,
        "na_sample": na_sample,
        "d_as_mm": 2.0 * r_as,
        "n_rays": n_rays,
        "p_launch_uW": p_launch_W * 1e6,
        "stage_powers_lossless_uW": {
            "after_oap1": p_after_oap1 * 1e6,
            "after_fs": p_after_fs * 1e6,
            "after_oap2": p_after_oap2 * 1e6,
            "after_as": p_after_as * 1e6,
            "after_m_illum": p_after_m * 1e6,
            "after_oap3": p_after_oap3 * 1e6,
            "after_bs1": p_after_bs1 * 1e6,
            "at_sample_cavity": p_after_rf * 1e6,
        },
        "spot_centroid_mm": spot_cent_mm,
        "spot_d95_mm": spot_d95_mm,
        "roi_stats": roi_stats,
        "roi_mean_lossless_uW": float(np.mean(roi_powers_uW)),
        "roi_min_lossless_uW": float(np.min(roi_powers_uW)),
        "roi_max_lossless_uW": float(np.max(roi_powers_uW)),
        "roi_uniformity_min_over_max": float(np.min(roi_powers_uW) / np.max(roi_powers_uW)),
        "etendue_bound_lossless_uW": float(p_etendue_bound_uW),
        "roi_fill_factor_vs_etendue": float(np.mean(roi_powers_uW) / p_etendue_bound_uW),
        "roi_mean_coated_metal_uW": float(np.mean(roi_powers_uW) * eta_illum_metal),
        "roi_mean_coated_diel_uW": float(np.mean(roi_powers_uW) * eta_illum_diel),
        "_sample_rays": (x_s, y_s, L_s, M_s, w_s, na_air) if (wave_nm == 400.0 and abs(na_sample - 0.0125) < 1e-6 and n_rays >= 100000) else None,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    c79 = load_c79_indices()
    spec = load_eq99x_spectrum()
    geom = build_kohler_geometry(c79[400.0])

    print(f"Kohler geometry aligned at 400 nm: x_shift_400={geom['x_shift_400_mm']:.4f} mm, z_oap3={geom['z_oap3_mm']:.4f} mm")

    # Verify na_launch = 0.095 passes identical FS flux as overfilling na_launch = 0.20, then run 200k vs 600k convergence
    c_overfill = trace_kohler_case(geom, spec, c79, 400.0, 0.0125, n_rays=100000, seed=20261203, na_launch=0.20)
    c200 = trace_kohler_case(geom, spec, c79, 400.0, 0.0125, n_rays=200000, seed=20261204)
    c600 = trace_kohler_case(geom, spec, c79, 400.0, 0.0125, n_rays=600000, seed=20261205)
    fs_overfill_diff = abs(c_overfill["stage_powers_lossless_uW"]["after_fs"] - c200["stage_powers_lossless_uW"]["after_fs"]) / c_overfill["stage_powers_lossless_uW"]["after_fs"]
    p200 = np.array([r["p_lossless_uW"] for r in c200["roi_stats"]])
    p600 = np.array([r["p_lossless_uW"] for r in c600["roi_stats"]])
    conv_rel_diff = float(np.max(np.abs(p200 - p600) / p600))
    print(f"Launch cone overfill check (na=0.095 vs 0.20 after FS): diff = {fs_overfill_diff:.4%}")
    print(f"Monte Carlo ray convergence (200k vs 600k): max ROI power rel diff = {conv_rel_diff:.4%}")

    # Save 600k sample rays for plotting
    sr = c600.pop("_sample_rays")
    if sr is not None:
        np.savez_compressed(
            OUT_DIR / "kohler_sample_rays_400nm.npz",
            x_mm=sr[0], y_mm=sr[1], L=sr[2], M=sr[3], weight_W=sr[4], na_air=sr[5],
        )

    # Full sweep across NA = [0.010, 0.0125, 0.015] and wavelengths = [200, 400, 600]
    cases = []
    for na in NA_SWEEP:
        for w in WAVELENGTHS_NM:
            res = trace_kohler_case(geom, spec, c79, w, na, n_rays=300000, seed=20261204 + int(w))
            res.pop("_sample_rays", None)
            cases.append(res)
            print(
                f"  NA={na:.4f} w={w:.0f}nm: roi_lossless={res['roi_mean_lossless_uW']:.1f} uW "
                f"(unif={res['roi_uniformity_min_over_max']:.3f}, fill={res['roi_fill_factor_vs_etendue']:.3f}), "
                f"metal={res['roi_mean_coated_metal_uW']:.2f} uW, diel={res['roi_mean_coated_diel_uW']:.2f} uW, "
                f"cent=({res['spot_centroid_mm'][0]*1e3:+.1f}, {res['spot_centroid_mm'][1]*1e3:+.1f}) um"
            )

    # Export geometry positions cleanly
    geom_json = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in geom.items()}
    c200.pop("_sample_rays", None)
    c_overfill.pop("_sample_rays", None)
    out = {
        "prescription": {
            "efl1_mm": EFL1_MM,
            "efl2_mm": EFL2_MM,
            "efl3_mm": EFL3_MM,
            "d_fs_mm": D_FS_MM,
            "r_ca_1in_mm": R_CA_1IN_MM,
            "r_ca_2in_mm": R_CA_2IN_MM,
            "thick_bs1_mm": THICK_BS1_MM,
            "thick_rf_mm": THICK_RF_MM,
            "gap_bs1_rf_mm": GAP_BS1_RF_MM,
        },
        "geometry": geom_json,
        "convergence_200k_vs_600k": {
            "launch_overfill_fs_rel_diff": float(fs_overfill_diff),
            "max_roi_rel_diff": conv_rel_diff,
            "roi_200k_uW": p200.tolist(),
            "roi_600k_uW": p600.tolist(),
            "c600_summary": c600,
        },
        "cases": cases,
    }
    (OUT_DIR / "kohler_verification.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Saved kohler_verification.json")


if __name__ == "__main__":
    main()