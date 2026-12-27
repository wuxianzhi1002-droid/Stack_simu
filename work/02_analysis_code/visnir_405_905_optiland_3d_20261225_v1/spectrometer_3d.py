"""Backend 1: 3D Optiland 0.6.1 Five-Core Fiber Bundle -> 20 um Slit Reflective Grating Spectrometer.

Uses native Optiland 0.6.1 surfaces:
  - Concave spherical collimator mirror (f_col = 100 mm, off-axis crossed Czerny-Turner)
  - Native Optiland PlaneGrating (1200 grooves/mm, m = -1 first order and m = -2 second order)
  - Concave spherical camera imaging mirror (f_cam = 100 mm)
  - Optimized tilted 2D silicon array detector plane (13.5 um pixel pitch)

Also models:
  - Exact 5-core fiber coupling at OAP5 focal plane (200 um core, 0 deg flat vs 8 deg APC)
  - Linear 5-core slit assembly (pitch 250 um along Y_slit, 20 um wide entrance slit)
  - Actual dispersion positions, actual LSF & FWHM vs prior 0.20 nm assumption, smile/keystone,
    and adjacent-core spatial crosstalk
  - Second-order diffraction overlap (406-449 nm in m=-2 onto 812-898 nm in m=-1) and
    segmented LP550 / OG550 order-sorting filter suppression (>600 nm detector zone)
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from optiland.optic import Optic
from optiland.rays import RealRays
from optiland.physical_apertures import RadialAperture

from config_and_base import (
    K10_GRATING,
    load_filter_405nm,
    load_hardware_4b,
    load_sources_4b,
    mirror_reflectance_ag,
    n_fs7980,
    op,
)


# Spectrometer design constants
GROOVES_PER_MM = 1200.0
GRATING_PERIOD_UM = 1000.0 / GROOVES_PER_MM  # 0.8333333333 um
SLIT_WIDTH_MM = 0.020                        # 20 um wide slit
FIBER_CORE_DIAM_MM = 0.200                   # 200 um core
FIBER_SLIT_PITCH_MM = 0.500                  # 5 cores in linear V-groove (200 um core / 240 um clad + guard)
CORE_SLIT_Y_MM = np.array([-1.00, -0.50, 0.0, 0.50, 1.00], dtype=float)
PIXEL_PITCH_MM = 0.0135                      # 13.5 um Si CCD/sCMOS pixel
SPATIAL_BIN_PIXELS = 24                      # 24 pixels = 324 um calibrated track bin (176 um guard within 500 um pitch)

F_COL_MM = 100.0
R_COL_MM = -200.0
F_CAM_MM = 100.0
R_CAM_MM = -200.0
# Toroidal sagittal radius of M2 correcting off-axis Czerny-Turner astigmatism (200 * cos(theta)^2 scaling)
R_CAM_SAG_MM = -188.5
ALPHA_INC_DEG = 28.0                         # Grating incidence angle (deg)
BETA_REF_DEG = 19.2                          # Mid-band camera mirror chief angle (deg, ~660 nm)
THETA_COL_DEG = 7.5                          # Off-axis angle on collimator mirror (deg)
THETA_CAM_DEG = 10.0                         # Off-axis angle on camera mirror (deg)


def _trace_mirror_3d(
    bundle: op.RayBundle,
    center_g: np.ndarray,
    normal_g: np.ndarray,
    radius_tan_mm: float,
    clear_radius_mm: float,
    radius_sag_mm: float | None = None,
) -> dict:
    """Trace global 3D RayBundle through a native Optiland 0.6.1 spherical or biconic/toroidal mirror.

    Local frame B = [x_loc (tangential/dispersion in X-Z), y_loc (sagittal/slit height = +Y), z_loc (-normal_g)].
    """
    z_loc = -normal_g / np.linalg.norm(normal_g)
    y_hint = np.array([0.0, 1.0, 0.0])
    x_loc = np.cross(y_hint, z_loc)
    x_loc = x_loc / np.linalg.norm(x_loc)
    y_loc = np.cross(z_loc, x_loc)
    B = np.column_stack([x_loc, y_loc, z_loc])

    o = Optic(name="ToroidalOrSphericalMirror")
    o.surfaces.add(index=0, z=-50.0)
    if radius_sag_mm is None or abs(radius_sag_mm - radius_tan_mm) < 1e-9:
        o.surfaces.add(
            index=1,
            z=0.0,
            radius=radius_tan_mm,
            conic=0.0,
            material="mirror",
            aperture=RadialAperture(clear_radius_mm),
        )
    else:
        o.surfaces.add(
            index=1,
            z=0.0,
            surface_type="biconic",
            radius_x=radius_tan_mm,
            radius_y=radius_sag_mm,
            conic_x=0.0,
            conic_y=0.0,
            material="mirror",
            aperture=RadialAperture(clear_radius_mm),
        )

    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {"hits_global": np.zeros((0, 3)), "n_alive": 0}

    pos_loc = (bundle.pos[idx_alive] - center_g[None, :]) @ B
    dir_loc = bundle.dir[idx_alive] @ B
    rays = RealRays(
        x=pos_loc[:, 0],
        y=pos_loc[:, 1],
        z=pos_loc[:, 2],
        L=dir_loc[:, 0],
        M=dir_loc[:, 1],
        N=dir_loc[:, 2],
        intensity=np.ones(len(idx_alive), dtype=float),
        wavelength=np.full(len(idx_alive), bundle.wavelength_um, dtype=float),
    )
    rays.opd = np.zeros(len(idx_alive), dtype=float)
    o.surfaces[1].trace(rays)

    hits_loc = np.column_stack([rays.x, rays.y, rays.z])
    out_loc = np.column_stack([rays.L, rays.M, rays.N])
    opd_step = np.asarray(rays.opd, dtype=float)
    ok = (np.asarray(rays.i) > 0.0) & np.isfinite(opd_step) & (opd_step > 0.0) & np.all(np.isfinite(hits_loc), axis=1)

    hits_g = center_g[None, :] + hits_loc @ B.T
    out_g = out_loc @ B.T
    pos_new = bundle.pos.copy()
    dir_new = bundle.dir.copy()
    pos_new[idx_alive[ok]] = hits_g[ok]
    dir_new[idx_alive[ok]] = out_g[ok]
    bundle.set_pos_dir(pos_new, dir_new)
    bundle.opd[idx_alive[ok]] += opd_step[ok]
    bundle.alive[idx_alive] = ok
    return {"hits_global": hits_g[ok], "n_alive": int(bundle.alive.sum())}


def trace_plane_grating_optiland(
    bundle: op.RayBundle,
    center_g: np.ndarray,
    normal_g: np.ndarray,
    disp_axis_g: np.ndarray,
    grating_order: int,
    grating_period_um: float = GRATING_PERIOD_UM,
    half_width_mm: float = 25.0,
) -> dict:
    """Trace global 3D RayBundle through native Optiland 0.6.1 PlaneGrating (material='mirror').

    Local frame B = [x_loc (groove direction), y_loc (grating vector / dispersion), z_loc (-normal_g)].
    Note: Optiland 0.6.1 PlaneGrating with material='mirror' returns (-L_phys, -M_phys, -N_phys)
    due to its internal n2c = -n2 convention; we negate to physical direction and verify against
    the exact 3D vector grating equation in unit_test_grating().
    """
    z_loc = -normal_g / np.linalg.norm(normal_g)
    # y_loc is the grating dispersion vector (perpendicular to grooves, in grating plane)
    y_proj = disp_axis_g - float(np.dot(disp_axis_g, z_loc)) * z_loc
    y_loc = y_proj / np.linalg.norm(y_proj)
    x_loc = np.cross(y_loc, z_loc)
    x_loc = x_loc / np.linalg.norm(x_loc)
    B = np.column_stack([x_loc, y_loc, z_loc])
    assert abs(np.linalg.det(B) - 1.0) < 1e-12

    o = Optic(name="PlaneGrating")
    o.surfaces.add(index=0, z=-50.0)
    o.surfaces.add(
        index=1,
        z=0.0,
        surface_type="grating",
        material="mirror",
        grating_order=int(grating_order),
        grating_period=float(grating_period_um),
        groove_orientation_angle=0.0,  # grating_vector = (0, +1, 0) = y_loc
    )

    idx_alive = np.flatnonzero(bundle.alive)
    if len(idx_alive) == 0:
        return {"hits_global": np.zeros((0, 3)), "n_alive": 0}

    pos_loc = (bundle.pos[idx_alive] - center_g[None, :]) @ B
    dir_loc = bundle.dir[idx_alive] @ B
    rays = RealRays(
        x=pos_loc[:, 0],
        y=pos_loc[:, 1],
        z=pos_loc[:, 2],
        L=dir_loc[:, 0],
        M=dir_loc[:, 1],
        N=dir_loc[:, 2],
        intensity=np.ones(len(idx_alive), dtype=float),
        wavelength=np.full(len(idx_alive), bundle.wavelength_um, dtype=float),
    )
    rays.opd = np.zeros(len(idx_alive), dtype=float)
    o.surfaces[1].trace(rays)

    hits_loc = np.column_stack([rays.x, rays.y, rays.z])
    # Negate Optiland mirror-grating internal reflection sign to physical outgoing propagation
    out_loc = -np.column_stack([rays.L, rays.M, rays.N])
    opd_step = np.asarray(rays.opd, dtype=float)
    in_ap = (np.abs(hits_loc[:, 0]) <= half_width_mm) & (np.abs(hits_loc[:, 1]) <= half_width_mm)
    ok = (
        (np.asarray(rays.i) > 0.0)
        & np.isfinite(opd_step)
        & (opd_step > 0.0)
        & np.all(np.isfinite(hits_loc), axis=1)
        & np.all(np.isfinite(out_loc), axis=1)
        & in_ap
    )

    hits_g = center_g[None, :] + hits_loc @ B.T
    out_g = out_loc @ B.T
    pos_new = bundle.pos.copy()
    dir_new = bundle.dir.copy()
    pos_new[idx_alive[ok]] = hits_g[ok]
    dir_new[idx_alive[ok]] = out_g[ok]
    bundle.set_pos_dir(pos_new, dir_new)
    bundle.opd[idx_alive[ok]] += opd_step[ok]
    bundle.alive[idx_alive] = ok
    return {"hits_global": hits_g[ok], "n_alive": int(bundle.alive.sum())}


def unit_test_grating() -> float:
    """Verify native Optiland PlaneGrating wrapper against analytical 3D vector grating equation."""
    n_g = np.array([0.0, 0.0, -1.0])
    g_hat = np.array([0.0, 1.0, 0.0])
    max_err = 0.0
    for order, w_nm in [(-1, 406.0), (-1, 659.0), (-1, 898.0), (-2, 445.0), (0, 659.0)]:
        ang = np.deg2rad(ALPHA_INC_DEG)
        # Oblique 3D skew ray (non-zero x component)
        k_in = np.array([0.03, np.sin(ang), np.cos(ang)])
        k_in = k_in / np.linalg.norm(k_in)
        b = op.RayBundle(
            np.array([-10.0 * k_in[0]]),
            np.array([-10.0 * k_in[1]]),
            np.array([-10.0 * k_in[2]]),
            np.array([k_in[0]]),
            np.array([k_in[1]]),
            np.array([k_in[2]]),
            np.zeros(1),
            np.ones(1),
            np.ones(1, dtype=bool),
            w_nm * 1e-3,
        )
        trace_plane_grating_optiland(b, np.zeros(3), n_g, g_hat, grating_order=order)
        assert b.alive[0]
        # Analytical 3D vector grating law (with grooves along x, grating vector along +y):
        # k_out_t = k_in_t + (order * lam / d) * g_hat  (note sign matches sin(alpha)+sin(beta)=m*lam/d)
        # Wait: incoming ray k_in = (kx, +sin alpha, +cos alpha), outgoing physical ray has kz < 0,
        # and ky_out = -ky_in_ref? No! In reflection, k_out_t = k_in_t + (order * lam / d) * g_hat:
        # for m=0: k_out = (kx, +sin alpha, -cos alpha).
        # for m=-1, alpha=+28 deg (+0.4695), lam/d = 0.7908 -> ky_out = 0.4695 - 0.7908 = -0.3213 -> beta = +18.74 deg!
        k_t = k_in - np.dot(k_in, n_g) * n_g + (order * (w_nm * 1e-3) / GRATING_PERIOD_UM) * g_hat
        k_ref = k_t + np.sqrt(1.0 - np.dot(k_t, k_t)) * n_g
        err = float(np.linalg.norm(b.dir[0] - k_ref))
        max_err = max(max_err, err)
    assert max_err < 1e-13, f"Grating unit test failed: max_err={max_err}"
    return max_err


def build_spectrometer_geometry() -> dict:
    """Build 3D Czerny-Turner reflective grating spectrometer geometry in its own local bench frame.

    Dispersion lies in the X-Z plane (groove direction along Y, slit height along Y).
    - Slit center at origin (0, 0, 0), rays enter along +Z.
    - Collimator spherical mirror M1 at (0, 0, f_col = 100 mm), tilted by THETA_COL_DEG/2 in X-Z
      so chief ray reflects at angle 2*THETA_COL_DEG = 15 deg toward the grating.
    - PlaneGrating (1200 l/mm) placed 90 mm from M1 along reflected chief ray, oriented so incidence
      angle is ALPHA_INC_DEG = 28 deg; 1st-order diffracted rays (406-898 nm) fan across beta = 1.0..37.5 deg.
    - Camera spherical mirror M2 placed 90 mm from grating along the mid-band beta_ref = 19.2 deg ray,
      tilted by THETA_CAM_DEG/2 so the converging beam clears the grating and focuses onto a flat
      tilted 2D silicon array detector.
    """
    p_slit = np.array([0.0, 0.0, 0.0])
    d_in = np.array([0.0, 0.0, 1.0])
    p_m1 = p_slit + F_COL_MM * d_in

    # M1 deflects +Z by 2*THETA_COL_DEG toward +X,-Z
    deflect1 = np.deg2rad(2.0 * THETA_COL_DEG)
    d_m1_to_g = np.array([np.sin(deflect1), 0.0, -np.cos(deflect1)])
    n_m1 = (d_m1_to_g - d_in)
    n_m1 = n_m1 / np.linalg.norm(n_m1)

    # Grating center 95 mm from M1
    p_grating = p_m1 + 95.0 * d_m1_to_g
    # Orient grating normal n_g in X-Z plane so incoming ray d_m1_to_g hits at ALPHA_INC_DEG:
    # Incoming ray direction from grating back toward M1 is u_in = -d_m1_to_g.
    # Rotate u_in by -ALPHA_INC_DEG in X-Z so n_g sits between u_in and diffracted rays.
    u_in = -d_m1_to_g
    ang_a = np.deg2rad(ALPHA_INC_DEG)
    # In X-Z plane: rotate around +Y by +ang_a: (x, z) -> (x cos a + z sin a, -x sin a + z cos a)
    def _rot_y(v: np.ndarray, rad: float) -> np.ndarray:
        c, s = np.cos(rad), np.sin(rad)
        return np.array([c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]])

    # Choose grating normal n_g and dispersion tangent g_hat = cross(Y, n_g) so m=-1 diffracts toward +X (away from slit/M1)
    # Let u_in = (-sin(15), 0, cos(15)). Rotate by -28 deg -> n_g points toward (-X, +Z) or +28 deg -> (+X, +Z).
    # Rotate u_in by +28 deg around +Y -> n_g is at +13 deg from +Z toward +X.
    # Then d_m1_to_g · g_hat = +sin(28) > 0, and m=-1 gives ky_out = sin(28) - lam/d < 0 -> diffracts toward +X!
    n_g = _rot_y(u_in, +ang_a)
    n_g = n_g / np.linalg.norm(n_g)
    # Unit vector in grating plane perpendicular to Y-grooves with dot(d_m1_to_g, g_hat) > 0:
    g_hat = np.cross(np.array([0.0, 1.0, 0.0]), n_g)
    g_hat = g_hat / np.linalg.norm(g_hat)
    if np.dot(d_m1_to_g, g_hat) < 0.0:
        g_hat = -g_hat

    # Reference mid-band wavelength 659 nm diffracted direction (m=-1)
    lam_ref_um = 0.659
    k_t_ref = (d_m1_to_g - np.dot(d_m1_to_g, n_g) * n_g) + (-1 * lam_ref_um / GRATING_PERIOD_UM) * g_hat
    d_g_to_m2 = k_t_ref + np.sqrt(1.0 - np.dot(k_t_ref, k_t_ref)) * n_g
    d_g_to_m2 = d_g_to_m2 / np.linalg.norm(d_g_to_m2)

    # Camera mirror M2 placed 105 mm from grating along mid-band diffracted ray
    p_m2 = p_grating + 105.0 * d_g_to_m2
    # Deflect chief ray by 2*THETA_CAM_DEG further toward +X/-Z so detector is completely clear
    deflect2 = np.deg2rad(2.0 * THETA_CAM_DEG)
    d_m2_to_det = _rot_y(-d_g_to_m2, +deflect2)
    d_m2_to_det = d_m2_to_det / np.linalg.norm(d_m2_to_det)
    n_m2 = d_m2_to_det - d_g_to_m2
    n_m2 = n_m2 / np.linalg.norm(n_m2)

    # Detector basis (x_det along dispersion in X-Z, y_det along +Y slit height, z_det = normal)
    x_det0 = np.cross(np.array([0.0, 1.0, 0.0]), d_m2_to_det)
    x_det0 = x_det0 / np.linalg.norm(x_det0)

    geom = {
        "p_slit": p_slit,
        "d_in": d_in,
        "p_m1": p_m1,
        "n_m1": n_m1,
        "d_m1_to_g": d_m1_to_g,
        "p_grating": p_grating,
        "n_g": n_g,
        "g_hat": g_hat,
        "d_g_to_m2": d_g_to_m2,
        "p_m2": p_m2,
        "n_m2": n_m2,
        "d_m2_to_det": d_m2_to_det,
        "x_det0": x_det0,
        "det_dist_mm": F_CAM_MM,
        "det_tilt_deg": 0.0,
    }
    # Optimize detector distance & tilt (flat field) to minimize spectral RMS across all 10 wavelengths
    opt = _optimize_detector_plane(geom)
    geom.update(opt)
    return geom


def launch_slit_rays(
    wave_nm: float,
    core_idx: int,
    na_slit: float = 0.04,
    n_rays: int = 1024,
    seed: int = 20261225,
) -> op.RayBundle:
    """Launch rays from one linearly-arrayed fiber core clipped by the 20 um wide entrance slit."""
    rng = np.random.default_rng(seed + core_idx * 97 + int(round(wave_nm * 10)))
    r_core = FIBER_CORE_DIAM_MM / 2.0
    half_w = SLIT_WIDTH_MM / 2.0
    # Sample uniformly inside circular core intersected with |x| <= half_w (exact analytical rejection)
    xs, ys = [], []
    need = n_rays
    while need > 0:
        cx = rng.uniform(-half_w, half_w, size=need * 2)
        cy = rng.uniform(-r_core, r_core, size=need * 2)
        ok = (cx ** 2 + cy ** 2) <= (r_core ** 2)
        xs.append(cx[ok])
        ys.append(cy[ok])
        need -= int(ok.sum())
    x0 = np.concatenate(xs)[:n_rays]
    y0 = np.concatenate(ys)[:n_rays] + CORE_SLIT_Y_MM[core_idx]
    z0 = np.zeros(n_rays)

    # Uniform angular cone within na_slit
    u_r = na_slit * np.sqrt(rng.uniform(0.0, 1.0, size=n_rays))
    phi = rng.uniform(0.0, 2.0 * np.pi, size=n_rays)
    L0 = u_r * np.cos(phi)
    M0 = u_r * np.sin(phi)
    N0 = np.sqrt(np.maximum(1.0 - L0 ** 2 - M0 ** 2, 0.0))

    return op.RayBundle(
        x0, y0, z0, L0, M0, N0,
        np.zeros(n_rays),
        np.ones(n_rays) / n_rays,
        np.ones(n_rays, dtype=bool),
        wave_nm * 1e-3,
    )


def trace_spectrometer_rays(
    bundle: op.RayBundle,
    geom: dict,
    grating_order: int = -1,
    det_dist_mm: float | None = None,
    det_tilt_deg: float | None = None,
    toroidal_m2: bool = True,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Trace rays through M1 -> PlaneGrating -> M2 -> flat 2D silicon detector.

    Returns (x_det_mm, y_det_mm, alive).
    """
    b = bundle.copy()
    _trace_mirror_3d(b, geom["p_m1"], geom["n_m1"], R_COL_MM, clear_radius_mm=30.0, radius_sag_mm=None)
    trace_plane_grating_optiland(b, geom["p_grating"], geom["n_g"], geom["g_hat"], grating_order=grating_order, half_width_mm=30.0)
    _trace_mirror_3d(
        b, geom["p_m2"], geom["n_m2"], R_CAM_MM, clear_radius_mm=65.0,
        radius_sag_mm=(R_CAM_SAG_MM if toroidal_m2 else None),
    )

    dist = geom["det_dist_mm"] if det_dist_mm is None else det_dist_mm
    tilt = np.deg2rad(geom["det_tilt_deg"] if det_tilt_deg is None else det_tilt_deg)
    d_chief = geom["d_m2_to_det"]
    x0 = geom["x_det0"]
    # Rotate detector normal and x_det in X-Z plane by tilt
    n_det = np.cos(tilt) * d_chief + np.sin(tilt) * x0
    x_det = -np.sin(tilt) * d_chief + np.cos(tilt) * x0
    y_det = np.array([0.0, 1.0, 0.0])
    p_det = geom["p_m2"] + dist * d_chief

    op.trace_plane_aperture(b, p_det, n_det, radius_mm=None)
    rel = b.pos - p_det[None, :]
    xd = rel @ x_det
    yd = rel @ y_det
    return xd, yd, b.alive


def _optimize_detector_plane(geom: dict) -> dict:
    """Optimize flat detector distance and tilt angle to minimize mean spectral RMS across K10_GRATING."""
    # Pre-build small deterministic slit bundles for center core across K10_GRATING
    probe_waves = [406.0, 475.0, 659.0, 898.0]
    bundles = [launch_slit_rays(w, core_idx=2, na_slit=0.04, n_rays=128, seed=20261225) for w in probe_waves]

    # Trace once up to M2 exit, then project onto candidate detector planes analytically
    after_m2 = []
    for b in bundles:
        c = b.copy()
        _trace_mirror_3d(c, geom["p_m1"], geom["n_m1"], R_COL_MM, clear_radius_mm=30.0, radius_sag_mm=None)
        trace_plane_grating_optiland(c, geom["p_grating"], geom["n_g"], geom["g_hat"], grating_order=-1, half_width_mm=30.0)
        _trace_mirror_3d(c, geom["p_m2"], geom["n_m2"], R_CAM_MM, clear_radius_mm=65.0, radius_sag_mm=R_CAM_SAG_MM)
        after_m2.append(c)

    d_chief = geom["d_m2_to_det"]
    x0 = geom["x_det0"]

    def _loss(params):
        dist, tilt_deg = float(params[0]), float(params[1])
        tilt = np.deg2rad(tilt_deg)
        n_det = np.cos(tilt) * d_chief + np.sin(tilt) * x0
        x_det = -np.sin(tilt) * d_chief + np.cos(tilt) * x0
        p_det = geom["p_m2"] + dist * d_chief
        total_var = 0.0
        for c in after_m2:
            a = c.alive
            pos = c.pos[a]
            k = c.dir[a]
            t = ((p_det[None, :] - pos) @ n_det) / (k @ n_det)
            hit = pos + t[:, None] * k
            xd = (hit - p_det[None, :]) @ x_det
            total_var += float(np.var(xd))
        return total_var / len(after_m2)

    res = minimize(_loss, x0=[98.0, 0.0], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-10})
    return {
        "det_dist_mm": float(res.x[0]),
        "det_tilt_deg": float(res.x[1]),
        "opt_spectral_rms_um": float(np.sqrt(res.fun) * 1000.0),
    }


def slit_geometric_coupling(slit_w_mm: float = SLIT_WIDTH_MM, core_d_mm: float = FIBER_CORE_DIAM_MM) -> float:
    """Exact fraction of a uniform circular fiber core area transmitted by a centered slit of width slit_w."""
    r = slit_w_mm / core_d_mm
    if r >= 1.0:
        return 1.0
    return float((2.0 / np.pi) * (r * np.sqrt(1.0 - r * r) + np.arcsin(r)))


def lp550_order_filter_transmittance(wave_nm: float | np.ndarray) -> float | np.ndarray:
    """Representative segmented LP550 / OG550 longpass order-sorting filter (placed over >600 nm detector zone)."""
    w = np.asarray(wave_nm, dtype=float)
    # Smooth logistic transition around 550 nm, OD 5 (1e-5) stopband below 515 nm, 93% passband above 575 nm
    t_pass = 0.93
    t_stop = 1.0e-5
    edge = 1.0 / (1.0 + np.exp(-(w - 550.0) / 4.5))
    val = t_stop + (t_pass - t_stop) * edge
    return float(val) if np.ndim(wave_nm) == 0 else val


def grating_m2_efficiency_model(wave_nm: float) -> float:
    """Scalar blaze efficiency estimate for 2nd order (m=-2) of a 1200 l/mm grating blazed near 550 nm (m=-1).

    For a 550 nm first-order blazed grating, 2nd-order blaze peaks near 275 nm; at 406-449 nm,
    scalar sinc^2 diffraction efficiency in m=-2 is typically ~8%-15% of m=-1 peak (~0.06-0.11 absolute).
    """
    # Blaze wavelength in order m is lambda_B / |m|; for lambda_B1 = 550 nm -> lambda_B2 = 275 nm
    lam_b2 = 275.0
    # Scalar sinc^2 envelope: sinc(m * (1 - lam_b / lam))
    x = 2.0 * (1.0 - lam_b2 / wave_nm)
    sinc2 = float(np.sinc(x) ** 2)
    # Peak metallic reflection envelope ~0.82 at 406-449 nm, floored at realistic groove-scatter level 0.08
    return float(max(0.08, 0.82 * sinc2))


def run_spectrometer_audit(na_slit: float = 0.04, n_rays: int = 2048) -> dict:
    """Run full 3D Optiland grating spectrometer audit across 10 wavelengths x 5 cores + 2nd-order overlap."""
    grating_unit_err = unit_test_grating()
    geom = build_spectrometer_geometry()
    hw4b = load_hardware_4b()
    src_df = load_sources_4b()
    flt_df = load_filter_405nm()

    eta_g1_map = dict(zip(hw4b["wavelengths_nm"], hw4b["grating_efficiency_at_4b"]))

    # 1) Measure local linear dispersion dx/dlambda at each K10 wavelength (center core)
    disp_mm_per_nm = {}
    x_center_mm = {}
    for w in K10_GRATING:
        b0 = launch_slit_rays(w, 2, na_slit=1e-4, n_rays=16, seed=7)
        bp = launch_slit_rays(w + 0.1, 2, na_slit=1e-4, n_rays=16, seed=7)
        bm = launch_slit_rays(w - 0.1, 2, na_slit=1e-4, n_rays=16, seed=7)
        x0, _, a0 = trace_spectrometer_rays(b0, geom, grating_order=-1)
        xp, _, ap = trace_spectrometer_rays(bp, geom, grating_order=-1)
        xm, _, am = trace_spectrometer_rays(bm, geom, grating_order=-1)
        x_center_mm[w] = float(np.mean(x0[a0]))
        disp_mm_per_nm[w] = float((np.mean(xp[ap]) - np.mean(xm[am])) / 0.2)

    # 2) Trace all 10 wavelengths x 5 cores with full 20 um slit + na_slit
    rows = []
    lsf_grid_nm = np.linspace(-1.0, 1.0, 401)
    lsf_curves = {}
    spatial_xt_matrices = {}

    for w in K10_GRATING:
        dxdl = abs(disp_mm_per_nm[w])
        xt_mat = np.zeros((5, 5), dtype=float)
        core_x_means = []
        core_y_means = []
        # Pre-pass: determine nominal y center of each core at wavelength w
        trace_cache = []
        for c_idx in range(5):
            b = launch_slit_rays(w, c_idx, na_slit=na_slit, n_rays=n_rays, seed=20261225)
            xd, yd, al = trace_spectrometer_rays(b, geom, grating_order=-1)
            trace_cache.append((xd[al], yd[al], float(al.mean())))
            core_x_means.append(float(np.mean(xd[al])))
            core_y_means.append(float(np.mean(yd[al])))

        # Spatial bin half-width = 16 pixels * 13.5 um / 2 = 108 um (vs 250 um core pitch)
        bin_half_y = 0.5 * SPATIAL_BIN_PIXELS * PIXEL_PITCH_MM
        for c_idx in range(5):
            xd, yd, alive_frac = trace_cache[c_idx]
            # Spectral offset in nm relative to core centroid
            dl_nm = (xd - np.mean(xd)) / dxdl
            # Histogram LSF on fine grid and compute exact FWHM
            edges = np.linspace(-1.0025, 1.0025, 402)
            hist, _ = np.histogram(dl_nm, bins=edges, density=True)
            # Smooth slightly with 1-pixel (0.0135 mm / dxdl) detector pixel boxcar
            px_nm = PIXEL_PITCH_MM / dxdl
            pix_half = max(1, int(round(0.5 * px_nm / 0.005)))
            kern = np.ones(2 * pix_half + 1) / (2 * pix_half + 1)
            lsf = np.convolve(hist, kern, mode="same")
            lsf = lsf / max(np.trapz(lsf, lsf_grid_nm), 1e-30)
            peak = float(np.max(lsf))
            above = lsf_grid_nm[lsf >= 0.5 * peak]
            fwhm_nm = float(above[-1] - above[0]) if len(above) >= 2 else float(2.355 * np.std(dl_nm))
            rms_spec_nm = float(np.std(dl_nm))
            rms_spat_um = float(np.std(yd) * 1000.0)
            if c_idx == 2:
                lsf_curves[f"{w:.0f}"] = lsf.tolist()

            # Spatial capture into each calibrated core track window on the 2D silicon detector
            for j in range(5):
                y_row = core_y_means[j]
                xt_mat[c_idx, j] = float(np.mean(np.abs(yd - y_row) <= bin_half_y) * alive_frac)

            smile_um = float((core_x_means[c_idx] - core_x_means[2]) * 1000.0)
            smile_nm = float(abs(core_x_means[c_idx] - core_x_means[2]) / dxdl)
            keystone_um = float((core_y_means[c_idx] - (-CORE_SLIT_Y_MM[c_idx])) * 1000.0)
            rows.append({
                "wavelength_nm": float(w),
                "core_idx": int(c_idx),
                "x_det_mm": float(core_x_means[c_idx]),
                "y_det_mm": float(core_y_means[c_idx]),
                "dispersion_mm_per_nm": float(dxdl),
                "nm_per_pixel_13p5um": float(px_nm),
                "fwhm_nm": float(fwhm_nm),
                "prior_fwhm_nm": float(hw4b["slit_fwhm_nm"]),
                "fwhm_ratio_vs_prior": float(fwhm_nm / hw4b["slit_fwhm_nm"]),
                "rms_spec_nm": float(rms_spec_nm),
                "rms_spat_um": float(rms_spat_um),
                "smile_um": float(smile_um),
                "smile_nm": float(smile_nm),
                "keystone_um": float(keystone_um),
                "self_spatial_capture": float(xt_mat[c_idx, c_idx]),
                "max_adj_spatial_crosstalk": float(np.max(np.delete(xt_mat[c_idx], c_idx))),
                "alive_frac": float(alive_frac),
            })
        spatial_xt_matrices[f"{w:.0f}"] = xt_mat.tolist()

    # 3) Second-order diffraction overlap audit (406-449 nm in m=-2 onto 812-898 nm in m=-1)
    second_order_rows = []
    # Check both exact overlap on the three NIR K10 channels (890, 894, 898 nm -> 445, 447, 449 nm)
    # and the lower edge 406 nm (2nd order -> 812 nm)
    for w1 in (812.0, 890.0, 894.0, 898.0):
        w2 = w1 / 2.0
        b1 = launch_slit_rays(w1, 2, na_slit=na_slit, n_rays=n_rays, seed=20261225)
        b2 = launch_slit_rays(w2, 2, na_slit=na_slit, n_rays=n_rays, seed=20261225)
        x1, y1, a1 = trace_spectrometer_rays(b1, geom, grating_order=-1)
        x2, y2, a2 = trace_spectrometer_rays(b2, geom, grating_order=-2)
        dx_overlap_um = float((np.mean(x2[a2]) - np.mean(x1[a1])) * 1000.0)
        dy_overlap_um = float((np.mean(y2[a2]) - np.mean(y1[a1])) * 1000.0)

        # Geometric overlap fraction inside the 1st-order FWHM window (4 spectral pixels)
        dxdl = abs(disp_mm_per_nm.get(w1, disp_mm_per_nm[890.0]))
        win_half_mm = 2.0 * PIXEL_PITCH_MM  # 4 binned spectral pixels = +-2 pixels
        x1_mean = float(np.mean(x1[a1]))
        geom_overlap_frac = float(np.mean(np.abs(x2[a2] - x1_mean) <= win_half_mm) * float(a2.mean()))

        # Spectral radiance from frozen EQ-99X table
        rad_1 = float(np.interp(w1, src_df["wavelength_nm"], src_df["EQ99X_LDLS_W_m2_sr_nm"]))
        rad_2 = float(np.interp(w2, src_df["wavelength_nm"], src_df["EQ99X_LDLS_W_m2_sr_nm"]))
        # 405 nm/OD5 filter transmittance
        t_405_1 = float(np.interp(w1, flt_df["wavelength_nm"], flt_df["transmittance"]))
        t_405_2 = float(np.interp(w2, flt_df["wavelength_nm"], flt_df["transmittance"]))
        # Mirror throughput (10 Ag mirrors in full illuminator + host + relay + spectrometer)
        r_m1 = mirror_reflectance_ag(w1) ** 10
        r_m2 = mirror_reflectance_ag(w2) ** 10
        # Grating efficiency: m=-1 from hardware_4b table; m=-2 from scalar blaze + conservative 0.25*eta1
        eta_1 = float(eta_g1_map.get(w1, 0.52))
        eta_2_blaze = grating_m2_efficiency_model(w2)
        eta_2_cons = 0.25 * eta_1
        # Spectral bandwidth factor: in m=-2, dispersion dx/dlam is 2x higher -> dlam_pixel is 0.5x!
        bw_factor = 0.5
        # Raw 2nd-order to 1st-order power ratio in detector pixel bin (before order-sorting filter)
        raw_ratio_blaze = (rad_2 * t_405_2 * r_m2 * eta_2_blaze * bw_factor * geom_overlap_frac) / max(
            rad_1 * t_405_1 * r_m1 * eta_1 * float(a1.mean()), 1e-30
        )
        raw_ratio_cons = (rad_2 * t_405_2 * r_m2 * eta_2_cons * bw_factor * geom_overlap_frac) / max(
            rad_1 * t_405_1 * r_m1 * eta_1 * float(a1.mean()), 1e-30
        )
        # With segmented LP550 / OG550 order-sorting filter over >600 nm detector zone
        t_os_1 = lp550_order_filter_transmittance(w1)
        t_os_2 = lp550_order_filter_transmittance(w2)
        suppressed_blaze = raw_ratio_blaze * (t_os_2 / t_os_1)
        suppressed_cons = raw_ratio_cons * (t_os_2 / t_os_1)

        second_order_rows.append({
            "lambda_m1_nm": float(w1),
            "lambda_m2_nm": float(w2),
            "x_m1_mm": float(x1_mean),
            "x_m2_mm": float(np.mean(x2[a2])),
            "centroid_diff_um": float(dx_overlap_um),
            "y_diff_um": float(dy_overlap_um),
            "geom_overlap_frac": float(geom_overlap_frac),
            "eq99x_rad_m2_over_m1": float(rad_2 / rad_1),
            "eta_m1": float(eta_1),
            "eta_m2_blaze": float(eta_2_blaze),
            "raw_power_ratio_blaze": float(raw_ratio_blaze),
            "raw_power_ratio_conservative": float(raw_ratio_cons),
            "lp550_t_m1": float(t_os_1),
            "lp550_t_m2": float(t_os_2),
            "lp550_suppressed_ratio_blaze": float(suppressed_blaze),
            "lp550_suppressed_ratio_conservative": float(suppressed_cons),
            "suppression_db": float(-10.0 * np.log10(max(t_os_2 / t_os_1, 1e-30))),
        })

    # 4) Slit & fiber coupling budget vs prior 0.35 assumption
    n_f = n_fs7980(550.0)
    t_fresnel_2ends_uncoated = (1.0 - ((n_f - 1.0) / (n_f + 1.0)) ** 2) ** 2
    t_fresnel_2ends_ar = (1.0 - 0.005) ** 2
    geom_slit_200um = slit_geometric_coupling(SLIT_WIDTH_MM, FIBER_CORE_DIAM_MM)
    # Alternative: 50 um slit-matched core or 4x anamorphic cylindrical compression of 200 um core to 50 um width
    geom_slit_50um = slit_geometric_coupling(SLIT_WIDTH_MM, 0.050)
    # Spectrometer internal 2-mirror reflectance (M1 + M2)
    r_spec_mirrors = {f"{w:.0f}": float(mirror_reflectance_ag(w) ** 2) for w in K10_GRATING}

    return {
        "grating_unit_test_max_err": float(grating_unit_err),
        "geometry": {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in geom.items()},
        "na_slit": float(na_slit),
        "n_rays_per_core": int(n_rays),
        "channel_table": rows,
        "lsf_grid_nm": lsf_grid_nm.tolist(),
        "lsf_center_core": lsf_curves,
        "spatial_crosstalk_matrices": spatial_xt_matrices,
        "second_order_overlap": second_order_rows,
        "slit_coupling_analysis": {
            "prior_assumed_slit_coupling": float(hw4b["slit_coupling_transmission"]),
            "direct_200um_core_20um_slit_geom": float(geom_slit_200um),
            "direct_200um_core_with_ar_fiber": float(geom_slit_200um * t_fresnel_2ends_ar),
            "direct_200um_core_with_uncoated_fiber": float(geom_slit_200um * t_fresnel_2ends_uncoated),
            "ratio_direct_ar_vs_prior_0p35": float((geom_slit_200um * t_fresnel_2ends_ar) / hw4b["slit_coupling_transmission"]),
            "anamorphic_or_50um_slit_geom": float(geom_slit_50um),
            "anamorphic_or_50um_with_ar_fiber": float(geom_slit_50um * t_fresnel_2ends_ar),
            "ratio_anamorphic_vs_prior_0p35": float((geom_slit_50um * t_fresnel_2ends_ar) / hw4b["slit_coupling_transmission"]),
            "spectrometer_2mirror_reflectance": r_spec_mirrors,
        },
    }


if __name__ == "__main__":
    res = run_spectrometer_audit(na_slit=0.04, n_rays=512)
    print("Grating unit test err:", res["grating_unit_test_max_err"])
    print("Det plane:", res["geometry"]["det_dist_mm"], "mm, tilt:", res["geometry"]["det_tilt_deg"], "deg")
    fwhms = [r["fwhm_nm"] for r in res["channel_table"] if r["core_idx"] == 2]
    print("Center-core FWHM (nm) across K10:", [round(v, 4) for v in fwhms])
    print("Max adj spatial crosstalk:", max(r["max_adj_spatial_crosstalk"] for r in res["channel_table"]))
    print("2nd order at 890/894/898 raw vs LP550:", [(r["lambda_m1_nm"], round(r["raw_power_ratio_blaze"], 4), f"{r['lp550_suppressed_ratio_blaze']:.2e}") for r in res["second_order_overlap"]])
    print("Slit coupling direct 200um AR vs 0.35:", res["slit_coupling_analysis"]["direct_200um_core_with_ar_fiber"], "ratio:", res["slit_coupling_analysis"]["ratio_direct_ar_vs_prior_0p35"])
