"""Render actual Optiland surface rims and recorded ray intersections."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
from matplotlib.font_manager import FontProperties
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from optiland.rays import RealRays


COLORS = {"prompt":"#c36614", "cavity":"#8c3d82", "reference":"#1e64a1", "outer":"#87929b"}
LABELS = {"prompt":"Sample: cavity-mouth return", "cavity":"Sample: first backplate return",
          "reference":"Reference: moving mirror", "outer":"Outer window ghost"}
BASIS = np.array([[0., 0., -1.], [0., 1., 0.], [1., 0., 0.]])
P1 = np.array([-100., 0., .9575412395817])


def rim(surface):
    phi = np.linspace(0., 2*np.pi, 100)
    r = float(surface.aperture.r_max)
    x, y = r*np.cos(phi), r*np.sin(phi)
    z = np.broadcast_to(surface.geometry.sag(x, y), x.shape)
    zeros = np.zeros_like(x)
    ones = np.ones_like(x)
    probe = RealRays(x=x, y=y, z=z, L=zeros, M=zeros, N=ones,
                     intensity=ones, wavelength=.4*ones)
    surface.geometry.globalize(probe)
    return np.column_stack((probe.x, probe.y, probe.z))


def points(rows):
    return np.array([row["xyz_mm"] for row in rows])


def surface_at(model, name):
    return next(s for s in model.surfaces.surfaces if s.comment == name)


def chief_case(cases):
    case = next(c for c in cases if c["wavelength_nm"] == 400 and c["roi"] == c["pupil"] == 0)
    return case, {x["path"]: x for x in case["paths"] if x["shift_mm"] == 0}


def plot_arm(ax, traces, launch, models):
    order = ("reference", "prompt", "cavity", "outer")
    for key in order:
        rows = traces[key]["arm"]
        p = np.vstack((launch, points(rows)))
        style = {"reference":"-", "prompt":"-", "cavity":":", "outer":"--"}[key]
        ax.plot(p[:,0], p[:,2], style, color=COLORS[key], lw=2.1 if key != "outer" else 1.2)
    elements = [("prompt", "BS front input", "BS"),
                ("prompt", "compensator front outbound", "Compensator"),
                ("prompt", "RF lower prompt reflection", "Sample"),
                ("reference", "scan mirror", "Scan mirror"),
                ("prompt", "P1", "P1")]
    offsets = [(8, 10), (-18, -19), (0, 33), (-83, -4), (5, 23)]
    for (key, name, label), (dx, dz) in zip(elements, offsets):
        edge = rim(surface_at(models[key], name))
        if name != "P1":
            ax.plot(edge[:,0], edge[:,2], color="#213548", lw=1.2)
        center = edge.mean(axis=0)
        ax.annotate(label, center[[0,2]], center[[0,2]]+[dx,dz], fontsize=8,
                    arrowprops=dict(arrowstyle="-", lw=.65, color="#74818b"))
    ax.scatter([launch[0]], [launch[2]], c="#18334e", s=10)
    ax.text(9, -102, "P0", fontsize=8)
    ax.set(xlabel="FTS X (mm)", ylabel="FTS Z (mm)", xlim=(-120, 255), ylim=(-118, 260))
    ax.set_aspect("equal")
    ax.grid(alpha=.14)
    ax.set_title("B   Interferometer and recombination", loc="left", fontsize=11)


def plot_cavity(ax, traces, report):
    lower = np.array(report["RF_lower_vertex_mm"])
    for key in ("prompt", "cavity", "outer"):
        a = points(traces[key]["arm"])
        ax.plot(a[:,0]-lower[0], 1000*(a[:,1]-lower[1]), color=COLORS[key],
                ls={"prompt":"-", "cavity":"--", "outer":":"}[key], lw=2)
        hits = [row for row in traces[key]["arm"] if row["surface"].startswith(("RF ", "backplate"))]
        q = points(hits)-lower
        ax.scatter(q[:,0], 1000*q[:,1], color=COLORS[key], s=12, zorder=4)
    for x in (report["outer_vertex_mm"][0]-lower[0], 0., report["backplate_vertex_mm"][0]-lower[0]):
        ax.axvline(x, color="#34495b", lw=1, alpha=.7)
    ax.text(-2.97, -27, "Outer", fontsize=8)
    ax.text(-.06, -27, "Lower", ha="right", fontsize=8)
    ax.text(.12, -27, "Rear", fontsize=8)
    ax.fill_betweenx([-40, 40], -3, 0, color="#c6deee", alpha=.4, zorder=0)
    ax.fill_betweenx([-40, 40], 0, .1, color="#f3deba", alpha=.6, zorder=0)
    ax.set(xlim=(-3.5,.58), ylim=(-36, 36), xlabel="Relative X (mm)", ylabel="Relative Y (µm)")
    ax.set_title("C   Wedged window and 100 µm air gap", loc="left", fontsize=11)
    ax.text(.01, .96, "Planes marked at vertices", transform=ax.transAxes, va="top", fontsize=7)


def plot_fibers(ax, report, cases):
    for idx, xy in enumerate(report["fiber_centers_mm"]):
        ax.add_patch(Circle(xy, .1, facecolor="#e9f2f2", edgecolor="#466d72", lw=1))
        ax.text(xy[0]-.055, xy[1]+.055, str(idx), fontsize=8, color="#173847")
    markers = {"prompt":"o", "cavity":"x", "reference":"+"}
    for key, marker in markers.items():
        hits = [p["fiber_xy_mm"] for c in cases for p in c["paths"] if p["path"] == key and p["valid"]]
        ax.scatter(*np.array(hits).T, c=COLORS[key], s=10., marker=marker, alpha=.52)
    center = np.array(report["fiber_centers_mm"])[0]
    ax.set(xlim=(center[0]-.41, center[0]+.41), ylim=(-.41,.41), aspect="equal",
           xlabel="Fiber X (mm)", ylabel="Fiber Y (mm)")
    ax.set_title("D   Five cores, Ø200 µm", loc="left", fontsize=11)
    ax.grid(alpha=.13)


def draw(out, report, cases, models):
    case, traces = chief_case(cases)
    launch = np.array(case["p0_xyz_mm"])
    fig = plt.figure(figsize=(13.6, 9.4), facecolor="#fbfcfd")
    fig.subplots_adjust(left=.066, right=.975, bottom=.075, top=.89, hspace=.43, wspace=.35)
    grid = fig.add_gridspec(2, 3, height_ratios=(1.30, 1.0))
    whole = fig.add_subplot(grid[0, :], projection="3d")
    arms = fig.add_subplot(grid[1, 0])
    cavity = fig.add_subplot(grid[1, 1])
    fiber = fig.add_subplot(grid[1, 2])
    for key in ("outer", "reference", "prompt", "cavity"):
        trace = traces[key]
        path = (np.vstack((launch, points(trace["arm"])))-P1) @ BASIS
        whole.plot(*path[:, [2, 1, 0]].T, ls=":" if key in ("outer", "cavity") else "-",
                   color=COLORS[key], lw=2., label=LABELS[key])
    for key in ("reference", "cavity", "prompt"):
        trace = traces[key]
        exit_p1 = (points(trace["arm"])[-1]-P1) @ BASIS
        common = np.vstack((exit_p1, points(trace["relay"])))
        whole.plot(*common[:, [2, 1, 0]].T, color="#117d63", lw=2.6, alpha=.70,
                   label="Shared measurement relay" if key == "prompt" else None)
    for key, name in (("prompt", "BS front input"), ("prompt", "compensator front outbound"),
                      ("prompt", "RF outer outbound"), ("prompt", "RF lower prompt reflection"),
                      ("cavity", "backplate effective reflection"), ("reference", "scan mirror")):
        edge = (rim(surface_at(models[key], name))-P1) @ BASIS
        whole.add_collection3d(Poly3DCollection([edge[:, [2, 1, 0]]], facecolor="#64819b", edgecolor="#466274",
                                                linewidth=.55, alpha=.25))
    for number, surface in enumerate(models["finite_relay"].surfaces.surfaces[1:]):
        edge = rim(surface)
        whole.add_collection3d(Poly3DCollection([edge[:, [2, 1, 0]]], facecolor="#5a968b", edgecolor="#306957",
                                                linewidth=.65, alpha=.3))
        if number not in (2, 3):
            p = edge.mean(axis=0)
            offsets = {0: (30, 0, 30), 1: (55, 20, -72), 4: (70, 40, 65)}
            dz, dy, dx = offsets[number]
            whole.text(p[2]+dz, p[1]+dy, p[0]+dx,
                       {0: "Primary", 1: "Fold", 4: "Five-core receiver"}[number], fontsize=8)
    p = (rim(surface_at(models["finite_relay"], "corrector front"))).mean(axis=0)
    whole.text(p[2]-115, p[1]-25, p[0]-65, "Corrector", fontsize=8)
    whole.text(-125, -50, 115, "P0 / BS / arms", fontsize=8)
    whole.scatter(*common[:, [2, 1, 0]].T, color="#117d63", s=9, depthshade=False)
    whole.set(xlim=(-125, 2380), ylim=(-90, 720), zlim=(-130, 230),
              xlabel="P1 Z (mm)", ylabel="P1 Y (mm)", zlabel="P1 X (mm)",
              xticks=[0, 600, 1200, 1800, 2300], yticks=[0, 300, 600], zticks=[0, 200])
    whole.set_box_aspect((5.2, 1.8, 1.35), zoom=1.1)
    whole.view_init(elev=27., azim=-73.)
    whole.tick_params(pad=1, labelsize=8)
    for a in (whole.xaxis, whole.yaxis, whole.zaxis):
        a.labelpad = 5
    whole.set_title("A   Continuous optical path in the P1 frame", loc="left", fontsize=12)
    handles, labels = whole.get_legend_handles_labels()
    fig.legend(handles, labels, loc="center left", bbox_to_anchor=(.07,.76), frameon=False, fontsize=8.5)
    plot_arm(arms, traces, launch, models)
    plot_cavity(cavity, traces, report)
    plot_fibers(fiber, report, cases)
    fig.suptitle("Fixed-sample-arm Michelson • Optiland geometry", fontsize=17, color="#17334b")
    fig.savefig(Path(out)/"complete_optical_path.png", dpi=190)
    fig.savefig(Path(out)/"complete_optical_path.pdf")
    plt.close(fig)
    draw_schematic(out, report)

def draw_schematic(out, report):
    font_path = Path("C:/Windows/Fonts/msyh.ttc")
    font = FontProperties(fname=str(font_path)) if font_path.exists() else FontProperties(family="Noto Sans CJK SC")
    fig, ax = plt.subplots(figsize=(16, 8.6), facecolor="#f7fafc")
    fig.subplots_adjust(left=.025, right=.975, bottom=.04, top=.975)
    ax.set(xlim=(0, 16), ylim=(0, 8.7))
    ax.axis("off")
    ink, fixed, ref, shared, rear, ghost = "#17334b", "#b6570f", "#1d67ab", "#11745d", "#8c3d82", "#75818b"

    def label(x, y, text, size=11, color=ink, align="left"):
        ax.text(x, y, text, color=color, fontsize=size, fontproperties=font, ha=align, va="center")

    def box(x, y, width, name, detail, color):
        patch = FancyBboxPatch((x-width/2, y-.45), width, .90,
                               boxstyle="round,pad=.03,rounding_size=.10",
                               fc="white", ec=color, lw=1.45, zorder=3)
        ax.add_patch(patch)
        label(x, y+.14, name, 13, color, "center")
        label(x, y-.18, detail, 9.4, ink, "center")

    def arrow(a, b, color, style="-", head=True):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>" if head else "-",
                                    mutation_scale=11, lw=1.8, linestyle=style,
                                    color=color, shrinkA=0, shrinkB=0, zorder=2))

    radius = report["new_primary_radius_mm"]
    distance = report["new_fold_to_fiber_mm"]
    slope = report["new_corrector_slopes"]
    plate_angle = np.rad2deg(np.arctan(np.linalg.norm(slope)))
    label(.40, 8.25, "固定样品臂迈克耳孙干涉仪", 26)
    label(.42, 7.78, "五个原样品物点成像到同一五芯阵列   |   200–600 nm 几何设计", 13, "#4a6479")

    label(4.55, 7.24, "固定样品臂", 13, fixed)
    sample_boxes = [
        (5.82, 1.95, "补偿片", "C79-80 · 3 mm"),
        (8.30, 2.15, "样品前窗", "3 mm · 楔角 0.5°"),
        (10.73, 1.9, "空气腔", "名义腔长 100 µm"),
        (13.28, 2.32, "背板有效反射面", "HSQ/PSS/SOC/TiO2/Cu"),
    ]
    for x, width, name, detail in sample_boxes:
        box(x, 6.56, width, name, detail, fixed)
    arrow((3.65, 5.0), (3.65, 6.72), fixed, head=False)
    arrow((3.65, 6.72), (4.81, 6.72), fixed)
    arrow((4.81, 6.37), (3.88, 6.37), fixed, head=False)
    arrow((3.88, 6.37), (3.88, 5.0), fixed)
    for left, right in ((6.83, 7.20), (9.40, 9.75), (11.71, 12.09)):
        arrow((left, 6.72), (right, 6.72), fixed)
        arrow((right, 6.42), (left, 6.42), rear, "--")
    arrow((7.20, 6.21), (6.83, 6.21), fixed)
    label(8.30, 5.87, "外窗反光另计，主镜口径外", 9.6, ghost, "center")
    label(12.05, 5.87, "腔口反光从前窗返回，后板首返双过空气腔", 9.6, fixed, "center")

    box(1.30, 4.53, 1.98, "准直宽带照明", "P0 样品前接口", ink)
    box(3.76, 4.53, 1.89, "共用分束器", "45° · C79-80 · 3 mm", ink)
    arrow((2.32, 4.53), (2.78, 4.53), ink)
    box(5.62, 4.53, 1.14, "测量端", "P1 参考面", shared)
    box(7.70, 4.53, 1.92, "球面主镜", f"R {radius:.1f} mm · Ø100", shared)
    box(9.77, 4.53, 1.37, "折转镜", "Ø40 mm", shared)
    box(11.89, 4.53, 1.95, "平板校正片", f"5.982 mm · {plate_angle:.2f}°", shared)
    box(14.40, 4.53, 2.28, "五芯接收面", "Ø200 µm · 芯距约 250 µm", shared)
    for left, right in ((4.74, 5.02), (6.22, 6.71), (8.70, 9.04), (10.49, 10.88), (12.90, 13.22)):
        arrow((left, 4.53), (right, 4.53), shared)
    label(9.86, 3.84, f"近 1:1 有限共轭   |   折转镜至纤端 {distance:.1f} mm", 10.7, shared, "center")

    arrow((3.63, 4.07), (3.63, 2.70), ref)
    arrow((3.90, 2.70), (3.90, 4.07), ref)
    box(3.76, 2.22, 2.22, "参考臂扫描镜", "名义 200 mm · 行程 ±4 mm", ref)
    label(4.98, 2.24, "参考回光在同一分束器合束", 10.5, ref)

    cores = [(14.4,2.14,0), (13.74,2.14,1), (15.06,2.14,2), (14.4,2.66,3), (14.4,1.62,4)]
    size = .16
    for x, y, j in cores:
        ax.add_patch(Circle((x,y), size, fc="#e1f2eb", ec=shared, lw=1.1))
        label(x, y, str(j), 10, shared, "center")
    label(14.4, 1.12, "图中为物方 ROI 编号", 9.5, shared, "center")

    ax.plot([.42, 15.58], [.76, .76], color="#cfdae3", lw=1)
    label(.44, .42, "元件连线示意，长度未按比例。光路尺寸、光线交点和样品回波分别见 Optiland 追迹图与数值文件。", 10, "#4a6479")
    fig.savefig(Path(out)/"complete_layout_zh.png", dpi=190)
    fig.savefig(Path(out)/"complete_layout_zh.pdf")
    plt.close(fig)
