"""Render the audited finite envelopes in X-Y, Y-Z, and three dimensions."""
from itertools import combinations, product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon, Rectangle
from matplotlib.ticker import MaxNLocator
import numpy as np

from audit_v1 import unit
from geometry_solids import Box, Cylinder, UZ
from mechanical_audit import OUT, build_beams, build_components, load_geometry

COLORS = {"illumination": "#106c98", "return": "#af5130"}
HOLDER = "#667281"
OFFSETS = {
    "EQ99X": (5, -14), "OAP1": (6, 8), "FS": (4, 8), "OAP2": (5, 7),
    "AS": (5, -11), "M_illum": (-49, 12), "OAP3": (7, -13), "BS1": (4, 6),
    "RF_Sample": (6, 22), "OAP4": (5, 9), "BS2": (4, -15),
    "Comp": (5, 5), "M_fixed": (5, 7), "M_scan": (4, 9),
    "OAP5": (-33, -13), "Detector": (-13, 11),
}


def outline(shape, dimensions):
    angles = np.linspace(0, 2*np.pi, 97)
    frame = np.eye(3)[list(dimensions)]
    directions = np.cos(angles)[:, None]*frame[0] + np.sin(angles)[:, None]*frame[1]
    return np.asarray([shape.support(direction) for direction in directions])[:, list(dimensions)]


def project(ax, positions, components, beams, dimensions, labels=True, label_names=None):
    for item in components.values():
        for holder in item["holder"]:
            ax.add_patch(Polygon(outline(holder, dimensions), facecolor=HOLDER, edgecolor=HOLDER,
                                 alpha=.19, linewidth=.65))
    for names, (route, beam) in beams.items():
        patch = Polygon(outline(beam, dimensions), facecolor=COLORS[route], edgecolor="none", alpha=.23)
        ax.add_patch(patch)
        if dimensions == (1, 2) and "RF_Sample" in names:
            patch.set_clip_path(Rectangle((-1000, -600), 1600, 600, transform=ax.transData))
        xy = np.array([beam.start, beam.end])[:, list(dimensions)]
        ax.plot(*xy.T, color=COLORS[route], lw=1.05, zorder=2)
    for name, center in positions.items():
        if label_names is not None and name not in label_names:
            continue
        point = center[list(dimensions)]
        ax.plot(*point, ".", color="#172432", ms=3.6, zorder=3)
        if labels:
            offset = OFFSETS[name]
            if dimensions == (1, 2):
                offset = {
                    "M_illum": (-56, -14), "BS1": (20, 8), "OAP4": (-46, 11),
                    "RF_Sample": (-65, -13), "OAP3": (8, -9), "OAP5": (2, -13),
                    "AS": (-14, -19),
                    "Detector": (2, 9), "M_scan": (7, -14), "M_fixed": (7, 8),
                }.get(name, offset)
            ax.annotate(name, point, xytext=offset, textcoords="offset points",
                        fontsize=7.5, color="#172432", annotation_clip=True, zorder=4)
    axes = "XYZ"
    ax.set_xlabel(f"{axes[dimensions[0]]} (mm)")
    ax.set_ylabel(f"{axes[dimensions[1]]} (mm)")
    ax.set_aspect("equal", adjustable="box")
    ax.grid(alpha=.18)


def draw_cylinder(ax, shape):
    hint = UZ if abs(shape.axis @ UZ) < .95 else np.array([1.0, 0.0, 0.0])
    x = unit(np.cross(shape.axis, hint))
    y = np.cross(shape.axis, x)
    angles = np.linspace(0, 2*np.pi, 33)
    rim = shape.radius*(np.cos(angles)[:, None]*x + np.sin(angles)[:, None]*y)
    front = shape.center + shape.front*shape.axis + rim
    rear = shape.center + shape.back*shape.axis + rim
    for end in (front, rear):
        ax.plot(*end.T, color=HOLDER, lw=.55, alpha=.62)
    for i in (0, 8, 16, 24):
        ax.plot(*np.vstack([front[i], rear[i]]).T, color=HOLDER, lw=.5, alpha=.50)


def draw_3d(ax, positions, components, beams):
    for item in components.values():
        for shape in item["holder"]:
            if isinstance(shape, Cylinder):
                draw_cylinder(ax, shape)
            elif isinstance(shape, Box):
                signs = list(product([-1, 1], repeat=3))
                for a, b in combinations(signs, 2):
                    if sum(x != y for x, y in zip(a, b)) == 1:
                        pair = shape.center + (np.asarray([a, b])*shape.half_size) @ shape.frame.T
                        ax.plot(*pair.T, color=HOLDER, lw=.6, alpha=.65)
    for route, beam in beams.values():
        axis = unit(beam.end-beam.start)
        hint = UZ if abs(axis @ UZ) < .95 else np.array([1.0, 0.0, 0.0])
        x = unit(np.cross(axis, hint))
        y = np.cross(axis, x)
        angles = np.linspace(0, 2*np.pi, 25)
        dirs = np.cos(angles)[:, None]*x + np.sin(angles)[:, None]*y
        a = beam.start + beam.start_radius*dirs
        b = beam.end + beam.end_radius*dirs
        wall = np.stack([a, b])
        ax.plot_surface(*wall.transpose(2, 0, 1), color=COLORS[route], alpha=.29, linewidth=0)
        ax.plot(*np.vstack([beam.start, beam.end]).T, color=COLORS[route], lw=1.25)
    for name in ("EQ99X", "OAP2", "M_illum", "RF_Sample", "OAP4", "M_scan", "Detector"):
        x, y, z = positions[name]
        dx, dy, dz = {"RF_Sample": (3, 8, 13), "Detector": (-32, 47, 20),
                      "M_scan": (-8, 18, 13)}.get(name, (0, 0, 10))
        ax.text(x+dx, y+dy, z+dz, name, fontsize=7.3, color="#152334")
    xy = np.array([[-51, 51], [-51, 51]])
    yy = xy.T
    ax.plot_surface(xy, yy, xy*0.0, color="#b4a4b8", alpha=.23)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.set_zlabel("Z (mm)")
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_major_locator(MaxNLocator(nbins=5))
    ax.set_box_aspect((435, 755, 490))
    ax.view_init(elev=21, azim=-52)


def main():
    k, r = load_geometry()
    positions, components = build_components(k, r)
    beams = build_beams(positions, r, k, components)
    fig, axes = plt.subplots(2, 2, figsize=(15.8, 13.0), dpi=170, layout="constrained")
    top, side, zoom = axes[0, 0], axes[0, 1], axes[1, 1]
    axes[1, 0].remove()
    iso = fig.add_subplot(2, 2, 3, projection="3d")
    project(top, positions, components, beams, (0, 1))
    project(side, positions, components, beams, (1, 2))
    project(zoom, positions, components, beams, (1, 2),
            label_names={"RF_Sample", "BS1", "OAP3", "M_illum", "OAP4"})
    top.set_title("X–Y plan")
    top.set(xlim=(-275, 175), ylim=(-520, 350))
    side.set_title("Y–Z elevation")
    side.set(xlim=(-520, 350), ylim=(-455, 30))
    zoom.set_title("Y–Z elevation near the wafer")
    zoom.set(xlim=(-100, 105), ylim=(-150, 19))
    for ax in (side, zoom):
        ax.axhline(0, color="#654c73", lw=1.15)
        ax.axhline(-3, color="#6f516a", lw=1.15, ls="--")
    zoom.annotate("Wafer, Z = 0 mm", (70, 0), xytext=(33, 11), fontsize=8,
                  arrowprops={"arrowstyle": "-", "color": "#654c73"})
    zoom.annotate("RF front, Z = −3 mm", (76, -3), xytext=(34, -19), fontsize=8,
                  arrowprops={"arrowstyle": "-", "color": "#654c73"})
    zoom.legend(handles=[
        Line2D([], [], color=COLORS["illumination"], label="Illumination chief ray"),
        Line2D([], [], color=COLORS["return"], label="Return / FTS chief ray"),
        Patch(facecolor=COLORS["return"], alpha=.23, label="Beam envelope"),
        Patch(facecolor=HOLDER, alpha=.19, label="Fixture / scan-stage envelope"),
    ], loc="lower right", fontsize=8, framealpha=.90)
    draw_3d(iso, positions, components, beams)
    iso.set_title("3D arrangement")
    fig.suptitle("External five-core FTS  |  45° OAP geometry and mechanical envelopes", fontsize=16)
    fig_dir = OUT / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_dir / "optical_layout_3d_2d.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
