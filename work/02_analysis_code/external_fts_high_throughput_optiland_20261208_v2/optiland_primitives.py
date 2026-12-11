"""Shared native Optiland 0.6.1 3D ray-tracing primitives and L2 self-tests
for the high-throughput external five-ROI Michelson FTS optical design.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import numpy as np
import pandas as pd

from optiland.optic import Optic
from optiland.rays import RealRays
from optiland.materials import IdealMaterial
from optiland.physical_apertures import OffsetRadialAperture, RadialAperture


ROOT = Path(__file__).resolve().parents[3]
EQ99X_CSV = ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv"
OAP_DATA_DIR = ROOT / "work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data"

ALPHA_45_RAD = np.deg2rad(45.0)
COS_45 = float(np.cos(ALPHA_45_RAD))
SIN_45 = float(np.sin(ALPHA_45_RAD))


def load_c79_indices() -> dict[float, float]:
    """Load frozen C79-80 refractive indices from OAP field metadata JSON files."""
    idx_map: dict[float, float] = {}
    for path in sorted(OAP_DATA_DIR.glob("field_*.json")):
        meta = json.loads(path.read_text(encoding="utf-8"))
        idx_map[round(float(meta["wavelength_nm"]), 6)] = float(meta["medium_index"])
    if not idx_map:
        raise FileNotFoundError(f"No field_*.json found under {OAP_DATA_DIR}")
    return idx_map


def load_eq99x_spectrum() -> dict:
    """Load digitized EQ-99X spectral radiance table and effective Gaussian area."""
    df = pd.read_csv(EQ99X_CSV)
    w_nm = df["wavelength_nm"].to_numpy(dtype=float)
    rad_w_mm2_sr_nm = df["approx_spectral_radiance_mW_mm2_sr_nm"].to_numpy(dtype=float) * 1e-3
    m_in = (w_nm >= 200.0) & (w_nm <= 600.0)
    l_inband_w_mm2_sr = float(np.trapz(rad_w_mm2_sr_nm[m_in], w_nm[m_in]))

    # EQ-99X datasheet nominal FWHM: 100 x 180 um -> 2D Gaussian 1-sigma & effective area
    sx_mm = 0.100 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    sy_mm = 0.180 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    a_src_eff_mm2 = float(2.0 * np.pi * sx_mm * sy_mm)

    return {
        "wavelength_nm": w_nm,
        "radiance_w_mm2_sr_nm": rad_w_mm2_sr_nm,
        "L_inband_w_mm2_sr": l_inband_w_mm2_sr,
        "sx_mm": sx_mm,
        "sy_mm": sy_mm,
        "A_src_eff_mm2": a_src_eff_mm2,
    }


def _norm(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=float)
    n = float(np.linalg.norm(v))
    if n <= 0.0:
        raise ValueError("Zero-length vector")
    return v / n


def build_orthonormal_frame(z_axis: np.ndarray, x_hint: np.ndarray | None = None) -> np.ndarray:
    """Return 3x3 matrix B whose columns are right-handed unit vectors [x_loc, y_loc, z_loc]."""
    z_loc = _norm(z_axis)
    if x_hint is None:
        x_hint = np.array([1.0, 0.0, 0.0]) if abs(z_loc[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x_proj = np.asarray(x_hint, dtype=float) - float(np.dot(x_hint, z_loc)) * z_loc
    if np.linalg.norm(x_proj) < 1e-12:
        x_hint = np.array([0.0, 1.0, 0.0]) if abs(z_loc[1]) < 0.9 else np.array([0.0, 0.0, 1.0])
        x_proj = x_hint - float(np.dot(x_hint, z_loc)) * z_loc
    x_loc = _norm(x_proj)
    y_loc = np.cross(z_loc, x_loc)
    B = np.column_stack([x_loc, y_loc, z_loc])
    if abs(np.linalg.det(B) - 1.0) > 1e-11:
        raise ValueError("Frame is not right-handed orthonormal")
    return B


@dataclass
class RayBundle:
    """Global 3D ray bundle in mm (coordinates/OPD in mm, wavelength in um for Optiland)."""
    x: np.ndarray
    y: np.ndarray
    z: np.ndarray
    L: np.ndarray
    M: np.ndarray
    N: np.ndarray
    opd: np.ndarray
    weight: np.ndarray
    alive: np.ndarray
    wavelength_um: float

    def copy(self) -> "RayBundle":
        return RayBundle(
            x=self.x.copy(),
            y=self.y.copy(),
            z=self.z.copy(),
            L=self.L.copy(),
            M=self.M.copy(),
            N=self.N.copy(),
            opd=self.opd.copy(),
            weight=self.weight.copy(),
            alive=self.alive.copy(),
            wavelength_um=float(self.wavelength_um),
        )

    @property
    def pos(self) -> np.ndarray:
        return np.column_stack([self.x, self.y, self.z])

    @property
    def dir(self) -> np.ndarray:
        return np.column_stack([self.L, self.M, self.N])

    def set_pos_dir(self, pos: np.ndarray, d: np.ndarray) -> None:
        self.x, self.y, self.z = pos[:, 0].copy(), pos[:, 1].copy(), pos[:, 2].copy()
        self.L, self.M, self.N = d[:, 0].copy(), d[:, 1].copy(), d[:, 2].copy()


def _to_local(pos: np.ndarray, d: np.ndarray, origin_g: np.ndarray, B: np.ndarray):
    return (pos - origin_g[None, :]) @ B, d @ B


def _to_global(pos_loc: np.ndarray, d_loc: np.ndarray, origin_g: np.ndarray, B: np.ndarray):
    return origin_g[None, :] + pos_loc @ B.T, d_loc @ B.T


def oap45_geometry(
    patch_center_global: np.ndarray,
    d_in_chief: np.ndarray,
    d_out_chief: np.ndarray,
    efl_mm: float,
    direction_mode: str,
) -> dict:
    """Compute exact 3D parent vertex, focus, and orthonormal frame for a 45-deg OAP."""
    patch_g = np.asarray(patch_center_global, dtype=float)
    din = _norm(d_in_chief)
    dout = _norm(d_out_chief)
    if abs(float(np.dot(din, dout)) + COS_45) > 1e-10:
        raise ValueError(
            f"45-deg OAP requires dot(din, dout) == -cos(45 deg) ({-COS_45:.6f}), "
            f"got {float(np.dot(din, dout)):.6f}"
        )

    f_p = efl_mm * (1.0 + COS_45) / 2.0
    x_patch = efl_mm * SIN_45

    if direction_mode == "focus_to_collimated":
        z_loc = -dout
        x_loc = (din - COS_45 * z_loc) / SIN_45
        focus_g = patch_g - efl_mm * din
    elif direction_mode == "collimated_to_focus":
        z_loc = din
        x_loc = (-dout - COS_45 * z_loc) / SIN_45
        focus_g = patch_g + efl_mm * dout
    else:
        raise ValueError(f"Unknown direction_mode: {direction_mode}")

    x_loc = _norm(x_loc)
    y_loc = _norm(np.cross(z_loc, x_loc))
    B = np.column_stack([x_loc, y_loc, z_loc])
    if np.linalg.norm(B.T @ B - np.eye(3)) > 1e-11:
        raise ValueError("OAP45 frame is not orthonormal")

    vertex_g = focus_g + f_p * z_loc
    # Surface normal at patch center pointing toward collimated/incident side (-z_loc wait: z_loc is normal toward focus side!)
    # For z = -(x^2+y^2)/(4 f_p), gradient of F = z + (x^2+y^2)/(4 f_p) is (x/(2 f_p), 0, +1).
    n_patch_loc = _norm(np.array([x_patch / (2.0 * f_p), 0.0, 1.0]))
    n_patch_g = B @ n_patch_loc
    return {
        "patch_global": patch_g,
        "focus_global": focus_g,
        "vertex_global": vertex_g,
        "B": B,
        "f_p": float(f_p),
        "x_patch": float(x_patch),
        "efl_mm": float(efl_mm),
        "normal_global": n_patch_g,
    }


def trace_oap45(
    bundle: RayBundle,
    patch_center_global: np.ndarray,
    d_in_chief: np.ndarray,
    d_out_chief: np.ndarray,
    efl_mm: float,
    clear_radius_mm: float,
    direction_mode: str,
) -> dict:
    """Trace bundle through a physical 45-deg OAP using native Optiland 0.6.1 conic surface."""
    geom = oap45_geometry(patch_center_global, d_in_chief, d_out_chief, efl_mm, direction_mode)
    B = geom["B"]
    vertex_g = geom["vertex_global"]
    f_p = geom["f_p"]
    x_patch = geom["x_patch"]

    o = Optic(name=f"OAP45_{direction_mode}")
    o.surfaces.add(index=0, z=-f_p)
    o.surfaces.add(
        index=1,
        z=0.0,
        radius=-2.0 * f_p,
        conic=-1.0,
        material="mirror",
        aperture=OffsetRadialAperture(clear_radius_mm, offset_x=x_patch),
    )

    pos_in_g = bundle.pos
    dir_in_g = bundle.dir
    pos_loc, dir_loc = _to_local(pos_in_g, dir_in_g, vertex_g, B)

    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {**geom, "hits_global": np.zeros((0, 3)), "n_alive": 0}

    rays = RealRays(
        x=pos_loc[idx_alive, 0],
        y=pos_loc[idx_alive, 1],
        z=pos_loc[idx_alive, 2],
        L=dir_loc[idx_alive, 0],
        M=dir_loc[idx_alive, 1],
        N=dir_loc[idx_alive, 2],
        intensity=np.ones(len(idx_alive), dtype=float),
        wavelength=np.full(len(idx_alive), bundle.wavelength_um, dtype=float),
    )
    rays.opd = np.zeros(len(idx_alive), dtype=float)
    o.surfaces[1].trace(rays)

    hits_loc = np.column_stack([rays.x, rays.y, rays.z])
    out_loc = np.column_stack([rays.L, rays.M, rays.N])
    opd_step = np.asarray(rays.opd, dtype=float)
    ray_alive = (np.asarray(rays.i) > 0.0) & np.isfinite(opd_step) & (opd_step > 0.0) & np.all(np.isfinite(hits_loc), axis=1)

    hits_g, out_g = _to_global(hits_loc, out_loc, vertex_g, B)
    pos_new = pos_in_g.copy()
    dir_new = dir_in_g.copy()
    pos_new[idx_alive[ray_alive]] = hits_g[ray_alive]
    dir_new[idx_alive[ray_alive]] = out_g[ray_alive]
    bundle.set_pos_dir(pos_new, dir_new)
    bundle.opd[idx_alive[ray_alive]] += opd_step[ray_alive]
    bundle.alive[idx_alive] = ray_alive

    return {
        **geom,
        "hits_global": hits_g[ray_alive],
        "n_alive": int(np.sum(bundle.alive)),
    }


def trace_flat_mirror(
    bundle: RayBundle,
    center_global: np.ndarray,
    normal_global: np.ndarray,
    clear_radius_mm: float | None = None,
) -> dict:
    """Trace bundle through a flat mirror using native Optiland surface."""
    center_g = np.asarray(center_global, dtype=float)
    B = build_orthonormal_frame(normal_global)

    o = Optic(name="FlatMirror")
    o.surfaces.add(index=0, z=-10.0)
    if clear_radius_mm is not None:
        o.surfaces.add(index=1, z=0.0, material="mirror", aperture=RadialAperture(clear_radius_mm))
    else:
        o.surfaces.add(index=1, z=0.0, material="mirror")

    pos_in_g = bundle.pos
    dir_in_g = bundle.dir
    pos_loc, dir_loc = _to_local(pos_in_g, dir_in_g, center_g, B)
    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {"hits_global": np.zeros((0, 3)), "n_alive": 0}

    rays = RealRays(
        x=pos_loc[idx_alive, 0],
        y=pos_loc[idx_alive, 1],
        z=pos_loc[idx_alive, 2],
        L=dir_loc[idx_alive, 0],
        M=dir_loc[idx_alive, 1],
        N=dir_loc[idx_alive, 2],
        intensity=np.ones(len(idx_alive), dtype=float),
        wavelength=np.full(len(idx_alive), bundle.wavelength_um, dtype=float),
    )
    rays.opd = np.zeros(len(idx_alive), dtype=float)
    o.surfaces[1].trace(rays)

    hits_loc = np.column_stack([rays.x, rays.y, rays.z])
    out_loc = np.column_stack([rays.L, rays.M, rays.N])
    opd_step = np.asarray(rays.opd, dtype=float)
    ray_alive = (np.asarray(rays.i) > 0.0) & np.isfinite(opd_step) & (opd_step >= -1e-9) & np.all(np.isfinite(hits_loc), axis=1)

    hits_g, out_g = _to_global(hits_loc, out_loc, center_g, B)
    pos_new = pos_in_g.copy()
    dir_new = dir_in_g.copy()
    pos_new[idx_alive[ray_alive]] = hits_g[ray_alive]
    dir_new[idx_alive[ray_alive]] = out_g[ray_alive]
    bundle.set_pos_dir(pos_new, dir_new)
    bundle.opd[idx_alive[ray_alive]] += opd_step[ray_alive]
    bundle.alive[idx_alive] = ray_alive

    return {"hits_global": hits_g[ray_alive], "n_alive": int(np.sum(bundle.alive))}


def trace_flat_plate(
    bundle: RayBundle,
    front_center_global: np.ndarray,
    normal_global: np.ndarray,
    thickness_mm: float,
    n_glass: float,
    clear_radius_mm: float | None = None,
    wedge_rad_x: float = 0.0,
) -> dict:
    """Trace bundle through a dielectric glass plate using native Optiland two-surface Optic."""
    center_g = np.asarray(front_center_global, dtype=float)
    B = build_orthonormal_frame(normal_global)

    # Local frame oriented so z_loc points in propagation direction (+z_loc into glass)
    pos_in_g = bundle.pos
    dir_in_g = bundle.dir
    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {"front_hits": np.zeros((0, 3)), "rear_hits": np.zeros((0, 3)), "n_alive": 0}

    # Ensure z_loc points along average incoming ray direction for clean sequential positive distance
    if float(np.mean(dir_in_g[idx_alive] @ B[:, 2])) < 0.0:
        B = build_orthonormal_frame(-B[:, 2], x_hint=B[:, 0])

    pos_loc, dir_loc = _to_local(pos_in_g, dir_in_g, center_g, B)

    o = Optic(name="GlassPlate")
    o.surfaces.add(index=0, z=-10.0)
    ap = RadialAperture(clear_radius_mm) if clear_radius_mm is not None else None
    o.surfaces.add(index=1, z=0.0, material=IdealMaterial(n=n_glass), aperture=ap)
    o.surfaces.add(index=2, z=thickness_mm, ry=wedge_rad_x, material="air", aperture=ap)

    rays = RealRays(
        x=pos_loc[idx_alive, 0],
        y=pos_loc[idx_alive, 1],
        z=pos_loc[idx_alive, 2],
        L=dir_loc[idx_alive, 0],
        M=dir_loc[idx_alive, 1],
        N=dir_loc[idx_alive, 2],
        intensity=np.ones(len(idx_alive), dtype=float),
        wavelength=np.full(len(idx_alive), bundle.wavelength_um, dtype=float),
    )
    rays.opd = np.zeros(len(idx_alive), dtype=float)
    o.surfaces[1].trace(rays)
    front_hits_loc = np.column_stack([rays.x.copy(), rays.y.copy(), rays.z.copy()])
    o.surfaces[2].trace(rays)
    rear_hits_loc = np.column_stack([rays.x, rays.y, rays.z])
    out_loc = np.column_stack([rays.L, rays.M, rays.N])
    opd_step = np.asarray(rays.opd, dtype=float)
    ray_alive = (np.asarray(rays.i) > 0.0) & np.isfinite(opd_step) & (opd_step > 0.0) & np.all(np.isfinite(rear_hits_loc), axis=1)

    front_g, _ = _to_global(front_hits_loc, out_loc, center_g, B)
    rear_g, out_g = _to_global(rear_hits_loc, out_loc, center_g, B)
    pos_new = pos_in_g.copy()
    dir_new = dir_in_g.copy()
    pos_new[idx_alive[ray_alive]] = rear_g[ray_alive]
    dir_new[idx_alive[ray_alive]] = out_g[ray_alive]
    bundle.set_pos_dir(pos_new, dir_new)
    bundle.opd[idx_alive[ray_alive]] += opd_step[ray_alive]
    bundle.alive[idx_alive] = ray_alive

    return {
        "front_hits": front_g[ray_alive],
        "rear_hits": rear_g[ray_alive],
        "n_alive": int(np.sum(bundle.alive)),
        "exit_center_global": center_g + thickness_mm * B[:, 2],
    }


def trace_plane_aperture(
    bundle: RayBundle,
    center_global: np.ndarray,
    normal_global: np.ndarray,
    radius_mm: float | None = None,
    x_hint: np.ndarray | None = None,
) -> dict:
    """Propagate rays to an arbitrary 3D plane and optionally clip by circular aperture."""
    center_g = np.asarray(center_global, dtype=float)
    B = build_orthonormal_frame(normal_global, x_hint=x_hint)

    pos_in_g = bundle.pos
    dir_in_g = bundle.dir
    pos_loc, dir_loc = _to_local(pos_in_g, dir_in_g, center_g, B)

    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {"local_xy": np.zeros((0, 2)), "local_dir": np.zeros((0, 3)), "n_alive": 0, "B": B}

    nz = dir_loc[idx_alive, 2]
    valid_nz = np.abs(nz) > 1e-12
    t = np.zeros(len(idx_alive), dtype=float)
    t[valid_nz] = -pos_loc[idx_alive[valid_nz], 2] / nz[valid_nz]
    hits_loc = pos_loc[idx_alive] + t[:, None] * dir_loc[idx_alive]
    ray_alive = valid_nz & np.isfinite(t) & (t >= -1e-6)
    if radius_mm is not None:
        ray_alive &= (hits_loc[:, 0] ** 2 + hits_loc[:, 1] ** 2) <= (radius_mm ** 2 + 1e-12)

    hits_g, _ = _to_global(hits_loc, dir_loc[idx_alive], center_g, B)
    pos_new = pos_in_g.copy()
    pos_new[idx_alive] = hits_g
    bundle.x, bundle.y, bundle.z = pos_new[:, 0], pos_new[:, 1], pos_new[:, 2]
    bundle.opd[idx_alive] += t
    bundle.alive[idx_alive] = ray_alive

    return {
        "local_xy": hits_loc[:, :2],
        "local_dir": dir_loc[idx_alive],
        "B": B,
        "n_alive": int(np.sum(bundle.alive)),
    }


def _run_unit_tests() -> dict:
    """Run L2 unit tests for 45-deg OAP bidirectional tracing, U vs Z pair, and glass plate."""
    results = {}

    # Test 1: Single 45-deg OAP bidirectional test (NA = 0.15)
    efl = 101.6
    patch = np.array([100.0, 0.0, 0.0])
    d_in = np.array([SIN_45, 0.0, COS_45])
    d_out = np.array([0.0, 0.0, -1.0])
    # Focus -> Collimated
    geom = oap45_geometry(patch, d_in, d_out, efl, "focus_to_collimated")
    focus = geom["focus_global"]
    u_perp = np.cross(d_in, np.array([0.0, 1.0, 0.0]))
    v_perp = np.array([0.0, 1.0, 0.0])
    angles = [(0.0, 0.0), (0.15, 0.0), (-0.15, 0.0), (0.0, 0.15), (0.0, -0.15)]
    dirs = np.array([d_in + a * u_perp + b * v_perp for a, b in angles], dtype=float)
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    b1 = RayBundle(
        x=np.full(5, focus[0]),
        y=np.full(5, focus[1]),
        z=np.full(5, focus[2]),
        L=dirs[:, 0],
        M=dirs[:, 1],
        N=dirs[:, 2],
        opd=np.zeros(5),
        weight=np.ones(5),
        alive=np.ones(5, dtype=bool),
        wavelength_um=0.4,
    )
    trace_oap45(b1, patch, d_in, d_out, efl, 25.0, "focus_to_collimated")
    trace_plane_aperture(b1, patch + 100.0 * d_out, d_out, radius_mm=None)
    dir_err_1 = float(np.max(np.linalg.norm(b1.dir - d_out[None, :], axis=1)))
    opd_ptp_1 = float(np.ptp(b1.opd))
    assert np.all(b1.alive) and dir_err_1 < 1e-14 and opd_ptp_1 < 1e-11, (dir_err_1, opd_ptp_1)

    # Collimated -> Focus
    d_in2 = np.array([0.0, 0.0, 1.0])
    d_out2 = -d_in
    r_pts = np.array([[0.0, 0.0], [10.0, 0.0], [-10.0, 0.0], [0.0, 10.0], [0.0, -10.0]])
    start_c = patch - 100.0 * d_in2
    b2 = RayBundle(
        x=start_c[0] + r_pts[:, 0],
        y=start_c[1] + r_pts[:, 1],
        z=np.full(5, start_c[2]),
        L=np.full(5, d_in2[0]),
        M=np.full(5, d_in2[1]),
        N=np.full(5, d_in2[2]),
        opd=np.zeros(5),
        weight=np.ones(5),
        alive=np.ones(5, dtype=bool),
        wavelength_um=0.4,
    )
    trace_oap45(b2, patch, d_in2, d_out2, efl, 25.0, "collimated_to_focus")
    trace_plane_aperture(b2, focus, d_out2, radius_mm=None)
    spot_err_2 = float(np.max(np.linalg.norm(b2.pos - focus[None, :], axis=1)))
    opd_ptp_2 = float(np.ptp(b2.opd))
    assert np.all(b2.alive) and spot_err_2 < 1e-12 and opd_ptp_2 < 1e-11, (spot_err_2, opd_ptp_2)
    results["oap45_bidirectional"] = {
        "dir_err": dir_err_1,
        "spot_err_mm": spot_err_2,
        "opd_ptp_fc_mm": opd_ptp_1,
        "opd_ptp_cf_mm": opd_ptp_2,
    }

    # Test 2: Matched 1:1 45-deg OAP pair (EFL = 152.4 mm) Z-config vs U-config at field (0.35, 0.35) mm, NA=0.015
    efl_pair = 152.4
    p_obj = np.array([0.0, 0.0, 0.0])
    d_obj = np.array([0.0, 0.0, 1.0])
    p_oapA = p_obj + efl_pair * d_obj
    # OAP A folds by 135 deg in x-z plane -> collimated along (-sin45, 0, -cos45)?
    # Better: choose d_col = (+sin45, 0, -cos45)! Check dot(d_obj, d_col) = -cos(45)!
    d_col = np.array([SIN_45, 0.0, -COS_45])
    p_oapB = p_oapA + 300.0 * d_col
    # Two choices for d_img:
    # Choice Z (anti-symmetric, opposite fold side): d_img = (0, 0, -1) -> dot(d_col, d_img) = +cos45? NO!
    # We need dot(d_col, d_img) == -cos(45)! Let's solve in x-z plane: d_col is at angle (180-45)=135 deg from +z (dir (+sin45, 0, -cos45)).
    # Turning back by +/-135 deg from d_col gives two directions:
    # 1) d_img_Z = (0, 0, +1) -> dot(d_col, d_img_Z) = -cos(45)!! Wait: Z continues forward along +z!
    # 2) d_img_U: fold to the SAME side! Angle of d_col is +135 deg from +z toward +x; adding +135 deg gives 270 deg -> (-1, 0, 0)!
    # Check dot(d_col, (-1, 0, 0)) = -sin45 = -cos45!
    pair_res = {}
    for cfg_name, d_img in [("Z_anti_symmetric", np.array([0.0, 0.0, 1.0])), ("U_symmetric", np.array([-1.0, 0.0, 0.0]))]:
        # Sample disk of NA=0.015 at off-axis field (0.35, 0.35) mm in object plane (perpendicular to d_obj)
        n_ang = 81
        g = np.linspace(-1.0, 1.0, 11)
        gx, gy = np.meshgrid(g, g)
        m = gx**2 + gy**2 <= 1.0
        ux, uy = 0.015 * gx[m], 0.015 * gy[m]
        uz = np.sqrt(1.0 - ux**2 - uy**2)
        nr = len(ux)
        b = RayBundle(
            x=np.full(nr, 0.35),
            y=np.full(nr, 0.35),
            z=np.zeros(nr),
            L=ux,
            M=uy,
            N=uz,
            opd=np.zeros(nr),
            weight=np.ones(nr),
            alive=np.ones(nr, dtype=bool),
            wavelength_um=0.4,
        )
        trace_oap45(b, p_oapA, d_obj, d_col, efl_pair, 20.0, "focus_to_collimated")
        trace_oap45(b, p_oapB, d_col, d_img, efl_pair, 20.0, "collimated_to_focus")
        p_img_nom = p_oapB + efl_pair * d_img
        plane = trace_plane_aperture(b, p_img_nom, d_img, radius_mm=None, x_hint=np.array([1.0, 0.0, 0.0]) if abs(d_img[0]) < 0.9 else np.array([0.0, 0.0, -1.0]))
        xy = plane["local_xy"]
        cent = xy.mean(axis=0)
        rms_um = float(np.sqrt(np.mean(np.sum((xy - cent) ** 2, axis=1))) * 1000.0)
        pair_res[cfg_name] = {"alive": int(np.sum(b.alive)), "centroid_mm": cent.tolist(), "rms_spot_um": rms_um}
    results["u_vs_z_oap_pair"] = pair_res

    # Test 3: Parallel plate 3 mm C79-80 at 45 deg
    idx = load_c79_indices()
    n400 = idx[400.0]
    th = np.deg2rad(45.0)
    b3 = RayBundle(
        x=np.array([0.0]),
        y=np.array([0.0]),
        z=np.array([-10.0]),
        L=np.array([np.sin(th)]),
        M=np.array([0.0]),
        N=np.array([np.cos(th)]),
        opd=np.zeros(1),
        weight=np.ones(1),
        alive=np.ones(1, dtype=bool),
        wavelength_um=0.4,
    )
    trace_flat_plate(b3, np.array([0.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]), 3.0, n400, 20.0)
    th_t = np.arcsin(np.sin(th) / n400)
    x_exact = 10.0 * np.tan(th) + 3.0 * np.tan(th_t)
    opd_exact = 10.0 / np.cos(th) + n400 * 3.0 / np.cos(th_t)
    assert abs(b3.x[0] - x_exact) < 1e-12 and abs(b3.opd[0] - opd_exact) < 1e-12
    results["plate_45deg_check"] = {
        "n400": n400,
        "x_diff_mm": float(abs(b3.x[0] - x_exact)),
        "opd_diff_mm": float(abs(b3.opd[0] - opd_exact)),
    }
    return results


if __name__ == "__main__":
    result = json.dumps(_run_unit_tests(), indent=2)
    output = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2"
    output.mkdir(parents=True, exist_ok=True)
    (output / "optiland_primitives_verification.json").write_text(result + "\n", encoding="utf-8")
    print(result)
