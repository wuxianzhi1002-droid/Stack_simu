"""Backend 2 Frontend Comparison: 3D Geometric Tolerance Model of 8-Line CW Laser Combiners.

Compares two 8-line (413, 445, 488, 515, 638, 685, 808, 905 nm) combiners feeding the
Köhler illuminator entrance (OAP2 -> AS -> M_illum -> OAP3 -> BS1 -> RF -> Wafer):
  - FS: 7-stage cascaded free-space dichroic mirrors (each mirror has 3D mount tip/tilt and
        decenter; beams traversing k=0..7 stages accumulate reflection + tilted-plate transmission errors).
  - F1: Dual-branch SM/PM fiber combiner (Branch 1: 413-515 nm; Branch 2: 638-905 nm) + 1 dichroic mirror.

Traces 3D chief & marginal rays via native Optiland 0.6.1 dielectric/mirror surfaces across
Monte Carlo trials to quantify entrance-pupil decenter (mm), chief-ray angular walk-off (mrad),
and 5-ROI landing shift (um) at the wafer plane.
"""
from __future__ import annotations

from runtime_lock import bootstrap

bootstrap()

import numpy as np
from scipy.spatial.transform import Rotation

from config_and_base import K8_LASER, OUT_DIR, n_fs7980, op, write_json
from host_optiland_3d import illum_geometry

F1_SUBSTRATE_MM = .15

# Combiner bench parameters (mm)
STAGE_SPACING_MM = 35.0      # Center-to-center spacing between adjacent dichroic mirror stages in FS
DM_THICKNESS_MM = 2.0        # Standard 2 mm fused silica dichroic mirror substrate
DIST_LAST_DM_TO_PUPIL = 120.0  # Distance from combiner exit to Köhler entrance pupil / AS conjugate
EFL_COL_MM = 101.6           # OAP3 focal length (maps pupil angle to wafer landing & pupil offset to wafer tilt)
# Optical lever from combiner collimated beam (feeding Köhler FS/AS relay with 4:1 demag, EFL2=406.4, EFL3=101.6):
# A collimated combiner beam entering OAP2 (EFL2=406.4) focuses onto AS (pupil) with position = EFL2 * theta_comb,
# and after OAP3 (EFL3=101.6) produces sample chief-ray angle = (EFL2 / EFL3) * theta_comb = 4 * theta_comb,
# while lateral decenter dx_comb at OAP2 shifts the illuminated field / ROI landing by dx_wafer = dx_comb * (EFL3 / EFL2) = 0.25 * dx_comb!
EFL2_MM = 406.4
EFL3_MM = 101.6


def _trace_fs_single_line(
    line_idx: int,
    wave_nm: float,
    dm_tilts_deg: np.ndarray,
    dm_shifts_mm: np.ndarray,
    src_tilt_deg: np.ndarray,
    src_shift_mm: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Trace 3D chief ray for laser line `line_idx` (0..7) through 7-stage cascaded dichroic mirrors.

    Layout in local combiner X-Z plane:
      - Common output bus travels along +Z from stage 0 (z = 0) through stage 6 (z = 6*35 = 210 mm)
        to entrance pupil reference plane at z = 210 + 120 = 330 mm.
      - Line 0 (905 nm, longest wavelength, or 413 nm) launches straight along +Z through all 7 DMs
        (or reflects at stage 0 and transmits through stages 1..6).
      - Standard dichroic cascade: line k (k=0..6) injects from -X onto 45-deg DM_k (reflects into +Z),
        then transmits through downstream DMs (k+1..6); line 7 launches straight along +Z through DM_0..6?
        Actually, 7 DMs combine 8 beams:
          * Line 0 (shortest, 413 nm): launches along +Z and transmits through DM_0..DM_6 (7 transmissions)
          * Line k (k=1..7): injects along +X into DM_{k-1} (1 reflection) and transmits through DM_k..DM_6 (7-k transmissions).
    """
    n_g = n_fs7980(wave_nm)
    X = np.array([1.0, 0.0, 0.0])
    Y = np.array([0.0, 1.0, 0.0])
    Z = np.array([0.0, 0.0, 1.0])
    n45 = (Z - X) / np.sqrt(2.0)  # reflects +X into +Z

    # Initial ray with source collimator alignment error
    r_src = Rotation.from_euler("xyz", [src_tilt_deg[0], src_tilt_deg[1], 0.0], degrees=True).as_matrix()
    if line_idx == 0:
        # Enters along +Z before DM_0
        p0 = np.array([src_shift_mm[0], src_shift_mm[1], -25.0])
        d0 = r_src @ Z
        start_stage = 0
        reflect_first = False
    else:
        st = line_idx - 1
        z_st = st * STAGE_SPACING_MM
        p0 = np.array([-25.0, src_shift_mm[1], z_st + src_shift_mm[0]])
        d0 = Rotation.from_euler("zy", src_tilt_deg, degrees=True).apply(X)
        start_stage = st
        reflect_first = True

    b = op.RayBundle(
        np.array([p0[0]]), np.array([p0[1]]), np.array([p0[2]]),
        np.array([d0[0]]), np.array([d0[1]]), np.array([d0[2]]),
        np.zeros(1), np.ones(1), np.ones(1, dtype=bool), wave_nm * 1e-3,
    )

    for st in range(start_stage, 7):
        z_st = st * STAGE_SPACING_MM
        r_dm = Rotation.from_euler("xyz", [dm_tilts_deg[st, 0], dm_tilts_deg[st, 1], 0.0], degrees=True).as_matrix()
        p_dm = np.array([dm_shifts_mm[st, 0], dm_shifts_mm[st, 1], z_st])
        n_dm = r_dm @ n45
        if reflect_first and st == start_stage:
            op.trace_flat_mirror(b, p_dm, n_dm, clear_radius_mm=12.7)
        else:
            op.trace_flat_plate(b, p_dm, n_dm, DM_THICKNESS_MM, n_g, clear_radius_mm=12.7)

    # Trace to combiner output / Köhler OAP2 reference plane
    z_out = 6.0 * STAGE_SPACING_MM + DIST_LAST_DM_TO_PUPIL
    op.trace_plane_aperture(b, np.array([0.0, 0.0, z_out]), Z, radius_mm=22.86)
    if not b.alive[0]:
        raise ValueError(f"Combiner chief ray stopped: {line_idx}, {wave_nm} nm")
    return b.pos[0], b.dir[0]


def _trace_f1_single_line(
    line_idx: int,
    wave_nm: float,
    dm_tilt_deg: np.ndarray,
    dm_shift_mm: np.ndarray,
    branch_tilt_deg: np.ndarray,
    branch_shift_mm: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Trace 3D chief ray for F1: dual-branch SM/PM fiber (0..3 blue/green, 4..7 red/NIR) + 1 DM."""
    n_g = n_fs7980(wave_nm)
    X = np.array([1.0, 0.0, 0.0])
    Z = np.array([0.0, 0.0, 1.0])
    n45 = (Z - X) / np.sqrt(2.0)

    is_nir_branch = line_idx >= 4  # 413-515 nm (idx 0..3) transmit DM; 638-905 nm (idx 4..7) reflect DM
    b_id = 1 if is_nir_branch else 0
    r_src = Rotation.from_euler("xyz", [branch_tilt_deg[b_id, 0], branch_tilt_deg[b_id, 1], 0.0], degrees=True).as_matrix()
    r_dm = Rotation.from_euler("xyz", [dm_tilt_deg[0], dm_tilt_deg[1], 0.0], degrees=True).as_matrix()
    p_dm = np.array([dm_shift_mm[0], dm_shift_mm[1], 0.0])
    n_dm = r_dm @ n45

    if not is_nir_branch:
        p0 = np.array([branch_shift_mm[b_id, 0], branch_shift_mm[b_id, 1], -25.0])
        d0 = r_src @ Z
        b = op.RayBundle(
            np.array([p0[0]]), np.array([p0[1]]), np.array([p0[2]]),
            np.array([d0[0]]), np.array([d0[1]]), np.array([d0[2]]),
            np.zeros(1), np.ones(1), np.ones(1, dtype=bool), wave_nm * 1e-3,
        )
        op.trace_flat_plate(b, p_dm, n_dm, F1_SUBSTRATE_MM, n_g, clear_radius_mm=12.7)
    else:
        p0 = np.array([-25.0, branch_shift_mm[b_id, 1], branch_shift_mm[b_id, 0]])
        d0 = Rotation.from_euler("zy", branch_tilt_deg[b_id], degrees=True).apply(X)
        b = op.RayBundle(
            np.array([p0[0]]), np.array([p0[1]]), np.array([p0[2]]),
            np.array([d0[0]]), np.array([d0[1]]), np.array([d0[2]]),
            np.zeros(1), np.ones(1), np.ones(1, dtype=bool), wave_nm * 1e-3,
        )
        op.trace_flat_mirror(b, p_dm, n_dm, clear_radius_mm=12.7)

    op.trace_plane_aperture(b, np.array([0.0, 0.0, DIST_LAST_DM_TO_PUPIL]), Z, radius_mm=22.86)
    if not b.alive[0]:
        raise ValueError(f"Combiner chief ray stopped: {line_idx}, {wave_nm} nm")
    return b.pos[0], b.dir[0]


def run_laser_combiner_audit(n_mc: int = 200, seed: int = 20261225) -> dict:
    """Compare FS (7-DM) vs F1 (Dual-fiber + 1-DM) 3D geometric alignment tolerance across 3 tiers."""
    tiers = {
        "tight": {"shift_um": 5.0, "tilt_deg": 0.001},
        "medium": {"shift_um": 15.0, "tilt_deg": 0.005},
        "wide": {"shift_um": 50.0, "tilt_deg": 0.020},
    }

    # Mechanical source translations are solved against the same zero on the OAP2 plane.
    # The shared F1 transmitting branch uses a thin substrate to reduce chromatic walkoff.
    dm7, dm1, zero2 = np.zeros((7,2)), np.zeros(2), np.zeros((2,2))
    fs_alignment = np.zeros((8,2))
    f1_alignment = np.zeros((2,2))
    for i,w in enumerate(K8_LASER):
        p, _ = _trace_fs_single_line(i,w,dm7,dm7,dm1,dm1)
        q, _ = _trace_fs_single_line(i,w,dm7,dm7,dm1,np.array([1.,0.]))
        fs_alignment[i,0] = -p[0]/(q[0]-p[0])
    for branch,i in enumerate((1,4)):
        w = K8_LASER[i]
        p,_ = _trace_f1_single_line(i,w,dm1,dm1,zero2,zero2)
        check = zero2.copy()
        check[branch,0] = 1.
        q,_ = _trace_f1_single_line(i,w,dm1,dm1,zero2,check)
        f1_alignment[branch,0] = -p[0]/(q[0]-p[0])
    fs_nom = [_trace_fs_single_line(i,w,dm7,dm7,dm1,fs_alignment[i]) for i,w in enumerate(K8_LASER)]
    f1_nom = [_trace_f1_single_line(i,w,dm1,dm1,zero2,f1_alignment) for i,w in enumerate(K8_LASER)]

    g = illum_geometry()
    z = g["d_in2"]
    y = np.cross(z, np.eye(3)[np.argmin(abs(z))])
    y /= np.linalg.norm(y)
    x = np.cross(y,z)
    center = g["p_oap2"]
    entries = {}
    for name, nominal in (("FS",fs_nom),("F1",f1_nom)):
        offsets = np.array([p[:2] for p,_ in nominal])
        span_um = np.max(np.linalg.norm(offsets[:,None]-offsets,axis=-1))*1000
        entries[name] = {"span_um":span_um,"bench_offsets_mm":offsets,
                         "global_hits_mm":center+offsets @ np.stack([x,y])}
    angular_checks = {}
    for name in ("FS","F1"):
        for i,w in enumerate(K8_LASER):
            directions=[]
            for tilt in np.eye(2)*.001:
                if name == "FS":
                    _,k = _trace_fs_single_line(i,w,dm7,dm7,tilt,fs_alignment[i])
                else:
                    branch_tilt=zero2.copy()
                    branch_tilt[int(i>=4)] = tilt
                    _,k = _trace_f1_single_line(i,w,dm1,dm1,branch_tilt,f1_alignment)
                directions.append(k[:2])
            jac = (np.array(directions)-np.array((fs_nom if name=="FS" else f1_nom)[i][1])[:2])/.001
            singular = np.linalg.svd(jac,compute_uv=False)
            assert singular.min() > .01
            angular_checks[f"{name}_{w:.0f}"] = singular
    write_json(OUT_DIR/"laser_oap2_alignment.json",
               {"oap2_center_mm":center,"oap2_normal":z,"oap2_x":x,"oap2_y":y,
                "routes":entries,"fs_source_shifts_mm":fs_alignment,"f1_branch_shifts_mm":f1_alignment,
                "f1_substrate_mm":F1_SUBSTRATE_MM,"angular_jacobian_singular_per_deg":angular_checks,
                "projected_oap2_reference_radius_mm":22.86,"dichroic_clear_radius_mm":12.7,
                "assumed_extinction_db":[30,35,40],"field_model":"chief ray; no polarization or marginal-ray clipping"})
    # Chromatic lateral walk-off across the 8 lines even at nominal alignment (due to n(lambda) through 2 mm 45-deg DMs)
    fs_nom_x = np.array([p[0] for p, _ in fs_nom])
    f1_nom_x = np.array([p[0] for p, _ in f1_nom])

    summary_rows = []
    per_line_rows = []
    rng = np.random.default_rng(seed)

    for tier_name, spec in tiers.items():
        sh_mm = spec["shift_um"] * 1e-3
        tl_deg = spec["tilt_deg"]

        for arch in ("FS", "F1"):
            pupil_decenter_mm = np.zeros((n_mc, len(K8_LASER)))
            angle_err_mrad = np.zeros((n_mc, len(K8_LASER)))
            roi_shift_um = np.zeros((n_mc, len(K8_LASER)))
            inter_line_spread_um = np.zeros(n_mc)

            for t in range(n_mc):
                if arch == "FS":
                    dm_t = rng.uniform(-tl_deg, tl_deg, size=(7, 2))
                    dm_s = rng.uniform(-sh_mm, sh_mm, size=(7, 2))
                    src_t = rng.uniform(-tl_deg, tl_deg, size=(8, 2))
                    src_s = rng.uniform(-sh_mm, sh_mm, size=(8, 2))
                    wafer_xy = np.zeros((len(K8_LASER), 2))
                    for i, w in enumerate(K8_LASER):
                        pos, dvec = _trace_fs_single_line(i, w, dm_t, dm_s, src_t[i], src_s[i]+fs_alignment[i])
                        p_nom, d_nom = fs_nom[i]
                        dpos = pos[:2] - p_nom[:2]
                        dang = np.hypot(dvec[0] - d_nom[0], dvec[1] - d_nom[1])  # rad
                        # Angle at combiner -> entrance pupil (AS) shift = EFL2 * dang
                        pupil_decenter_mm[t, i] = EFL2_MM * dang
                        angle_err_mrad[t, i] = dang * 1000.0
                        # Lateral shift at combiner -> 4:1 demagnified landing shift at wafer (+ chromatic residual)
                        wafer_xy[i] = pos[:2] * (EFL3_MM / EFL2_MM) * 1000.0
                        roi_shift_um[t, i] = np.linalg.norm(dpos) * (EFL3_MM / EFL2_MM) * 1000.0
                    # Pairwise max spread across the 8 lines on the wafer (relative to mean)
                    inter_line_spread_um[t] = float(np.max(np.linalg.norm(wafer_xy - wafer_xy.mean(0), axis=1)))
                else:
                    dm_t = rng.uniform(-tl_deg, tl_deg, size=2)
                    dm_s = rng.uniform(-sh_mm, sh_mm, size=2)
                    br_t = rng.uniform(-tl_deg, tl_deg, size=(2, 2))
                    br_s = rng.uniform(-sh_mm, sh_mm, size=(2, 2))
                    wafer_xy = np.zeros((len(K8_LASER), 2))
                    for i, w in enumerate(K8_LASER):
                        pos, dvec = _trace_f1_single_line(i, w, dm_t, dm_s, br_t, br_s+f1_alignment)
                        p_nom, d_nom = f1_nom[i]
                        dpos = pos[:2] - p_nom[:2]
                        dang = np.hypot(dvec[0] - d_nom[0], dvec[1] - d_nom[1])
                        pupil_decenter_mm[t, i] = EFL2_MM * dang
                        angle_err_mrad[t, i] = dang * 1000.0
                        wafer_xy[i] = pos[:2] * (EFL3_MM / EFL2_MM) * 1000.0
                        roi_shift_um[t, i] = np.linalg.norm(dpos) * (EFL3_MM / EFL2_MM) * 1000.0
                    inter_line_spread_um[t] = float(np.max(np.linalg.norm(wafer_xy - wafer_xy.mean(0), axis=1)))

            max_pupil_per_trial = np.max(pupil_decenter_mm, axis=1)
            max_ang_per_trial = np.max(angle_err_mrad, axis=1)
            max_roi_per_trial = np.max(roi_shift_um, axis=1)

            summary_rows.append({
                "tier": tier_name,
                "shift_um": spec["shift_um"],
                "tilt_deg": spec["tilt_deg"],
                "frontend": arch,
                "pupil_decenter_p50_mm": float(np.percentile(max_pupil_per_trial, 50)),
                "pupil_decenter_p95_mm": float(np.percentile(max_pupil_per_trial, 95)),
                "angle_err_p95_mrad": float(np.percentile(max_ang_per_trial, 95)),
                "roi_shift_p50_um": float(np.percentile(max_roi_per_trial, 50)),
                "roi_shift_p95_um": float(np.percentile(max_roi_per_trial, 95)),
                "inter_line_spread_p95_um": float(np.percentile(inter_line_spread_um, 95)),
                "as_radius_na0125_mm": float(0.0125 * EFL3_MM),
                "pupil_decenter_p95_frac_of_as": float(np.percentile(max_pupil_per_trial, 95) / (0.0125 * EFL3_MM)),
            })

            for i, w in enumerate(K8_LASER):
                per_line_rows.append({
                    "tier": tier_name,
                    "frontend": arch,
                    "wavelength_nm": float(w),
                    "pupil_decenter_p95_mm": float(np.percentile(pupil_decenter_mm[:, i], 95)),
                    "angle_err_p95_mrad": float(np.percentile(angle_err_mrad[:, i], 95)),
                    "roi_shift_p95_um": float(np.percentile(roi_shift_um[:, i], 95)),
                })

    return {
        "n_mc": int(n_mc),
        "nominal_fs_x_walkoff_span_mm": float(np.ptp(fs_nom_x)),
        "nominal_f1_x_walkoff_span_mm": float(np.ptp(f1_nom_x)),
        "summary": summary_rows,
        "per_line": per_line_rows,
    }


if __name__ == "__main__":
    import pandas as pd
    result = run_laser_combiner_audit()
    write_json(OUT_DIR/"m2_laser_combiner_audit.json", result)
    pd.DataFrame(result["summary"]).to_csv(OUT_DIR/"m2_laser_combiner_summary.csv",index=False)
    pd.DataFrame(result["per_line"]).to_csv(OUT_DIR/"m2_laser_combiner_per_line.csv",index=False)
    print(result["nominal_fs_x_walkoff_span_mm"],result["nominal_f1_x_walkoff_span_mm"],flush=True)
