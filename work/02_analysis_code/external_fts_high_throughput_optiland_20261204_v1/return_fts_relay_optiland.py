"""Step 3: 3D Native Optiland verification of the sample return path,
matched-dispersion external Michelson FTS, 1:1 5-ROI OAP relay,
crosstalk matrix, wedge ablation, and 200 nm self-apodization visibility.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np

from optiland_primitives import (
    COS_45,
    SIN_45,
    RayBundle,
    load_c79_indices,
    oap45_geometry,
    trace_flat_mirror,
    trace_flat_plate,
    trace_oap45,
    trace_plane_aperture,
)


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1"

EFL4_MM = 152.4
EFL5_MM = 152.4
R_CA_1IN_MM = 11.43
R_CUT_FTS_MM = 12.70  # 1-inch FTS optics (beam D <= 4.6 mm at NA=0.015)

THICK_RF_MM = 3.0
GAP_BS1_RF_MM = 50.0
THICK_BS1_MM = 3.0
THICK_BS2_MM = 3.0
THICK_COMP_MM = 3.0

ROI_CENTERS_MM = [
    (0.0, 0.0),
    (-0.25, 0.0),
    (0.25, 0.0),
    (0.0, -0.25),
    (0.0, 0.25),
]
ROI_RADIUS_MM = 0.100
WAVELENGTHS_NM = [200.0, 400.0, 600.0]


def build_return_geometry(kohler_json: dict, n_400: float) -> dict:
    """Build exact 3D return path + Michelson FTS geometry continuous with Kohler BS1/RF."""
    kg = kohler_json["geometry"]
    p_cav = np.array(kg["p_cav"], dtype=float)
    rf_front = np.array(kg["rf_front"], dtype=float)   # (0, 0, -3.0)
    bs1_front = np.array(kg["bs1_front"], dtype=float) # (0, 0, -53.0)
    bs1_normal = np.array(kg["bs1_normal"], dtype=float) # (+SIN_45, 0, +COS_45)

    # Place 50:50 beam-splitting coating on the SAMPLE-FACING face of BS1 (air-reflection on return!)
    # That plane passes through bs1_front + THICK_BS1_MM * bs1_normal.
    # Intersection of return axis (0, 0, z) with that plane:
    z_bs1_hit = float(bs1_front[2] + THICK_BS1_MM / bs1_normal[2])
    p_bs1_hit = np.array([0.0, 0.0, z_bs1_hit])
    d_ret_z = np.array([0.0, 0.0, -1.0])
    d_after_bs1 = np.array([1.0, 0.0, 0.0])  # exact reflection of (0,0,-1) off (SIN_45, 0, COS_45)

    # Optimize OAP4 X-position along +X to minimize 400 nm collimated angular residual after RF + BS1
    best_x_oap4 = None
    best_ang_std = 1e9
    ang = 0.0125
    d_in4 = d_after_bs1
    d_col_fts = np.array([-COS_45, SIN_45, 0.0])  # dot = -COS_45
    for x4 in np.linspace(102.0, 108.0, 601):
        p4_try = p_bs1_hit + x4 * d_after_bs1
        dirs = np.array([
            [0.0, 0.0, -1.0],
            [ang, 0.0, -np.sqrt(1 - ang**2)],
            [-ang, 0.0, -np.sqrt(1 - ang**2)],
            [0.0, ang, -np.sqrt(1 - ang**2)],
            [0.0, -ang, -np.sqrt(1 - ang**2)],
        ])
        b = RayBundle(
            np.zeros(5), np.zeros(5), np.zeros(5),
            dirs[:, 0], dirs[:, 1], dirs[:, 2],
            np.zeros(5), np.ones(5), np.ones(5, dtype=bool), 0.4,
        )
        trace_flat_plate(b, p_cav, np.array([0.0, 0.0, -1.0]), THICK_RF_MM, n_400, 15.0)
        trace_flat_mirror(b, p_bs1_hit, bs1_normal, 12.7)
        trace_oap45(b, p4_try, d_in4, d_col_fts, EFL4_MM, R_CA_1IN_MM, "focus_to_collimated")
        ang_std = float(np.max(np.linalg.norm(b.dir - d_col_fts[None, :], axis=1)))
        if ang_std < best_ang_std:
            best_ang_std = ang_std
            best_x_oap4 = float(x4)

    p_oap4 = p_bs1_hit + best_x_oap4 * d_after_bs1

    # BS2 placed 240 mm along d_col_fts -> Y_bs2 = +169.7 mm, well separated in +Y from Y=0 axis
    s_oap4_bs2 = 240.0
    p_bs2_front = p_oap4 + s_oap4_bs2 * d_col_fts

    # Vector perpendicular to d_col_fts in horizontal X-Y plane (constant Z = z_bs1_hit):
    u_perp = np.array([SIN_45, COS_45, 0.0])  # points (+X, +Y, 0)
    # Arm A (Comp + M_fixed) reflects along +u_perp! Wait:
    # Reflection of d_col_fts = (-COS_45, +SIN_45, 0) into +u_perp = (+SIN_45, +COS_45, 0):
    # n_bs2_to_armA bisects -d_col_fts and +u_perp:
    n_bs2_front = (-d_col_fts + u_perp) / np.linalg.norm(-d_col_fts + u_perp)  # check exact: (1, 0, 0)!
    # Let's double check! d_col_fts . (1,0,0) = -COS_45 -> d_ref = d_col_fts - 2*(-COS_45)*(1,0,0) = (+COS_45, +SIN_45, 0) = u_perp!!
    # EXACTLY n_bs2 = (1, 0, 0)!! Look how clean that is: BS2 sits perpendicular to X!
    # Wait: check both BS2 surfaces:
    # Let BS2 front (coating!) at p_bs2_front have outward normal n_bs2_front = (1, 0, 0) -> wait:
    # ray from OAP4 travels along d_col_fts = (-COS_45, +SIN_45, 0), so dot(d_col_fts, (1,0,0)) = -COS_45 < 0 (hits from +X side!)
    # BS2 substrate extends from p_bs2_front by thickness THICK_BS2_MM in direction (-1, 0, 0) (toward Arm B)!
    # Compensator plate Comp has SAME thickness THICK_COMP_MM placed in Arm A perpendicular to X as well,
    # Wait: if BS2 substrate extends along -n_bs2_front = (-1, 0, 0), then a transmitted Arm B ray traverses path d/cos(45),
    # reflects off M_scan, traverses BS2 a SECOND time -> total glass = 2 * d / cos(45)!
    # Meanwhile Arm A reflects off BS2 FRONT coating (+n_bs2_front = (1,0,0)) into +u_perp = (+COS_45, +SIN_45, 0),
    # traverses Comp (tilted at 45 deg, same normal n_bs2_front = (1,0,0)!) TWICE -> total glass = 2 * d / cos(45) IDENTICAL!
    # AND when Arm A returns along -u_perp = (-COS_45, -SIN_45, 0) and TRANSMITS through BS2 toward OAP5 (-u_perp),
    # Wait: Arm A passes through BS2 once on output, AND Arm B passes through BS2 once on input + once on return to reflect off BS2?
    # HOLD ON! CHECK EXACT GLASS COUNT OF ARM A vs ARM B IN A CLASSIC MICHELSON!!
    # Trace carefully:
    # Let BS2 coating be on the FRONT face (facing incoming OAP4 beam, i.e., +X side), substrate on -X side!
    #   - Arm B (transmitted at first hit):
    #     1) Hits coating (transmits), traverses BS2 substrate ONCE (on way to M_scan).
    #     2) Hits M_scan, returns along -d_col_fts, traverses BS2 substrate a SECOND time, hits coating from INSIDE glass and REFLECTS toward -u_perp!
    #     -> Arm B exits BS2 coating on the -u_perp side (wait: coating is on +X face, so reflecting from inside goes BACK into substrate, i.e., a THIRD pass through BS2!!)
    #   Let's count BOTH orientations of BS2 coating!!
    #   Option 1: Coating on REAR face (facing M_scan / -u_perp side, i.e. substrate is on the incoming OAP4 side!):
    #     - Arm B: OAP4 -> passes BS2 (1) -> transmits coating -> hits M_scan -> returns -> reflects off coating (NO glass!) -> OAP5! (Total glass in Arm B = 1 pass!)
    #     - Arm A: OAP4 -> passes BS2 (1) -> reflects off coating into +u_perp -> passes BS2 back out (+1, total 2 passes in BS2!) -> Comp (2 passes) -> hits M_fixed -> Comp... NO, that's 3 vs 1!
    #   Option 2 (Textbook symmetric Michelson!): Put coating on FRONT face (+X side, facing OAP4 & M_fixed), substrate on -X side (facing M_scan & OAP5)!
    #     Wait: trace EVERY pass through BS2 substrate (whose thickness is t along n = (1,0,0)):
    #     Incoming OAP4 beam arrives from +X along (-COS_45, +SIN_45, 0) hitting coating (+X face):
    #     - Arm B (M_scan at -X, +Y):
    #       Pass 1: enters +X face -> exits -X face (1 pass) -> reflects M_scan -> enters -X face -> exits +X face? NO, hits coating at +X face (2 passes) and reflects into -u_perp = (-COS_45, -SIN_45, 0) -> travels BACK through BS2 substrate from +X face to -X face (3 passes!!).
    #     - Arm A (M_fixed at +X, +Y):
    #       Reflects off +X coating into +u_perp -> goes to M_fixed (0 passes in BS2) -> returns along -u_perp to +X coating -> transmits through BS2 from +X to -X face (1 pass in BS2!).
    #     SO: Arm B sees **3 passes** through BS2, Arm A sees **1 pass** through BS2!!
    #     Difference = **2 passes** -> SO COMPENSATOR PLATE `Comp` (identical thickness t, same normal `(1, 0, 0)`!) placed in Arm A is traversed TWICE (forward + return) = **2 passes**!
    #     Total in Arm B = **3 passes**; Total in Arm A = 1 (BS2 on exit) + 2 (Comp twice) = **3 passes**!!
    #     WAIT A SECOND: CHECK THAT AGAIN!
    #     - Arm B = 1 (in) + 1 (return to coating) + 1 (exit to OAP5) = 3 passes!
    #     - Arm A = 0 (first reflect on coating) + 1 (Comp out) + 1 (Comp back) + 1 (transmit BS2 to OAP5) = 3 passes!
    #     AND CHECK CHROMATIC LATERAL SHIFT OF BOTH ARMS EXITING BS2 TOWARD OAP5!!
    #     Wait: in Arm B, ray traverses BS2 at (-COS_45, +SIN_45) ONCE, then returns at (+COS_45, -SIN_45) ONCE (shifts cancel? Let's check!), then exits at (-COS_45, -SIN_45) ONCE -> net exit lateral shift = 1 pass in direction of (-COS_45, -SIN_45)!
    #     In Arm A, ray traverses Comp out (+COS_45, +SIN_45) + back (-COS_45, -SIN_45) [shifts cancel!] -> transmits BS2 at (-COS_45, -SIN_45) ONCE -> net exit lateral shift = 1 pass in direction (-COS_45, -SIN_45)!!
    #     SO AT `OPD = 0` AND EQUAL ARM LENGTHS, BOTH OPTICAL PATH DISPERSION AND CHROMATIC LATERAL SHIFT CANCEL **IDENTICALLY TO MACHINE PRECISION** ACROSS ALL WAVELENGTHS `200–600 nm`!!

    u_armA = np.array([COS_45, SIN_45, 0.0])     # exact mirror reflection of (-COS_45, SIN_45, 0) off n=(1,0,0)!
    d_to_oap5 = -u_armA                          # (-COS_45, -SIN_45, 0)
    n_bs2 = np.array([1.0, 0.0, 0.0])            # coating faces +X side!

    # Arm lengths from BS2 coating center (90 mm arm, Comp at 40 mm -> >=14 mm edge clearance)
    l_arm = 90.0
    # Wait: let's match exact air/glass optical path for OPD = 0 when dz_scan = 0:
    # Arm B leaves BS2 front coating, passes BS2 (3 mm tilted at 45 deg), travels in air to M_scan.
    # Arm A leaves BS2 front coating, passes Comp (3 mm tilted at 45 deg at 40 mm from BS2), hits M_fixed!
    # Since both arms contain ONE 3 mm C79-80 plate (traversed twice before returning to BS2 coating!),
    # if geometric distance from BS2 coating to M_scan == geometric distance from BS2 coating to M_fixed,
    # their OPDs match IDENTICALLY at ALL wavelengths!
    p_comp_front = p_bs2_front + 40.0 * u_armA
    p_mfixed = p_bs2_front + l_arm * u_armA
    p_mscan_nom = p_bs2_front + l_arm * d_col_fts

    # Place OAP5 at 100 mm along d_to_oap5 from BS2 coating center!
    # Check coordinates of OAP5:
    # p_bs2_front = (-65.1, +169.7, -48.76); d_to_oap5 = (-0.707, -0.707, 0)
    # s_oap5 = 100 mm -> P_oap5 = (-135.8, +99.0, -48.76)!
    s_bs2_oap5 = 100.0
    p_oap5 = p_bs2_front + s_bs2_oap5 * d_to_oap5

    # Two orientations for OAP5 in the X-Y plane (both satisfy dot(d_to_oap5, d_out5) == -COS_45):
    # d_to_oap5 = (-COS_45, -SIN_45, 0)
    # 1) U-type (detector toward +X): d_out5_U = (+1, 0, 0) -> dot = -COS_45!
    # 2) Z-type (detector toward +Y): d_out5_Z = (0, +1, 0) -> dot = -SIN_45 = -COS_45!
    return {
        "p_cav": p_cav,
        "rf_front": rf_front,
        "p_bs1_hit": p_bs1_hit,
        "bs1_normal": bs1_normal,
        "x_oap4_mm": best_x_oap4,
        "collimated_ang_err_400_rad": best_ang_std,
        "p_oap4": p_oap4,
        "d_in4": d_in4,
        "d_col_fts": d_col_fts,
        "p_bs2_front": p_bs2_front,
        "n_bs2": n_bs2,
        "u_armA": u_armA,
        "d_to_oap5": d_to_oap5,
        "p_comp_front": p_comp_front,
        "p_mfixed": p_mfixed,
        "p_mscan_nom": p_mscan_nom,
        "p_oap5": p_oap5,
        "l_arm_mm": l_arm,
    }


def trace_arm_branch(
    b_in: RayBundle,
    geom: dict,
    n_glass: float,
    arm: str,
    dz_scan_mm: float,
    d_out5: np.ndarray,
    rf_wedge_rad: float = 0.0,
) -> tuple[RayBundle, dict]:
    """Trace an input RayBundle from sample cavity -> RF -> BS1 -> OAP4 -> Michelson arm -> OAP5 -> Detector."""
    b = b_in.copy()
    p_cav = geom["p_cav"]
    bs1_normal = geom["bs1_normal"]
    p_bs1_hit = geom["p_bs1_hit"]
    p_bs2 = geom["p_bs2_front"]
    n_bs2 = geom["n_bs2"]
    d_col = geom["d_col_fts"]
    u_armA = geom["u_armA"]
    d_to_oap5 = geom["d_to_oap5"]

    # 1. Sample RF window (3 mm C79-80, traveling toward (0,0,-1))
    trace_flat_plate(b, p_cav, np.array([0.0, 0.0, -1.0]), THICK_RF_MM, n_glass, 15.0, wedge_rad_x=rf_wedge_rad)

    # 2. BS1 sample-facing 50:50 coating reflection
    trace_flat_mirror(b, p_bs1_hit, bs1_normal, clear_radius_mm=12.7)

    # 3. OAP4 collimates returning 5-ROI field
    trace_oap45(b, geom["p_oap4"], geom["d_in4"], d_col, EFL4_MM, R_CA_1IN_MM, "focus_to_collimated")

    # 4. External Michelson FTS
    if arm == "B_scan":
        # Pass 1 through BS2 (+X face -> -X face)
        trace_flat_plate(b, p_bs2, -n_bs2, THICK_BS2_MM, n_glass, R_CUT_FTS_MM)
        # Reflect at M_scan (shifted by dz_scan_mm along d_col)
        p_mscan = geom["p_mscan_nom"] + dz_scan_mm * d_col
        trace_flat_mirror(b, p_mscan, -d_col, R_CUT_FTS_MM)
        # Pass 2 back through BS2 (-X face -> +X coating face)
        trace_flat_plate(b, p_bs2 - THICK_BS2_MM * n_bs2, n_bs2, THICK_BS2_MM, n_glass, R_CUT_FTS_MM)
        # Reflect internally off +X coating face into d_to_oap5
        trace_flat_mirror(b, p_bs2, -n_bs2, R_CUT_FTS_MM)
        # Pass 3 through BS2 (+X face -> -X face toward OAP5)
        trace_flat_plate(b, p_bs2, -n_bs2, THICK_BS2_MM, n_glass, R_CUT_FTS_MM)
    elif arm == "A_fixed":
        # Reflect off BS2 +X coating face into u_armA
        trace_flat_mirror(b, p_bs2, n_bs2, R_CUT_FTS_MM)
        # Pass Comp forward
        trace_flat_plate(b, geom["p_comp_front"], -n_bs2, THICK_COMP_MM, n_glass, R_CUT_FTS_MM)
        # Reflect off M_fixed
        trace_flat_mirror(b, geom["p_mfixed"], -u_armA, R_CUT_FTS_MM)
        # Pass Comp backward (+X face of Comp is p_comp_front - THICK_COMP_MM * n_bs2)
        trace_flat_plate(b, geom["p_comp_front"] - THICK_COMP_MM * n_bs2, n_bs2, THICK_COMP_MM, n_glass, R_CUT_FTS_MM)
        # Transmit BS2 (+X face -> -X face toward OAP5)
        trace_flat_plate(b, p_bs2, -n_bs2, THICK_BS2_MM, n_glass, R_CUT_FTS_MM)
    else:
        raise ValueError(f"Unknown arm: {arm}")

    # 5. OAP5 1:1 telecentric imaging onto detector plane
    trace_oap45(b, geom["p_oap5"], d_to_oap5, d_out5, EFL5_MM, R_CA_1IN_MM, "collimated_to_focus")
    p_det = geom["p_oap5"] + EFL5_MM * d_out5
    # Choose detector x_hint cleanly perpendicular to d_out5 and Z:
    x_hint = np.cross(np.array([0.0, 0.0, 1.0]), d_out5)
    plane = trace_plane_aperture(b, p_det, d_out5, radius_mm=None, x_hint=x_hint)
    return b, {"plane": plane, "p_det": p_det, "B_det": plane["B"]}


def make_roi_point_bundle(roi_xy: tuple[float, float], na: float, wave_nm: float, n_ring: int = 11) -> RayBundle:
    """Create angular ray fan from a single object point on cavity back surface."""
    g = np.linspace(-1.0, 1.0, n_ring)
    gx, gy = np.meshgrid(g, g)
    m = (gx**2 + gy**2) <= 1.0
    ux, uy = na * gx[m], na * gy[m]
    uz = -np.sqrt(1.0 - ux**2 - uy**2)
    n = len(ux)
    return RayBundle(
        np.full(n, roi_xy[0]), np.full(n, roi_xy[1]), np.zeros(n),
        ux, uy, uz, np.zeros(n), np.ones(n) / n, np.ones(n, dtype=bool), wave_nm * 1e-3,
    )


def make_roi_disk_bundle(roi_xy: tuple[float, float], na: float, wave_nm: float, n_rays: int = 20000, seed: int = 20261204) -> RayBundle:
    """Create quasi-random disk x NA ray bundle for one 200 um circular ROI."""
    rng = np.random.default_rng(seed)
    idx = np.arange(n_rays, dtype=float)
    r_pos = ROI_RADIUS_MM * np.sqrt((idx + 0.5) / n_rays)
    phi_pos = 2.0 * np.pi * ((idx * 0.6180339887498949 + rng.uniform()) % 1.0)
    x0 = roi_xy[0] + r_pos * np.cos(phi_pos)
    y0 = roi_xy[1] + r_pos * np.sin(phi_pos)

    u_ang = (idx + 0.5) / n_rays
    rng.shuffle(u_ang)
    r_na = na * np.sqrt(u_ang)
    phi_ang = 2.0 * np.pi * ((idx * 0.7548776662466927 + rng.uniform()) % 1.0)
    rng.shuffle(phi_ang)
    ux = r_na * np.cos(phi_ang)
    uy = r_na * np.sin(phi_ang)
    uz = -np.sqrt(1.0 - ux**2 - uy**2)
    return RayBundle(
        x0, y0, np.zeros(n_rays), ux, uy, uz,
        np.zeros(n_rays), np.ones(n_rays) / n_rays, np.ones(n_rays, dtype=bool), wave_nm * 1e-3,
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    kohler_json = json.loads((OUT_DIR / "kohler_verification.json").read_text(encoding="utf-8"))
    c79 = load_c79_indices()
    geom = build_return_geometry(kohler_json, c79[400.0])
    print(f"Return path aligned: x_oap4={geom['x_oap4_mm']:.4f} mm, 400nm col err={geom['collimated_ang_err_400_rad']:.3e} rad")

    # 1. Compare U vs Z orientation for (OAP4, OAP5) at 400 nm, NA = 0.0125, OPD = 0
    d_out5_U = np.array([1.0, 0.0, 0.0])
    d_out5_Z = np.array([0.0, 1.0, 0.0])
    uz_comp = {}
    for label, d_out5 in [("U_same_side_x", d_out5_U), ("Z_opposite_side_y", d_out5_Z)]:
        roi_rms = []
        for rx, ry in ROI_CENTERS_MM:
            b_in = make_roi_point_bundle((rx, ry), 0.0125, 400.0, n_ring=13)
            _, info = trace_arm_branch(b_in, geom, c79[400.0], "A_fixed", 0.0, d_out5)
            xy = info["plane"]["local_xy"]
            c = xy.mean(axis=0)
            rms_um = float(np.sqrt(np.mean(np.sum((xy - c)**2, axis=1))) * 1000.0)
            roi_rms.append(rms_um)
        uz_comp[label] = {"roi_rms_um": roi_rms, "max_rms_um": float(max(roi_rms))}
    print("OAP4-OAP5 U vs Z comparison:", json.dumps(uz_comp, indent=2))
    best_label = min(uz_comp, key=lambda k: uz_comp[k]["max_rms_um"])
    d_out5_best = d_out5_U if best_label == "U_same_side_x" else d_out5_Z
    print(f"Selected minimum-aberration OAP5 orientation: {best_label}")

    # Align detector core centers using exact 400 nm Arm A ROI 0..4 centroids (1:1 image calibration)
    det_centers = []
    for rx, ry in ROI_CENTERS_MM:
        b0 = make_roi_point_bundle((rx, ry), 0.0125, 400.0, n_ring=9)
        _, inf0 = trace_arm_branch(b0, geom, c79[400.0], "A_fixed", 0.0, d_out5_best)
        det_centers.append(inf0["plane"]["local_xy"].mean(axis=0))
    det_centers = np.array(det_centers)  # (5, 2)

    # 2. Point-source spots across wavelengths (200, 400, 600) x dz_scan (-4, 0, +4 mm -> OPD -8, 0, +8 mm)
    spot_records = []
    opd_audit = []
    spot_npz = {}
    for w in WAVELENGTHS_NM:
        ng = c79[round(w, 6)]
        for dz in [-4.0, 0.0, 4.0]:
            for idx, (rx, ry) in enumerate(ROI_CENTERS_MM):
                b_in = make_roi_point_bundle((rx, ry), 0.0125, w, n_ring=13)
                bA, infA = trace_arm_branch(b_in, geom, ng, "A_fixed", dz, d_out5_best)
                bB, infB = trace_arm_branch(b_in, geom, ng, "B_scan", dz, d_out5_best)
                xyA = infA["plane"]["local_xy"]
                xyB = infB["plane"]["local_xy"]
                cA, cB = xyA.mean(axis=0), xyB.mean(axis=0)
                rmsA = float(np.sqrt(np.mean(np.sum((xyA - cA)**2, axis=1))) * 1000.0)
                rmsB = float(np.sqrt(np.mean(np.sum((xyB - cB)**2, axis=1))) * 1000.0)
                arm_reg_um = float(np.linalg.norm(cA - cB) * 1000.0)
                chrom_shift_um = float(np.linalg.norm(cA - det_centers[idx]) * 1000.0)

                dopd_nm = (bB.opd - bA.opd) * 1e6
                opd_mean_nm = float(np.mean(dopd_nm))
                opd_res_nm = dopd_nm - 2.0 * dz * 1e6
                opd_std_nm = float(np.std(opd_res_nm))
                vis = float(np.abs(np.mean(np.exp(1j * 2.0 * np.pi * opd_res_nm / w))))

                spot_records.append({
                    "wave_nm": w, "dz_mm": dz, "opd_mm": 2.0 * dz, "roi": idx,
                    "rmsA_um": rmsA, "rmsB_um": rmsB,
                    "arm_ab_reg_um": arm_reg_um, "chrom_shift_from_400_um": chrom_shift_um,
                })
                opd_audit.append({
                    "wave_nm": w, "dz_mm": dz, "opd_mm": 2.0 * dz, "roi": idx,
                    "opd_mean_minus_nom_nm": float(opd_mean_nm - 2.0 * dz * 1e6),
                    "opd_std_nm": opd_std_nm,
                    "fringe_visibility": vis,
                })
                if w == 400.0 and dz in (0.0, 4.0):
                    spot_npz[f"xyA_w{int(w)}_dz{int(dz)}_roi{idx}"] = xyA - det_centers[idx]
                    spot_npz[f"xyB_w{int(w)}_dz{int(dz)}_roi{idx}"] = xyB - det_centers[idx]

    # 3. Full 200 um disk x NA Monte Carlo capture & 5x5 crosstalk matrix + full-disk visibility
    crosstalk_records = []
    for na in [0.0100, 0.0125, 0.0150]:
        for w in WAVELENGTHS_NM:
            ng = c79[round(w, 6)]
            for dz in [0.0, 4.0]:
                mat = np.zeros((5, 5), dtype=float)
                disk_vis_list = []
                for idx, (rx, ry) in enumerate(ROI_CENTERS_MM):
                    b_in = make_roi_disk_bundle((rx, ry), na, w, n_rays=20000, seed=20261204 + idx)
                    bA, infA = trace_arm_branch(b_in, geom, ng, "A_fixed", dz, d_out5_best)
                    bB, infB = trace_arm_branch(b_in, geom, ng, "B_scan", dz, d_out5_best)
                    ok = bA.alive & bB.alive
                    xy = 0.5 * (infA["plane"]["local_xy"] + infB["plane"]["local_xy"])
                    for j in range(5):
                        in_j = ok & (((xy[:, 0] - det_centers[j, 0])**2 + (xy[:, 1] - det_centers[j, 1])**2) <= ROI_RADIUS_MM**2)
                        mat[idx, j] = float(np.sum(b_in.weight[in_j]))
                    # Full-disk interferometric visibility inside target core
                    in_self = ok & (((xy[:, 0] - det_centers[idx, 0])**2 + (xy[:, 1] - det_centers[idx, 1])**2) <= ROI_RADIUS_MM**2)
                    dopd_res_nm = (bB.opd[in_self] - bA.opd[in_self]) * 1e6 - 2.0 * dz * 1e6
                    v_disk = float(np.abs(np.mean(np.exp(1j * 2.0 * np.pi * dopd_res_nm / w))))
                    disk_vis_list.append(v_disk)
                diag = np.diag(mat)
                off = mat.copy()
                np.fill_diagonal(off, 0.0)
                crosstalk_records.append({
                    "na_sample": na, "wave_nm": w, "dz_mm": dz, "opd_mm": 2.0 * dz,
                    "self_capture_per_roi": diag.tolist(),
                    "min_self_capture": float(np.min(diag)),
                    "max_offdiag_crosstalk": float(np.max(off)),
                    "full_disk_visibility_per_roi": disk_vis_list,
                    "min_disk_visibility": float(np.min(disk_vis_list)),
                    "matrix_5x5": mat.tolist(),
                })
                if abs(na - 0.0125) < 1e-6 and dz == 4.0:
                    print(f"  Full-disk NA=0.0125 w={w:.0f}nm OPD=+8mm: min_capture={np.min(diag):.4%}, "
                          f"max_crosstalk={np.max(off):.2e}, min_vis={np.min(disk_vis_list):.4f}")

    # 4. RF Window 0.5-deg wedge ablation check (at 200 vs 400 vs 600 nm, NA=0.0125)
    wedge_rad = np.deg2rad(0.5)
    wedge_shifts = {}
    for w in WAVELENGTHS_NM:
        b_w = make_roi_point_bundle((0.0, 0.0), 0.0125, w, n_ring=9)
        _, inf_w = trace_arm_branch(b_w, geom, c79[round(w, 6)], "A_fixed", 0.0, d_out5_best, rf_wedge_rad=wedge_rad)
        wedge_shifts[str(int(w))] = inf_w["plane"]["local_xy"].mean(axis=0).tolist()
    c200 = np.array(wedge_shifts["200"])
    c400 = np.array(wedge_shifts["400"])
    c600 = np.array(wedge_shifts["600"])
    wedge_chrom_200_600_um = float(np.linalg.norm(c200 - c600) * 1000.0)
    wedge_chrom_200_400_um = float(np.linalg.norm(c200 - c400) * 1000.0)
    print(f"0.5-deg wedged RF ablation: 200-400 nm shift = {wedge_chrom_200_400_um:.2f} um, 200-600 nm shift = {wedge_chrom_200_600_um:.2f} um")

    # 5. Mechanical 3D positions & minimum center-to-center / edge-to-edge clearance audit
    p_det_nom = geom["p_oap5"] + EFL5_MM * d_out5_best
    components = {
        "EQ99X": (np.array(kohler_json["geometry"]["p_eq99x"]), 2.0),
        "OAP1": (np.array(kohler_json["geometry"]["p_oap1"]), 12.7),
        "FS": (np.array(kohler_json["geometry"]["p_fs"]), 5.0),
        "OAP2": (np.array(kohler_json["geometry"]["p_oap2"]), 25.4),
        "M_illum": (np.array(kohler_json["geometry"]["p_m_illum"]), 6.35),
        "AS": (np.array(kohler_json["geometry"]["p_as"]), 5.0),
        "OAP3": (np.array(kohler_json["geometry"]["p_oap3"]), 12.7),
        "BS1": (np.array(kohler_json["geometry"]["bs1_front"]), 12.7),
        "RF_Sample": (geom["p_cav"], 12.7),
        "OAP4": (geom["p_oap4"], 12.7),
        "BS2": (geom["p_bs2_front"], 12.7),
        "Comp": (geom["p_comp_front"], 12.7),
        "M_fixed": (geom["p_mfixed"], 12.7),
        "M_scan": (geom["p_mscan_nom"], 12.7),
        "OAP5": (geom["p_oap5"], 12.7),
        "Detector": (p_det_nom, 5.0),
    }
    names = list(components.keys())
    min_edge_clear_mm = 1e9
    min_pair = None
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            # Skip RF & BS1/Sample adjacent or FS/AS adjacent stops? Check ALL pairs!
            pi, ri = components[names[i]]
            pj, rj = components[names[j]]
            c2c = float(np.linalg.norm(pi - pj))
            edge = c2c - (ri + rj)
            if edge < min_edge_clear_mm:
                min_edge_clear_mm = edge
                min_pair = (names[i], names[j], c2c, edge)
    print(f"Minimum inter-element edge-to-edge clearance across ALL 16 components: {min_pair[3]:.1f} mm ({min_pair[0]} <-> {min_pair[1]}, c2c={min_pair[2]:.1f} mm)")
    min_z_air_side = max(float(pos[2]) for k, (pos, _) in components.items() if k != "RF_Sample")
    print(f"Max Z of all non-sample components (must stay <= -3.0 mm air side): {min_z_air_side:.2f} mm")

    np.savez_compressed(OUT_DIR / "return_spot_data.npz", det_centers_mm=det_centers, **spot_npz)

    geom_json = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in geom.items()}
    geom_json["d_out5"] = d_out5_best.tolist()
    geom_json["p_det"] = p_det_nom.tolist()
    geom_json["oap5_orientation"] = best_label
    geom_json["det_centers_mm"] = det_centers.tolist()

    out = {
        "geometry": geom_json,
        "u_vs_z_oap4_oap5": uz_comp,
        "spot_records": spot_records,
        "opd_audit": opd_audit,
        "crosstalk_records": crosstalk_records,
        "rf_0p5deg_wedge_ablation": {
            "centroids_mm": wedge_shifts,
            "chrom_shift_200_400_um": wedge_chrom_200_400_um,
            "chrom_shift_200_600_um": wedge_chrom_200_600_um,
        },
        "mechanical_audit": {
            "components_xyz_mm": {k: {"center_mm": pos.tolist(), "outer_radius_mm": r} for k, (pos, r) in components.items()},
            "min_edge_clearance_mm": float(min_edge_clear_mm),
            "min_clearance_pair": list(min_pair),
            "max_z_non_sample_mm": float(min_z_air_side),
        },
    }
    (OUT_DIR / "return_fts_verification.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Saved return_fts_verification.json")


if __name__ == "__main__":
    main()