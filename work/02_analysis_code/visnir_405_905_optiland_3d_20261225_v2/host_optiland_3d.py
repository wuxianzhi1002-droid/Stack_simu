"""3D Optiland 0.6.1 two-arm interferometer host (Revised Folded Cemented Cube C-config)
upgraded to 405-905 nm, with both unfolded and independent physical-coordinate models,
per-ray 3D (s, p) vector polarization, explicit 405 nm/OD5 filter in the collimated section,
and optimized mechanical clearance (opt_v1) alongside v5 original control (v5_ctrl).
"""
from __future__ import annotations

from runtime_lock import bootstrap

bootstrap()

from copy import deepcopy
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import qmc

from config_and_base import (
    NA_MARGIN,
    NA_NOMINAL,
    ROI_CENTERS_MM,
    ROI_RADIUS_MM,
    ar_face_transmittance,
    bs_cube_split_table,
    ko,
    load_kohler_base_geom,
    mirror_reflectance_ag,
    mirror_reflectance_al,
    n_fs7980,
    op,
)

X = np.array([1.0, 0.0, 0.0])
Y = np.array([0.0, 1.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])

C_BS = -53.0 * Z                     # 25.4 mm cemented cube BS1 center (0, 0, -53) mm
N_DIAG = (X + Z) / np.sqrt(2.0)      # BS1 diagonal coating normal
H_BS = np.eye(3) - 2.0 * np.outer(N_DIAG, N_DIAG)
Q = ROI_CENTERS_MM.copy()

U_RELAY = (Y - X) / np.sqrt(2.0)     # OAP4 -> OAP5 direction
J_B2 = (Y - Z) / np.sqrt(2.0)        # Revised-fold B2 R1 -> R2 direction

BASE_G = load_kohler_base_geom()
PIVOT_OAP3 = BASE_G["p_oap3"]
ROT_Z90 = Rotation.from_euler("z", 90.0, degrees=True).as_matrix()


def _move_rot(v: np.ndarray) -> np.ndarray:
    return (v - PIVOT_OAP3) @ ROT_Z90.T + PIVOT_OAP3


G_ROT = {
    k: (_move_rot(v) if k.startswith("p_") else ROT_Z90 @ v)
    if k.startswith(("d_", "n_", "p_")) and k != "p_cav"
    else v
    for k, v in BASE_G.items()
}


def reflect_mat(d_in: np.ndarray, d_out: np.ndarray) -> np.ndarray:
    n = (d_in - d_out) / np.linalg.norm(d_in - d_out)
    return np.eye(3) - 2.0 * np.outer(n, n)


def relay_frame(d0: np.ndarray, d1: np.ndarray, d2: np.ndarray) -> np.ndarray:
    return -reflect_mat(d1, d2) @ reflect_mat(d0, d1)


E_B1 = relay_frame(X, U_RELAY, -Y) @ H_BS @ np.stack([X, Y]).T
G_B2 = relay_frame(-Y, J_B2, -Y) @ E_B1


def variant_params(variant: str = "opt_v1") -> dict:
    """Geometry parameters for optimized v1 (target >= 2.0 mm clearance) vs v5 control."""
    if variant == "v5_ctrl":
        return {
            "variant": "v5_ctrl",
            "ref_wave_nm": 400.0,
            "comp_rf_unfolded_z": -20.5,      # Physical CompRF front at C - 32.5*X, center at C - 34.0*X
            "pzt_x_offset": 94.0,             # PZT center at C - 94.0*X -> Ref-PZT = 0.980 mm
            "cable_x_offset": 126.0,          # Cable center at C - 126.0*X -> PZT-cable = 1.990 mm
            "mask_mount_r": 15.0,             # v5 Mask mount outer radius
            "mask_mount_half_t": 5.0,
            "pd_leads_offset": 41.0,          # v5 PD-leads = 1.000 mm
            "lp405_dist_after_fs": 160.0,     # Explicit 405 nm/OD5 filter in FS->OAP2 collimated corridor
            "lp405_thick_mm": 2.0,
        }
    if variant == "opt_v1":
        return {
            "variant": "opt_v1",
            "ref_wave_nm": 550.0,             # Mid-band focus balancing 405-905 nm dispersion
            "comp_rf_unfolded_z": -18.0,      # Physical CompRF front at C - 35.0*X, center at C - 36.5*X -> BS-CompRF=4.00 mm, CompRF-Ref=3.99 mm
            "pzt_x_offset": 96.5,             # PZT center at C - 96.5*X -> Ref-PZT = 3.48 mm, R1-PZT > 4.5 mm
            "cable_x_offset": 130.0,          # Cable center at C - 130.0*X -> PZT-cable = 3.49 mm
            "mask_mount_r": 12.0,             # Precision Ø24 mm pinhole mask mount -> Mask-[R1,R2] > 3.5 mm
            "mask_mount_half_t": 3.5,
            "pd_leads_offset": 43.0,          # PD-leads = 3.00 mm
            "lp405_dist_after_fs": 160.0,     # Explicit 405 nm/OD5 filter in FS->OAP2 collimated corridor
            "lp405_thick_mm": 2.0,
        }
    raise ValueError(f"Unknown variant: {variant}")


def layout_cube(m: int = 24, variant: str = "opt_v1") -> list[np.ndarray]:
    """Return [p_oap4, p_oap5, p_h (fiber/mask focal plane), p_r1, p_r2, p_det_b2]."""
    vp = variant_params(variant)
    f = 152.4
    n_ref = n_fs7980(vp["ref_wave_nm"])
    # Optical glass path in cube (25.4 mm) + window (3.0 mm) = 28.4 mm
    p_oap4 = C_BS + (f - 53.0 + 28.4 * (1.0 - 1.0 / n_ref)) * X
    p_oap5 = p_oap4 + 330.0 * U_RELAY
    p_h = p_oap5 - f * Y
    p_r1 = p_h - 25.4 * Y
    p_r2 = p_r1 + 100.0 * J_B2
    p_det = p_r2 - m * 25.4 * Y
    return [p_oap4, p_oap5, p_h, p_r1, p_r2, p_det]


def illum_geometry(variant: str = "opt_v1") -> dict[str, np.ndarray]:
    """Return rotated, refocused Köhler illuminator geometry with explicit 405 nm/OD5 filter."""
    vp = variant_params(variant)
    n_ref = n_fs7980(vp["ref_wave_nm"])
    # Align OAP3 along Z for cube (25.4 mm) + RF (3.0 mm) = 28.4 mm glass path
    shift = -Z * (101.6 + 28.4 * (1.0 - 1.0 / n_ref)) - PIVOT_OAP3
    g = {
        k: (v + shift if k.startswith("p_") and k != "p_cav" else v.copy())
        for k, v in G_ROT.items()
    }
    # Explicit 405 nm / OD 5 Longpass filter placed in the collimated corridor between FS and OAP2
    g["p_lp405"] = g["p_fs"] + vp["lp405_dist_after_fs"] * g["d_out1"]
    g["n_lp405"] = g["d_out1"].copy()
    # Alternative post-OAP3 diagnostic plane (between OAP3 and BS1) for AOI comparison
    g["p_lp405_post_oap3"] = np.array([0.0, 0.0, -86.0])
    g["n_lp405_post_oap3"] = Z.copy()
    g["shift"] = shift
    return g


# ---------------------------------------------------------------------------
# Part A: Unfolded Optiland 0.6.1 Model (fast Sobol nominal & tolerance trace)
# ---------------------------------------------------------------------------

def sample_sobol_rays(
    wave_nm: float,
    na: float,
    n_per_roi: int,
    point: bool = False,
    seed: int = 20261225,
) -> tuple[op.RayBundle, np.ndarray]:
    """Generate independent Sobol 4D phase-space samples across all 5 ROIs."""
    m_pow = int(np.ceil(np.log2(max(n_per_roi, 2))))
    t = qmc.Sobol(4, scramble=True, seed=seed).random_base2(m_pow)[:n_per_roi]

    def _disk(i: int) -> np.ndarray:
        r = np.sqrt(t[:, i, None])
        ang = 2.0 * np.pi * t[:, i + 1]
        return np.tile(r * np.stack([np.cos(ang), np.sin(ang)], axis=1), (5, 1))

    xy = np.repeat(Q, n_per_roi, axis=0) + (0.0 if point else ROI_RADIUS_MM) * _disk(0)
    uv = na * _disk(2)
    z0 = np.full(5 * n_per_roi, -1.0e-6)
    nz = -np.sqrt(np.maximum(1.0 - (uv ** 2).sum(axis=1), 0.0))
    bundle = op.RayBundle(
        xy[:, 0].copy(),
        xy[:, 1].copy(),
        z0,
        uv[:, 0].copy(),
        uv[:, 1].copy(),
        nz,
        np.zeros(5 * n_per_roi),
        np.ones(5 * n_per_roi),
        np.ones(5 * n_per_roi, dtype=bool),
        wave_nm * 1e-3,
    )
    return bundle, xy


def _flip_bs(b: op.RayBundle) -> None:
    b.set_pos_dir((b.pos - C_BS) @ H_BS + C_BS, b.dir @ H_BS)


def _reverse_rays(b: op.RayBundle) -> None:
    b.set_pos_dir(b.pos, -b.dir)
    b.opd *= 0.0


def _trace_plate(b: op.RayBundle, p: np.ndarray, n: np.ndarray, t: float = 3.0, wedge: float = 0.0):
    return op.trace_flat_plate(b, p, n, t, n_fs7980(b.wavelength_um * 1000.0), 12.7, wedge)


def unfolded_launch(
    wave_nm: float,
    na: float,
    n_per_roi: int,
    point: bool = False,
    seed: int = 20261225,
) -> tuple[op.RayBundle, np.ndarray]:
    """Back-propagate from wafer Z=0 through RF + Cube BS1 to Z=-80 mm launch plane, then reverse."""
    b, xy = sample_sobol_rays(wave_nm, na, n_per_roi, point=point, seed=seed)
    _trace_plate(b, np.zeros(3), -Z, 3.0)
    _trace_plate(b, C_BS + 12.7 * Z, -Z, 25.4)
    op.trace_plane_aperture(b, -80.0 * Z, -Z)
    _reverse_rays(b)
    return b, xy


def unfolded_arm(
    src: op.RayBundle,
    ref: bool = False,
    variant: str = "opt_v1",
    dz_mm: float = 0.0,
    tilt_rad: float = 0.0,
    axis: int = 0,
    angle_rad: float = 0.0,
    wedge_rad: float = 0.0,
) -> op.RayBundle:
    """Trace unfolded cube interferometer arm (Sample A if ref=False, Reference B if ref=True)."""
    vp = variant_params(variant)
    b = src.copy()
    rf_z = vp["comp_rf_unfolded_z"] if ref else -3.0
    rf = rf_z * Z
    u = Z * np.cos(angle_rad) + X * np.sin(angle_rad)
    _trace_plate(b, C_BS - 12.7 * Z, Z, 25.4)
    _trace_plate(b, rf, u, 3.0, wedge=wedge_rad)
    # Analytically step upstream 0.1 mm to avoid zero-distance ambiguity at coincident Z=0 wafer/RF back
    b.set_pos_dir(b.pos - 0.1 * b.dir, b.dir)
    b.opd -= 0.1
    end_n = Z + tilt_rad * (X if axis == 0 else Y)
    end_n = end_n / np.linalg.norm(end_n)
    op.trace_flat_mirror(b, Z * dz_mm, end_n, 12.7)
    _trace_plate(b, rf + 3.0 * u, -u, 3.0, wedge=-wedge_rad)
    _trace_plate(b, C_BS + 12.7 * Z, -Z, 25.4)
    _flip_bs(b)
    return b


ZERO_ERR = np.zeros((4, 6), dtype=float)


def _trace_relay_surface(b: op.RayBundle, idx_surf: int, p, d_in, d_out, f, err, rev: bool = False):
    rot = Rotation.from_rotvec(np.deg2rad(err[idx_surf, 3:])).as_matrix()
    if rev:
        d_in, d_out = -d_out, -d_in
    r_ca = [11.43, 11.43, 4.0, 6.0][idx_surf]
    mode = ["focus_to_collimated", "collimated_to_focus"][(idx_surf + int(rev)) % 2]
    op.trace_oap45(b, p + err[idx_surf, :3] / 1000.0, rot @ d_in, rot @ d_out, f, r_ca, mode)


def unfolded_relay(
    b: op.RayBundle,
    m: int = 1,
    variant: str = "opt_v1",
    err: np.ndarray = ZERO_ERR,
    rev: bool = False,
) -> None:
    p, q, h, a, c, l = layout_cube(m, variant)
    seq = [
        (0, p, X, U_RELAY, 152.4),
        (1, q, U_RELAY, -Y, 152.4),
        (2, a, -Y, J_B2, 25.4),
        (3, c, J_B2, -Y, 25.4 * m),
    ]
    sub = seq[:2] if m == 1 else seq[2:]
    for s in sub[:: (-1 if rev else 1)]:
        _trace_relay_surface(b, *s, err, rev=rev)


def unfolded_screen(b: op.RayBundle, m: int = 1, variant: str = "opt_v1", gap: float = 0.0) -> np.ndarray:
    p, q, h, a, c, l = layout_cube(m, variant)
    if m == 1:
        o, d, e = h - gap * Y, -Y, E_B1
    else:
        o, d, e = l, -Y, G_B2
    op.trace_plane_aperture(b, o, d)
    return (b.pos - o) @ e / m


def unfolded_detect(
    b: op.RayBundle,
    m: int,
    variant: str = "opt_v1",
    err: np.ndarray = ZERO_ERR,
    b1_gap: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    c = b.copy()
    if m > 1:
        unfolded_relay(c, m, variant, err)
    xy = unfolded_screen(c, m, variant, gap=b1_gap if m == 1 else 0.0)
    return xy, c.alive


def roi_transfer_matrix(xy: np.ndarray, alive: np.ndarray, rad_mm: float = ROI_RADIUS_MM) -> np.ndarray:
    return ((np.linalg.norm(xy[:, None] - Q, axis=2) <= rad_mm) & alive[:, None]).reshape(5, -1, 5).mean(axis=1)


# ---------------------------------------------------------------------------
# Part B: Independent Physical-Coordinate 3D Model + Vector (s, p) Polarization
# ---------------------------------------------------------------------------

POL_MODES = ("Metal", "Diel", "AR005", "Bare")


def _dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.einsum("ij,ij->i", a, b)


def _norm(a: np.ndarray) -> np.ndarray:
    return np.sqrt(np.maximum(_dot(a, a), 0.0))


def _unit(a: np.ndarray) -> np.ndarray:
    return a / np.maximum(_norm(a)[:, None], 1e-30)


def local_sp_basis(k: np.ndarray, n: np.ndarray) -> np.ndarray:
    """Build per-ray orthonormal (s, p) transverse polarization basis."""
    s = np.cross(k, n)
    bad = _norm(s) < 1e-11
    if np.any(bad):
        q = k[bad]
        s[bad] = np.cross(q, np.eye(3)[np.argmin(np.abs(q), axis=1)])
    s = _unit(s)
    p = np.cross(s, k)
    return np.stack((s, p), axis=1)


@lru_cache(maxsize=None)
def _dielectric_surface(n1: float, n2: float) -> op.Optic:
    optic = op.Optic(name="DielectricInterface")
    optic.surfaces.add(index=0, z=-100.0, material=op.IdealMaterial(n=n1))
    optic.surfaces.add(index=1, z=0.0, material=op.IdealMaterial(n=n2))
    return optic


def snell_interface(b: op.RayBundle, p: np.ndarray, n: np.ndarray, n1: float, n2: float) -> None:
    """Single planar dielectric interface traced via native Optiland 0.6.1 RealRays."""
    a = op.build_orthonormal_frame(n)
    pos = (b.pos - p) @ a
    k = b.dir @ a
    r = op.RealRays(
        x=pos[:, 0],
        y=pos[:, 1],
        z=pos[:, 2],
        L=k[:, 0],
        M=k[:, 1],
        N=k[:, 2],
        intensity=np.ones(len(k)),
        wavelength=np.full(len(k), b.wavelength_um),
    )
    r.opd = np.zeros(len(k))
    _dielectric_surface(float(n1), float(n2)).surfaces[1].trace(r)
    b.set_pos_dir(p + np.c_[r.x, r.y, r.z] @ a.T, np.c_[r.L, r.M, r.N] @ a.T)
    b.opd += r.opd
    b.alive &= (r.i > 0.0) & (r.opd >= -1e-7) & np.isfinite(r.opd)


class PhysicalBeam:
    """Independent physical-coordinate 3D ray bundle with exact (s, p) vector field transport."""

    def __init__(
        self,
        b: op.RayBundle,
        variant: str = "opt_v1",
        ghost: bool = False,
        mirror_coating: str = "Ag",
    ):
        self.b = b
        self.variant = variant
        self.vp = variant_params(variant)
        self.w = float(b.wavelength_um * 1000.0)
        self.n = n_fs7980(self.w)
        self.mirror_coating = mirror_coating
        self.mirror = mirror_reflectance_ag(self.w) if mirror_coating == "Ag" else mirror_reflectance_al(self.w)
        self.field = local_sp_basis(b.dir, Y)
        self.bare = self.field.copy() if ghost else None
        # Cumulative scalar power factors for [Metal, Diel, AR005]
        self.factor = np.ones(3, dtype=float)
        self.events: list[tuple] = []
        self.hits: list[tuple[str, np.ndarray]] = []
        self.max_orth_err = 0.0
        self.max_trans_err = 0.0

    def copy(self) -> "PhysicalBeam":
        return deepcopy(self)

    def _log_hit(self, key: str) -> None:
        if self.bare is None:
            self.hits.append((key, self.b.pos[self.b.alive].copy()))

    def prune(self) -> None:
        i = self.b.alive
        self.field = self.field[i]
        if self.bare is not None:
            self.bare = self.bare[i]
        self.b = op.RayBundle(
            *self.b.pos[i].T,
            *self.b.dir[i].T,
            self.b.opd[i].copy(),
            self.b.weight[i].copy(),
            np.ones(int(i.sum()), dtype=bool),
            self.b.wavelength_um,
        )

    def _step_factor(self, kind: str, custom_t: float | None = None) -> np.ndarray:
        r_m, t_m = bs_cube_split_table(self.w, "Metal")
        r_d, t_d = bs_cube_split_table(self.w, "Diel")
        p_ar = np.array([ar_face_transmittance(m) for m in POL_MODES[:3]], dtype=float)
        if kind == "R":
            return np.array([r_m, r_d, r_d], dtype=float)
        if kind == "T":
            return np.array([t_m, t_d, t_d], dtype=float)
        if kind == "M":
            return np.full(3, self.mirror, dtype=float)
        if kind in ("AR", "win"):
            return p_ar
        if kind == "ghost":
            return 1.0 - p_ar
        if kind == "fiber_end":
            # Uncoated fused silica fiber end face Fresnel (~3.5%) vs AR-coated fiber end (0.5%)
            r_f = ((self.n - 1.0) / (self.n + 1.0)) ** 2
            return np.array([r_f, r_f, 0.005], dtype=float)
        if kind == "filter":
            assert custom_t is not None
            return np.full(3, custom_t, dtype=float)
        return np.ones(3, dtype=float)

    def event(
        self,
        name: str,
        k_in: np.ndarray,
        n_surf: np.ndarray | None,
        kind: str,
        n1: float = 1.0,
        n2: float = 1.0,
        custom_t: float | None = None,
    ) -> None:
        d_out = self.b.dir
        if n_surf is None:
            n_surf = _unit(k_in - d_out)
        inc = local_sp_basis(k_in, n_surf)
        out = np.stack((inc[:, 0], np.cross(inc[:, 0], d_out)), axis=1)
        active = self.b.alive
        step_p = self._step_factor(kind, custom_t=custom_t)
        refl = kind in ("M", "R", "sample", "ghost", "fiber_end")
        signs = np.array([-1.0, 1.0]) if refl else np.ones(2)
        if name == "coat_from_glass":
            signs = -signs

        def _project(f: np.ndarray, amp: np.ndarray) -> np.ndarray:
            return ((f @ inc.transpose(0, 2, 1)) * amp) @ out

        self.field = _project(self.field, signs)
        self.factor *= step_p

        if self.bare is not None:
            if kind in ("AR", "win", "ghost", "fiber_end"):
                ci = np.abs(_dot(k_in, np.broadcast_to(n_surf, k_in.shape)))
                ct = np.sqrt(np.maximum(0.0, 1.0 - (n1 / n2) ** 2 * (1.0 - ci ** 2)))
                rs = (n1 * ci - n2 * ct) / np.maximum(n1 * ci + n2 * ct, 1e-30)
                rp = (n2 * ci - n1 * ct) / np.maximum(n2 * ci + n1 * ct, 1e-30)
                rr = np.stack((rs, rp), axis=1)
                amp = rr if kind in ("ghost", "fiber_end") else np.sqrt(np.maximum(0.0, 1.0 - rr * rr))
                self.bare = _project(self.bare, amp[:, None, :])
            else:
                self.bare = _project(self.bare, signs * np.sqrt(step_p[1]))

        if np.any(active):
            f = self.field[active]
            orth = float(np.max(np.abs(f @ f.transpose(0, 2, 1) - np.eye(2))))
            trans = float(np.max(np.abs((f * d_out[active, None, :]).sum(axis=2))))
            self.max_orth_err = max(self.max_orth_err, orth)
            self.max_trans_err = max(self.max_trans_err, trans)

        # Store step factors as well for independent event-ledger re-multiplication verification
        self.events.append((
            name,
            kind,
            int(active.sum()),
            float(step_p[0]),
            float(step_p[1]),
            float(step_p[2]),
            float(self.factor[0]),
            float(self.factor[1]),
            float(self.factor[2]),
            float(self.energy()[-1]),
        ))

    @property
    def max_pol_err(self) -> float:
        return max(self.max_orth_err, self.max_trans_err)

    def energy(self) -> np.ndarray:
        a = self.b.alive
        if len(a) == 0:
            return np.zeros(4, dtype=float)
        r = float(np.sum(self.field[a] ** 2) / 2.0 / len(a))
        bare_e = float(np.sum(self.bare[a] ** 2) / 2.0 / len(a)) if self.bare is not None else 0.0
        return np.r_[r * self.factor, bare_e]

    def plane(
        self,
        name: str,
        key: str,
        p: np.ndarray,
        n: np.ndarray,
        n1: float,
        n2: float,
        kind: str = "AR",
        r: float = 12.7,
        custom_t: float | None = None,
    ) -> np.ndarray:
        k_in = self.b.dir.copy()
        snell_interface(self.b, p, n, n1, n2)
        self.b.alive &= _norm(self.b.pos - p) <= r
        aoi_rad = np.arccos(np.clip(np.abs(k_in @ (n / np.linalg.norm(n))), 0.0, 1.0))
        self.event(name, k_in, n, kind, n1, n2, custom_t=custom_t)
        self._log_hit(key)
        return aoi_rad

    def mirror_at(
        self,
        name: str,
        key: str,
        p: np.ndarray,
        n: np.ndarray,
        kind: str = "M",
        medium: float = 1.0,
        other: float = 1.0,
        radius: float = 12.7,
    ) -> None:
        k_in = self.b.dir.copy()
        last_opd = self.b.opd.copy()
        op.trace_flat_mirror(self.b, p, n, radius)
        self.b.opd[:] = last_opd + (self.b.opd - last_opd) * medium
        self.event(name, k_in, n, kind, medium, other)
        self._log_hit(key)

    def parabola(self, key: str, params: tuple) -> None:
        k_in = self.b.dir.copy()
        op.trace_oap45(self.b, *params)
        self.event(key, k_in, None, "M")
        self._log_hit(key)

    def port_cube(self, ref: bool, reverse: bool = False, backghost: bool = False) -> None:
        """Trace explicit 3D cemented cube BS1 entry -> diagonal -> arm exit."""
        n = self.n
        t = -X if ref else Z
        d_in = -X if reverse else Z
        self.plane("cube_entry", "BS", C_BS - 12.7 * d_in, d_in, 1.0, n, "AR", 12.7)
        if ref != reverse:
            self.mirror_at("cube_R", "BS", C_BS, N_DIAG, "R", n, n, 18.0)
        else:
            self.plane("cube_T", "BS", C_BS, N_DIAG if not reverse else -N_DIAG, n, n, "T", 18.0)
        if backghost:
            self.mirror_at("cube_exit_R", "BS", C_BS + 12.7 * t, t, "ghost", n, 1.0, 12.7)
            return
        self.plane("cube_exit", "BS", C_BS + 12.7 * t, t, n, 1.0, "AR", 12.7)

    def terminal_arm(
        self,
        ref: bool,
        ghost: str = "",
        tilt_deg: float = 0.0,
        wedge_deg: float = 0.0,
        dz_mm: float = 0.0,
        end_tilt_rad: float = 0.0,
        end_axis: int = 0,
    ) -> None:
        """Trace explicit physical Sample arm (Z=0) or Reference arm (X=-53, Z=-53)."""
        t = -X if ref else Z
        end_pt = (C_BS - 53.0 * X + dz_mm * (-X)) if ref else (dz_mm * Z)
        # In unfolded coords, CompRF front is at comp_rf_unfolded_z (e.g. -18.0 mm for opt_v1, -20.5 mm for v5_ctrl)
        comp_dist_from_ref = abs(self.vp["comp_rf_unfolded_z"])
        p = (C_BS - (53.0 - comp_dist_from_ref) * X) if ref else (-3.0 * Z)
        n = self.n
        ax = Rotation.from_euler("y", tilt_deg, degrees=True).apply(t)
        ax2 = Rotation.from_euler("y", tilt_deg + wedge_deg, degrees=True).apply(t)
        key = "CompRF" if ref else "RF"

        if ghost == "front":
            self.mirror_at(f"{key}_front_R", key, p, ax, "ghost", 1.0, n, 12.7)
            return
        self.plane(f"{key}_in", key, p, ax, 1.0, n, "AR", 12.7)
        if ghost == "rear":
            self.mirror_at(f"{key}_rear_R", key, p + 3.0 * ax, ax2, "ghost", n, 1.0, 12.7)
        else:
            self.plane(f"{key}_out", key, p + 3.0 * ax, ax2, n, 1.0, "AR", 12.7)
            if ref:
                tilt_vec = Z if end_axis == 0 else Y
            else:
                tilt_vec = X if end_axis == 0 else Y
            end_n = t + end_tilt_rad * tilt_vec
            end_n = end_n / np.linalg.norm(end_n)
            self.mirror_at("reference" if ref else "sample", "Ref" if ref else "RF", end_pt, end_n, "M" if ref else "sample", 1.0, 1.0, 12.7)
            self.plane(f"{key}_rev_in", key, p + 3.0 * ax, -ax2, 1.0, n, "AR", 12.7)
        self.plane(f"{key}_rev_out", key, p, -ax, n, 1.0, "AR", 12.7)

    def combine_cube(self, ref: bool, internal: bool = False, output_ghost: bool = False) -> None:
        """Trace return through cemented cube BS1 to common +X output port."""
        n = self.n
        t = -X if ref else Z
        if not internal:
            self.plane("cube_return", "BS", C_BS + 12.7 * t, -t, 1.0, n, "AR", 12.7)
        if ref:
            self.plane("cube_T_out", "BS", C_BS, N_DIAG, n, n, "T", 18.0)
        else:
            self.mirror_at("coat_from_glass", "BS", C_BS, N_DIAG, "R", n, n, 18.0)
        if output_ghost:
            self.mirror_at("cube_output_R", "BS", C_BS + 12.7 * X, X, "ghost", n, 1.0, 12.7)
            return
        self.plane("cube_output", "BS", C_BS + 12.7 * X, X, n, 1.0, "AR", 12.7)

    def train_relay(self, m: int, reverse: bool = False, err: np.ndarray = ZERO_ERR) -> None:
        p, q, h, a, c, l = layout_cube(m, self.variant)
        seq = [
            (0, p, X, U_RELAY, 152.4),
            (1, q, U_RELAY, -Y, 152.4),
            (2, a, -Y, J_B2, 25.4),
            (3, c, J_B2, -Y, 25.4 * m),
        ]
        names = ["OAP4", "OAP5", "R1", "R2"]
        sub = seq[:2] if m == 1 else seq[2:]
        for args in sub[:: (-1 if reverse else 1)]:
            k_in = self.b.dir.copy()
            _trace_relay_surface(self.b, *args, err, rev=reverse)
            self.event(names[args[0]], k_in, None, "M")
            self._log_hit(names[args[0]])

    def focal_plane_h(self, apply_5core_mask: bool = True) -> np.ndarray:
        """Trace to OAP5 conjugate focal plane h (5-core fiber entrance or B2 mask)."""
        h = layout_cube(1, self.variant)[2]
        op.trace_plane_aperture(self.b, h, -Y)
        self._log_hit("FiberOrMask")
        xy = (self.b.pos - h) @ E_B1
        if apply_5core_mask:
            self.b.alive &= (np.linalg.norm(xy[:, None] - Q, axis=2) <= ROI_RADIUS_MM).any(axis=1)
        return xy

    def detector_plane(self, m: int, retro_rad: float | None = None, retro_kind: str = "fiber_end") -> np.ndarray:
        """Trace to Backend 1 (m=1, 5-core fiber plane h) or Backend 2 (m=24, TO-18 Si PD plane)."""
        p, q, h, a, c, l = layout_cube(m, self.variant)
        d, f_basis, o = (-Y, E_B1, h) if m == 1 else (-Y, G_B2, l)
        if m > 1:
            self.train_relay(m)
        if retro_rad is not None:
            n_tilt = d * np.cos(retro_rad) + f_basis[:, 0] * np.sin(retro_rad)
            if m == 1:
                self.mirror_at("FiberEnd_R", "Fiber", o, n_tilt, retro_kind, 1.0, self.n, 12.7)
            else:
                self.mirror_at("PDWin_front_R", "PD", o - d, n_tilt, "ghost", 1.0, self.n, 18.0)
        else:
            if m > 1:
                self.plane("PD_win_in", "PD", o - d, d, 1.0, self.n, "win", 18.0)
                self.plane("PD_win_out", "PD", o - 0.5*d, d, self.n, 1.0, "win", 18.0)
            op.trace_plane_aperture(self.b, o, d)
            self._log_hit("Fiber" if m == 1 else "PD")
        xy = (self.b.pos - o) @ f_basis / m
        rad_accept = ROI_RADIUS_MM if m == 1 else (2.5 / m)
        self.b.alive &= (np.linalg.norm(xy[:, None] - Q, axis=2) <= rad_accept).any(axis=1)
        return xy


def trace_kohler_with_lp405(
    wave_nm: float,
    na_sample: float,
    n_rays: int = 100000,
    variant: str = "opt_v1",
    mirror_coating: str = "Ag",
    seed: int = 20261204,
    filter_t_override: float = 1.0,
) -> dict:
    """Trace complete 3D Köhler illuminator including explicit 405 nm/OD5 filter plate in collimated corridor."""
    g = illum_geometry(variant)
    vp = variant_params(variant)
    spec0 = op.load_eq99x_spectrum()
    base = ko.launch_eq99x_rays(BASE_G, spec0, n_rays, wave_nm, na_launch=0.095, seed=seed)
    base.set_pos_dir(_move_rot(base.pos) + g["shift"], base.dir @ ROT_Z90.T)
    beam = PhysicalBeam(base, variant=variant, mirror_coating=mirror_coating)
    beam._log_hit("EQ99X")

    # OAP1 (focus_to_collimated)
    beam.parabola("OAP1", (g["p_oap1"], g["d_in1"], g["d_out1"], 25.4, 11.43, "focus_to_collimated"))
    # Field Stop (FS)
    op.trace_plane_aperture(beam.b, g["p_fs"], g["d_out1"], radius_mm=2.0)
    beam._log_hit("FS")

    # Explicit 405 nm / OD 5 Longpass filter physical substrate (2 mm FS7980) in FS->OAP2 collimated section
    aoi_lp405_rad = beam.plane(
        "LP405_front", "LP405", g["p_lp405"], g["n_lp405"], 1.0, beam.n, kind="filter", r=12.7, custom_t=filter_t_override
    )
    alive_lp405 = beam.b.alive.copy()
    beam.plane(
        "LP405_rear", "LP405", g["p_lp405"] + vp["lp405_thick_mm"] * g["n_lp405"], g["n_lp405"], beam.n, 1.0, kind="AR", r=12.7
    )

    # OAP2 (collimated_to_focus)
    beam.parabola("OAP2", (g["p_oap2"], g["d_in2"], g["d_out2"], 406.4, 22.86, "collimated_to_focus"))
    # Aperture Stop (AS)
    op.trace_plane_aperture(beam.b, g["p_as"], g["d_out2"], radius_mm=na_sample * 101.6)
    beam._log_hit("AS")
    # Illumination Fold Mirror
    beam.mirror_at("M_illum", "M_illum", g["p_m_illum"], g["n_m_illum"], kind="M", radius=11.43)
    # OAP3 (focus_to_collimated)
    beam.parabola("OAP3", (g["p_oap3"], g["d_in3"], g["d_out3"], 101.6, 11.43, "focus_to_collimated"))

    # Diagnostic AOI at alternative post-OAP3 location (virtual plane without modifying rays)
    alive_post_oap3 = beam.b.alive.copy()
    aoi_post_oap3_rad = np.arccos(np.clip(np.abs(beam.b.dir @ Z), 0.0, 1.0))

    beam.prune()
    return {
        "beam_after_oap3": beam,
        "aoi_lp405_deg": np.rad2deg(aoi_lp405_rad[alive_lp405]),
        "aoi_post_oap3_deg": np.rad2deg(aoi_post_oap3_rad[alive_post_oap3]),
        "n_launched": n_rays,
        "n_after_oap3": int(beam.b.alive.sum()),
    }


if __name__ == "__main__":
    # Quick self-test: unfolded vs physical-coordinate match
    for w in (406.0, 659.0, 905.0):
        src, _ = unfolded_launch(w, NA_MARGIN, 64, point=False, seed=20261225)
        for ref in (False, True):
            u = unfolded_arm(src, ref=ref, variant="opt_v1")
            pb = PhysicalBeam(src.copy(), variant="opt_v1")
            pb.port_cube(ref)
            pb.terminal_arm(ref)
            pb.combine_cube(ref)
            dp = float(np.max(np.abs(u.pos - pb.b.pos)))
            dk = float(np.max(np.abs(u.dir - pb.b.dir)))
            do = float(np.max(np.abs(u.opd - pb.b.opd)))
            print(f"w={w:.0f} ref={int(ref)} dp={dp:.2e} dk={dk:.2e} do={do:.2e} pol={pb.max_pol_err:.2e}")
            assert dp < 1e-10 and dk < 1e-12 and do < 1e-10 and pb.max_pol_err < 1e-12
    print("host_optiland_3d self-test PASSED")
