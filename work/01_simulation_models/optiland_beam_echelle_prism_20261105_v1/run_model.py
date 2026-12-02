from __future__ import annotations

import json
import warnings
import importlib.metadata
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import optiland
from optiland import optic
from optiland.materials import Material
from optiland.physical_apertures import RectangularAperture
from optiland.rays import RealRays

OUT = Path(__file__).resolve().parent
CJK_FONT = Path(r"C:\Windows\Fonts\msyh.ttc")
if CJK_FONT.exists():
    font_manager.fontManager.addfont(str(CJK_FONT))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(CJK_FONT)).get_name()
plt.rcParams["axes.unicode_minus"] = False
WAVELENGTHS_UM = np.array([0.523, 0.526, 0.529])
GRATING_ORDER = 68
GRATING_PERIOD_UM = 20.0
GRATING_TILT_DEG = -64.93
GROOVE_ANGLE_DEG = 80.0
PRISM_WEDGE_DEG = 2.0
PRISM_APERTURE_MM = 6.0
PRISM_GLASS_THICKNESS_MM = 5.0
BEAM_DIAMETER_MM = 1.5


def make_rays() -> RealRays:
    # Center plus six points on the 1.5 mm diameter circular pupil.
    radius = BEAM_DIAMETER_MM / 2
    theta = np.arange(6) * 2 * np.pi / 6
    pupil = np.vstack(([0.0, 0.0], np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])))
    x = np.tile(pupil[:, 0], len(WAVELENGTHS_UM))
    y = np.tile(pupil[:, 1], len(WAVELENGTHS_UM))
    w = np.repeat(WAVELENGTHS_UM, pupil.shape[0])
    n = x.size
    return RealRays(x=x, y=y, z=np.full(n, -20.0), L=np.zeros(n),
                    M=np.zeros(n), N=np.ones(n), intensity=np.ones(n), wavelength=w)


def make_grating() -> optic.Optic:
    system = optic.Optic(name="准直光束-反射阶梯光栅-交叉色散棱镜")
    system.surfaces.add(index=0, surface_type="standard", z=-20.0,
                        comment="准直平行光束起始参考面")
    system.surfaces.add(
        index=1, surface_type="grating", z=0.0,
        ry=np.deg2rad(GRATING_TILT_DEG),
        grating_order=GRATING_ORDER,
        grating_period=GRATING_PERIOD_UM,
        groove_orientation_angle=np.deg2rad(GROOVE_ANGLE_DEG),
        material="mirror",
        aperture=RectangularAperture(-25.0, 25.0, -12.5, 12.5),
        comment="反射式阶梯光栅：Optiland原生衍射表面",
    )
    return system


def trace_and_record(system: optic.Optic, rays: RealRays) -> list[dict]:
    records = []
    for index, surface in enumerate(system.surfaces):
        surface.trace(rays)
        records.append({
            "surface_index": index,
            "comment": surface.comment,
            "x_mm": np.asarray(rays.x, dtype=float).tolist(),
            "y_mm": np.asarray(rays.y, dtype=float).tolist(),
            "z_mm": np.asarray(rays.z, dtype=float).tolist(),
            "L": np.asarray(rays.L, dtype=float).tolist(),
            "M": np.asarray(rays.M, dtype=float).tolist(),
            "N": np.asarray(rays.N, dtype=float).tolist(),
        })
    return records


def centroid(points: np.ndarray) -> np.ndarray:
    return np.mean(points, axis=0)


def main() -> None:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    system = make_grating()
    rays = make_rays()

    # Pilot native grating trace sets the prism entrance at the chief-ray path.
    chief = RealRays(x=[0.0], y=[0.0], z=[-20.0], L=[0.0], M=[0.0], N=[1.0],
                     intensity=[1.0], wavelength=[0.526])
    system.surfaces[1].trace(chief)
    z_front = 25.0
    dt = (z_front - float(chief.z[0])) / float(chief.N[0])
    front_center = np.array([float(chief.x[0] + chief.L[0] * dt),
                             float(chief.y[0] + chief.M[0] * dt), z_front])

    glass = Material("N-BK7", catalog="schott")
    entrance = optic.Optic(name="prism pilot")
    entrance.surfaces.add(index=0, surface_type="standard", z=-20.0,
                          comment="pilot reference")
    entrance.surfaces.add(index=1, surface_type="standard",
                          x=float(front_center[0]), y=float(front_center[1]), z=z_front,
                          material=glass,
                          aperture=RectangularAperture(-PRISM_APERTURE_MM/2,
                                                       PRISM_APERTURE_MM/2,
                                                       -PRISM_APERTURE_MM/2,
                                                       PRISM_APERTURE_MM/2),
                          comment="棱镜入射面")
    pilot_in = RealRays(x=[float(chief.x[0])], y=[float(chief.y[0])],
                        z=[float(chief.z[0])], L=[float(chief.L[0])],
                        M=[float(chief.M[0])], N=[float(chief.N[0])],
                        intensity=[1.0], wavelength=[0.526])
    entrance.surfaces[1].trace(pilot_in)
    # Place the exit face 5 mm along the refracted chief ray; tilt by the wedge.
    exit_center = np.array([float(pilot_in.x[0] + PRISM_GLASS_THICKNESS_MM * pilot_in.L[0]),
                            float(pilot_in.y[0] + PRISM_GLASS_THICKNESS_MM * pilot_in.M[0]),
                            float(pilot_in.z[0] + PRISM_GLASS_THICKNESS_MM * pilot_in.N[0])])

    # Build full sequential model. Optiland traces the grating, then glass entry,
    # then glass-to-air exit. The model includes only the requested three stages.
    system.surfaces.add(
        index=2, surface_type="standard", x=float(front_center[0]),
        y=float(front_center[1]), z=float(front_center[2]), material=glass,
        aperture=RectangularAperture(-PRISM_APERTURE_MM/2, PRISM_APERTURE_MM/2,
                                     -PRISM_APERTURE_MM/2, PRISM_APERTURE_MM/2),
        comment="交叉色散棱镜 N-BK7 入射界面",
    )
    system.surfaces.add(
        index=3, surface_type="standard", x=float(exit_center[0]),
        y=float(exit_center[1]), z=float(exit_center[2]), rx=np.deg2rad(PRISM_WEDGE_DEG),
        material="air",
        aperture=RectangularAperture(-PRISM_APERTURE_MM/2, PRISM_APERTURE_MM/2,
                                     -PRISM_APERTURE_MM/2, PRISM_APERTURE_MM/2),
        comment="交叉色散棱镜出射界面",
    )

    rays = make_rays()
    path_records = trace_and_record(system, rays)
    positions = np.stack([rays.x, rays.y, rays.z], axis=1)
    directions = np.stack([rays.L, rays.M, rays.N], axis=1)
    finite = np.all(np.isfinite(positions), axis=1) & np.all(np.isfinite(directions), axis=1)
    valid = finite & (np.asarray(rays.i) > 0)
    wavelengths = np.asarray(rays.w, dtype=float)

    # Per-wavelength centroids at the grating, prism entrance, and exit.
    stage_centroids = {}
    for name, rec in zip(["source", "grating", "prism_entrance", "prism_exit"], path_records):
        xyz = np.stack([rec["x_mm"], rec["y_mm"], rec["z_mm"]], axis=1)
        stage_centroids[name] = {}
        for lam in WAVELENGTHS_UM:
            mask = np.isclose(wavelengths, lam) & valid
            stage_centroids[name][f"{lam*1000:.0f}nm"] = centroid(xyz[mask]).tolist()

    n_values = np.asarray(glass.n(WAVELENGTHS_UM), dtype=float)
    grating_dirs = {}
    for lam in WAVELENGTHS_UM:
        mask = np.isclose(wavelengths, lam) & valid
        rec = path_records[1]
        dirs = np.stack([rec["L"], rec["M"], rec["N"]], axis=1)
        grating_dirs[f"{lam*1000:.0f}nm"] = np.mean(dirs[mask], axis=0).tolist()
    entry_sep = (np.asarray(stage_centroids["prism_entrance"]["529nm"])
                 - np.asarray(stage_centroids["prism_entrance"]["523nm"]))
    exit_sep = (np.asarray(stage_centroids["prism_exit"]["529nm"])
                - np.asarray(stage_centroids["prism_exit"]["523nm"]))
    input_prism_clearance_y_mm = abs(float(front_center[1])) - PRISM_APERTURE_MM / 2 - BEAM_DIAMETER_MM / 2
    stage_z = [np.asarray(rec["z_mm"], dtype=float) for rec in path_records]
    ordering_ok = (np.all(stage_z[2] > stage_z[1] + 1.0)
                   and np.all(stage_z[3] > stage_z[2]))
    checks = {
        "all_input_rays_reached_prism_exit": bool(np.sum(valid) == len(WAVELENGTHS_UM) * 7),
        "all_ray_coordinates_and_directions_finite": bool(np.all(finite)),
        "path_order_grating_then_prism_entry_then_exit": bool(ordering_ok),
        "incoming_beam_clears_prism_before_grating": bool(input_prism_clearance_y_mm > 0),
        "nbk7_refractive_index_drops_from_523_to_529_nm": bool(n_values[0] > n_values[-1]),
        "prism_increases_orthogonal_y_separation": bool(abs(exit_sep[1]) > abs(entry_sep[1])),
        "input_beam_clearance_to_prism_aperture_mm": float(input_prism_clearance_y_mm),
        "wavelength_centroid_separation_at_prism_entry_mm": entry_sep.tolist(),
        "wavelength_centroid_separation_at_prism_exit_mm": exit_sep.tolist(),
        "additional_separation_across_prism_mm": (exit_sep - entry_sep).tolist(),
    }
    if not all(checks[k] for k in ["all_input_rays_reached_prism_exit", "all_ray_coordinates_and_directions_finite",
                                    "path_order_grating_then_prism_entry_then_exit", "incoming_beam_clears_prism_before_grating",
                                    "nbk7_refractive_index_drops_from_523_to_529_nm", "prism_increases_orthogonal_y_separation"]):
        raise RuntimeError(f"A ray-trace acceptance check failed: {checks}")

    summary = {
        "software": {"name": "Optiland", "distribution_version": importlib.metadata.version("optiland"),
                     "module_version": optiland.__version__,
                     "version_note": "Installed distribution metadata and module __version__ differ in this local environment."},
        "scope": "collimated beam -> reflective echelle grating -> dispersive prism; no lenses/detector",
        "units": {"length": "mm", "wavelength": "um"},
        "parameters": {
            "beam_diameter_mm": BEAM_DIAMETER_MM,
            "wavelengths_um": WAVELENGTHS_UM.tolist(),
            "grating_order": GRATING_ORDER,
            "grating_period_um": GRATING_PERIOD_UM,
            "grating_lines_per_mm": 1000.0 / GRATING_PERIOD_UM,
            "grating_tilt_deg": GRATING_TILT_DEG,
            "groove_orientation_deg": GROOVE_ANGLE_DEG,
            "prism_glass": "Schott N-BK7 (Optiland catalog lookup)",
            "prism_wedge_deg": PRISM_WEDGE_DEG,
            "prism_aperture_mm": PRISM_APERTURE_MM,
            "prism_glass_thickness_mm": PRISM_GLASS_THICKNESS_MM,
            "prism_entrance_center_mm": front_center.tolist(),
            "prism_exit_center_mm": exit_center.tolist(),
        },
        "n_nbk7": {f"{lam*1000:.0f}nm": float(n) for lam, n in zip(WAVELENGTHS_UM, n_values)},
        "ray_count": int(wavelengths.size),
        "valid_ray_count_at_exit": int(np.sum(valid)),
        "invalid_ray_count_at_exit": int(np.sum(~valid)),
        "stage_centroid_mm": stage_centroids,
        "mean_direction_after_grating_by_wavelength": grating_dirs,
        "checks": checks,
        "exit_centroid_delta_523_to_529_mm": exit_sep.tolist(),
        "native_model": system.to_dict(),
        "validation_note": "Optiland native sequential ray tracing; not a diffraction-efficiency, PSF, resolution, or full-band study.",
    }
    (OUT / "ray_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "optiland_native_model.json").write_text(json.dumps(system.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")

    # Full trajectory points (input + after each of the three physical stages).
    trajectory = [np.column_stack([np.asarray(r["x_mm"]), np.asarray(r["y_mm"]), np.asarray(r["z_mm"])])
                  for r in path_records]
    with (OUT / "ray_paths.csv").open("w", encoding="utf-8-sig", newline="") as f:
        f.write("ray_id,wavelength_nm,stage,x_mm,y_mm,z_mm,L,M,N,valid\n")
        for j in range(wavelengths.size):
            for rec, xyz in zip(path_records, trajectory):
                f.write(f"{j},{wavelengths[j]*1000:.3f},{rec['comment']},"
                        f"{xyz[j,0]:.9f},{xyz[j,1]:.9f},{xyz[j,2]:.9f},"
                        f"{rec['L'][j]:.9f},{rec['M'][j]:.9f},{rec['N'][j]:.9f},{int(valid[j])}\n")

    plot_model(system, path_records, wavelengths, valid, front_center, exit_center)
    print(json.dumps({k: summary[k] for k in ["software", "parameters", "n_nbk7", "ray_count",
                                              "valid_ray_count_at_exit", "invalid_ray_count_at_exit",
                                              "stage_centroid_mm", "mean_direction_after_grating_by_wavelength", "checks", "exit_centroid_delta_523_to_529_mm"]},
                     indent=2, ensure_ascii=False))


def plot_model(system, records, wavelengths, valid, front_center, exit_center):
    fig = plt.figure(figsize=(10, 8), constrained_layout=True)
    ax = fig.add_subplot(111, projection="3d")
    colors = {0.523: "#1464c0", 0.526: "#e28b12", 0.529: "#c52a3a"}
    # Draw finite grating face as an oriented rectangle using its native coordinate frame.
    grat = system.surfaces[1].geometry.cs
    theta = float(grat.ry)
    u = np.array([np.cos(theta), 0.0, -np.sin(theta)])
    v = np.array([0.0, 1.0, 0.0])
    c = np.array([float(grat.x), float(grat.y), float(grat.z)])
    corners = [c + sx*25*u + sy*12.5*v for sx, sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ax.add_collection3d(Poly3DCollection([corners], alpha=0.22, facecolor="#858b94",
                                         edgecolor="#333333", linewidth=1.2))
    # Prism wedge visualization: input rectangular face and slightly rotated exit face.
    def face(center, rx):
        ex = np.array([1., 0., 0.])
        ey = np.array([0., np.cos(rx), np.sin(rx)])
        return [center + sx*3*ex + sy*3*ey for sx, sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    front = face(front_center, 0.0)
    back = face(exit_center, np.deg2rad(PRISM_WEDGE_DEG))
    prism_faces = [front, back] + [[front[i], front[(i+1)%4], back[(i+1)%4], back[i]] for i in range(4)]
    ax.add_collection3d(Poly3DCollection(prism_faces, alpha=0.10, facecolor="#55a8a1",
                                         edgecolor="#1e6f69", linewidth=0.8))
    # Trajectories use Optiland recorded positions after every native surface.
    pts = [np.column_stack([r["x_mm"], r["y_mm"], r["z_mm"]]) for r in records]
    for j, lam in enumerate(wavelengths):
        if not valid[j]:
            continue
        color = colors[round(float(lam), 3)]
        starts = [np.array([pts[0][j,0], pts[0][j,1], -20.0]), pts[1][j], pts[2][j], pts[3][j]]
        ends = [pts[1][j], pts[2][j], pts[3][j]]
        for a, b in zip(starts, ends):
            ax.plot([a[0],b[0]],[a[1],b[1]],[a[2],b[2]], color=color, lw=1.4, alpha=0.8)
        ax.scatter(pts[3][j,0], pts[3][j,1], pts[3][j,2], color=color, s=18, depthshade=False)
    ax.text(c[0],c[1],c[2]+2,"反射阶梯光栅",fontsize=9)
    ax.text(front_center[0],front_center[1],front_center[2]+2,"交叉色散棱镜",fontsize=9)
    ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)"); ax.set_zlabel("Z (mm)")
    ax.set_title("Optiland 原生顺序追迹：准直光束 → 阶梯光栅 → N-BK7 棱镜")
    ax.text2D(0.02, 0.02, "彩色点：棱镜实际出射位置", transform=ax.transAxes, fontsize=9)
    ax.legend(handles=[Patch(color=colors[lam],label=f"{lam*1000:.0f} nm") for lam in colors],
              loc="upper left")
    ax.view_init(elev=16, azim=-58)
    ax.set_box_aspect((1, 1, 1.35))
    fig.savefig(OUT / "optiland_beam_grating_prism_3d.png", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    main()
