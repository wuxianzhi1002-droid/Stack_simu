"""Chinese 300 dpi panels and rendering-space checks for labels and legends."""
import sys

sys.dont_write_bytecode = True
from design import FACTORS, OUT, PRIORS, ROUTES, TEN, atomic_json, read_json
import csv
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.legend import Legend
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text
from matplotlib.ticker import MaxNLocator
import numpy as np
from PIL import Image

LABELS = {factor: data[0] for factor, data in FACTORS.items()}
BARS = ("#236B9A", "#B74724")
DIRECTIONS = {"forward": "正向加压", "reverse": "反向去除"}
FILENAME = (
    "fig1_tier2_ablation_pareto.png",
    "fig2_failure_mode_and_error_q95.png",
    "fig3_prior_2nm_and_b3_air_split.png",
)


def defaults():
    path = Path("C:/Windows/Fonts/msyh.ttc")
    fontManager.addfont(str(path))
    mpl.rcParams.update({
        "font.family": FontProperties(fname=path).get_name(),
        "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
        "axes.unicode_minus": False, "figure.facecolor": "#FFFFFF",
        "text.color": "#1D2830", "axes.labelcolor": "#1D2830",
        "xtick.color": "#1D2830", "ytick.color": "#1D2830",
    })


def records(name):
    with (OUT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ranked(rows, direction, route, prior, n=10):
    return sorted((r for r in rows if (
        r["direction"], r["route"], r["prior"]
    ) == (direction, route, prior)), key=lambda r: int(r["rank"]))[:n]


def header(fig, grid, title, handles=()):
    heading = fig.add_subplot(grid)
    heading.set_axis_off()
    heading.text(0.5, 0.72 if handles else 0.5, title, ha="center", va="center",
                 fontsize=18, weight="bold", transform=heading.transAxes)
    if handles:
        heading.legend(handles=handles, loc="lower center", ncol=len(handles),
                       frameon=False, bbox_to_anchor=(0.5, 0.02), borderaxespad=0.)


def pareto(rows, effects):
    fig = plt.figure(figsize=(15.4, 8.1), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=(1.05, 7.))
    header(fig, gs[0, :], "无膜厚先验下十项扰动的综合通过率变化", [
        Patch(facecolor=BARS[0], label="正向加压跌落"),
        Patch(facecolor=BARS[1], label="反向去除挽回"),
        Patch(facecolor="white", edgecolor="#15222B", linewidth=1.4, label="正向前三项"),
        Line2D([], [], color="#39434B", linestyle="--", label="联合档位跌幅"),
    ])
    lookup = {(x["route"], x["prior"]): x for x in effects["effects"]}
    values = [float(row["oriented_effect_pp"]) for row in rows if row["prior"] == "A01"]
    lo, hi = min(values + [0]), max(values + [x["joint_loss_pp"] for x in lookup.values() if x["prior"] == "A01"])
    width = max(hi - lo, 1)
    for i, route in enumerate(ROUTES):
        ax = fig.add_subplot(gs[1, i])
        fwd, rev = [ranked(rows, direction, route, "A01") for direction in DIRECTIONS]
        order = [row["group"] for row in fwd]
        reverse = {row["group"]: row for row in rev}
        selected = effects["top3_selected"][route]
        y = np.arange(len(order))
        for shift, series, color in (
            (-0.19, fwd, BARS[0]), (0.19, [reverse[group] for group in order], BARS[1]),
        ):
            ax.barh(y + shift, [float(row["oriented_effect_pp"]) for row in series], height=0.36,
                    color=color,
                    edgecolor=["#15222B" if group in selected else color for group in order],
                    linewidth=[1.5 if group in selected else 0 for group in order])
        joint = lookup[route, "A01"]["joint_loss_pp"]
        ax.axvline(joint, linestyle="--", color="#39434B", linewidth=1.25)
        ax.axvline(0, color="#A0ACB0", linewidth=0.9)
        ax.grid(axis="x", color="#E4E9EC", linewidth=0.75)
        ax.set_axisbelow(True)
        ax.set_title(f"{ROUTES[route]}  ·  联合档位跌幅 {joint:.1f} 个百分点", fontsize=13, pad=12)
        ax.set(yticks=y, yticklabels=[LABELS[g] for g in order],
               xlabel="跌落或挽回（百分点）", xlim=(lo - width * .07, hi + width * .1))
        left, right = ax.get_xlim()
        ticks = MaxNLocator(nbins=7).tick_values(left, right)
        ax.set_xticks([tick for tick in ticks if left <= tick <= right])
        ax.invert_yaxis()
    return fig


def heat(ax, data, ylabels, xlabels, title, *, diverging=False, vmin=None, vmax=None):
    data = np.asarray(data)
    vmin = float(data.min()) if vmin is None else vmin
    vmax = float(data.max()) if vmax is None else vmax
    image = ax.imshow(data, aspect="auto", cmap="RdBu_r" if diverging else "Blues",
                      vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks(range(len(xlabels)), xlabels)
    ax.set_yticks(range(len(ylabels)), ylabels)
    ax.tick_params(length=0, pad=5)
    ax.set_title(title, fontsize=12, pad=9)
    for (y, x), value in np.ndenumerate(data):
        rgb = image.cmap(image.norm(value))[:3]
        lightness = np.dot(rgb, [.2126, .7152, .0722])
        text = f"{value:+.2g}" if diverging else f"{value:.0f}"
        ax.text(x, y, text if value != 0 else "0", ha="center", va="center",
                color="white" if lightness < 0.47 else "#15222B", fontsize=11)
    for spine in ax.spines.values():
        spine.set_visible(False)


def failures(rows):
    fig = plt.figure(figsize=(13.7, 9.5), layout="constrained")
    gs = fig.add_gridspec(3, 2, height_ratios=(.52, 4., 4.), width_ratios=(1.65, 1))
    header(fig, gs[0, :], "无膜厚先验下正向前六项的超限与误差")
    focus = {route: ranked(rows, "forward", route, "A01", 6) for route in ROUTES}
    flags = ("fail_L0", "fail_5roi", "fail_film5nm", "fail_tilt")
    metrics = ("max_5roi_nm_q95_delta_from_base", "max_film_abs_nm_q95_delta_from_base")
    count_maximum = max(int(r[key]) for rr in focus.values() for r in rr for key in flags)
    span = max(abs(float(r[key])) for rr in focus.values() for r in rr for key in metrics)
    for i, route in enumerate(ROUTES):
        recs = focus[route]
        heat(fig.add_subplot(gs[i + 1, 0]), [[int(r[k]) for k in flags] for r in recs],
             [LABELS[r["group"]] for r in recs], ["中心", "五区最大", "四膜最大", "双轴最大倾角"],
             f"{ROUTES[route]}  ·  超限例数（可重叠）", vmin=0, vmax=max(count_maximum, 1))
        heat(fig.add_subplot(gs[i + 1, 1]), [[float(r[k]) for k in metrics] for r in recs],
             [""] * len(recs), ["五区最大误差", "四膜最大误差"],
             "误差第 95 百分位增量（nm）", diverging=True, vmin=-max(span, 1e-9), vmax=max(span, 1e-9))
    return fig


def prior_and_air(rows, air):
    fig = plt.figure(figsize=(15.9, 13.1), layout="constrained")
    gs = fig.add_gridspec(4, 2, height_ratios=(.55, 4.4, 4.4, 4.05))
    header(fig, gs[0, :], "膜厚先验对扰动排序的影响与空气折射率对照")
    for i, direction in enumerate(DIRECTIONS, 1):
        for j, route in enumerate(ROUTES):
            first, second = [ranked(rows, direction, route, prior) for prior in PRIORS]
            lookup = {r["group"]: int(r["rank"]) for r in second}
            heat(fig.add_subplot(gs[i, j]), [[int(r["rank"]), lookup[r["group"]]] for r in first],
                 [LABELS[r["group"]] for r in first], list(PRIORS.values()),
                 f"{ROUTES[route]}  ·  {DIRECTIONS[direction]}排名", vmin=1, vmax=10)
    air_index = {(r["direction"], r["route"], r["prior"], r["effect"]): r for r in air}
    amplitude = "common_amplitude_1_to_3ppm"
    differential = "3ppm_common_to_independent"
    all_values = [abs(float(r["delta_pp"])) for r in air if r["effect"] in (amplitude, differential)]
    span = max(max(all_values), 1e-9)
    for i, direction in enumerate(DIRECTIONS):
        ylabels = []
        data = []
        for route in ROUTES:
            for prior in PRIORS:
                ylabels.append(f"{ROUTES[route]} · {PRIORS[prior]}")
                data.append([float(air_index[direction, route, prior, effect]["delta_pp"])
                             for effect in (amplitude, differential)])
        heat(fig.add_subplot(gs[3, i]), data, ylabels,
             ["共模幅值 1 至 3 ppm", "3 ppm 共模改为双臂独立"],
             f"{DIRECTIONS[direction]}背景下空气折射率对照（通过率变化，百分点）",
             diverging=True, vmin=-span, vmax=span)
    return fig


def visible_text(fig, renderer):
    result = []
    for artist in fig.findobj(Text):
        if not artist.get_visible() or not artist.get_text().strip():
            continue
        # Matplotlib prepares both sides of each tick, including sides it did not draw.
        bounds = artist.get_window_extent(renderer)
        if bounds.width > 1 and bounds.height > 1:
            result.append((artist.get_text(), bounds))
    return result


def check_layout(fig):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    labels = visible_text(fig, renderer)
    collisions = []
    outside = []
    plot_axes = [ax for ax in fig.axes if ax.axison]
    for i, (label, box) in enumerate(labels):
        if not (fig.bbox.contains(box.x0, box.y0) and fig.bbox.contains(box.x1, box.y1)):
            outside.append(label)
        for other, other_box in labels[i + 1:]:
            if min(box.x1, other_box.x1) - max(box.x0, other_box.x0) > 1 and (
                min(box.y1, other_box.y1) - max(box.y0, other_box.y0) > 1
            ):
                collisions.append([label, other])
    legend_overlaps = [
        str(legend.get_title().get_text())
        for legend in fig.findobj(Legend)
        for ax in plot_axes
        if legend.get_window_extent(renderer).overlaps(ax.get_window_extent(renderer))
    ]
    return {"visible_text_count": len(labels), "text_collisions": collisions,
            "outside_canvas": outside, "legend_plot_overlaps": legend_overlaps}


def render():
    defaults()
    rows = records("factor_rankings.csv")
    air = records("air_split_paired.csv")
    effects = read_json(OUT / "interaction_and_top3.json")
    functions = ((pareto, (rows, effects)), (failures, (rows,)), (prior_and_air, (rows, air)))
    audit = {}
    for name, (plot, args) in zip(FILENAME, functions):
        fig = plot(*args)
        fig.set_dpi(300)
        result = check_layout(fig)
        path = OUT / "figures" / name
        fig.savefig(path, dpi=300)
        plt.close(fig)
        with Image.open(path) as png:
            assert png.format == "PNG"
            result.update(dpi=list(png.info["dpi"]), width_px=png.width, height_px=png.height)
        audit[name] = result
    atomic_json(OUT / "figure_layout_audit.json", audit)
    for result in audit.values():
        assert all(abs(dpi - 300) < 0.02 for dpi in result["dpi"])
        assert not any(result[key] for key in ("text_collisions", "outside_canvas", "legend_plot_overlaps")), result
    return len(audit)
