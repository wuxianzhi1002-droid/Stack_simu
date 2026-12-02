"""Draw the B1 conceptual connection diagram; no scientific simulation is run.

Reproduction: run with the existing Anaconda Python from any working directory.
The default output is versioned; refuse overwrites unless explicitly requested.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, PathPatch
from matplotlib.path import Path as MplPath


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-overwrite", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve()
    root = source.parents[3]
    config_path = source.with_name("figure_config.json")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    output = root / config["output_relative"]
    output.mkdir(parents=True, exist_ok=True)
    stem = "B1_multifiber_connection_paper_v2"
    paths = {ext: output / f"{stem}.{ext}" for ext in ("png", "svg")}
    manifest_path = output / "delivery_manifest.json"
    if not args.allow_overwrite and any(p.exists() for p in [*paths.values(), manifest_path]):
        raise FileExistsError("Versioned outputs already exist; preserve them or use a new version.")
    font_path = Path(config["font_path"])
    font_manager.fontManager.addfont(str(font_path))
    font = font_manager.FontProperties(fname=str(font_path)).get_name()
    plt.rcParams.update({"font.family": font, "svg.fonttype": "none", "font.size": 12,
                         "axes.unicode_minus": False, "savefig.facecolor": "white"})
    fig = plt.figure(figsize=config["figure_inches"], facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1600), ylim=(0, 850))
    ax.set_aspect("equal")
    ax.axis("off")
    ink, muted, rule = "#25212B", "#66616B", "#DCD6DF"
    texts = []

    def text(x, y, s, size=12, color=ink, ha="center", va="center", weight="normal", **kw):
        item = ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                       fontweight=weight, linespacing=1.5, **kw)
        texts.append(item)
        return item

    def line(x1, y1, x2, y2, color=rule, lw=1, **kw):
        ax.plot([x1, x2], [y1, y2], color=color, lw=lw, **kw)

    def arrow(start, end, color=muted, lw=1.35, scale=12):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                    mutation_scale=scale, lw=lw, color=color,
                                    shrinkA=0, shrinkB=0))

    def panel(x, y, tag, title):
        text(x, y, f"({tag})", size=14, weight="bold", ha="left")
        text(x + 38, y, title, size=14, weight="bold", ha="left")

    def port(x, y, color, radius=15, label=None, fontsize=10):
        ax.add_patch(Circle((x, y), radius + 3, facecolor="white", edgecolor="#A8A1AD", lw=.8))
        ax.add_patch(Circle((x, y), radius, facecolor=color, edgecolor=color, lw=.7))
        if label:
            text(x, y, label, fontsize, "white", weight="bold")

    def fiber(start, end, color, left=105, right=105, lw=2.1):
        a, b = start, end
        path = MplPath([a, (a[0] + left, a[1]), (b[0] - right, b[1]), b],
                       [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])
        ax.add_patch(PathPatch(path, fill=False, edgecolor="white", lw=lw + 1.4))
        ax.add_patch(PathPatch(path, fill=False, edgecolor=color, lw=lw))

    text(800, 813, "B1｜五位置取样与单台成像光谱仪同步采集", 19, weight="bold")
    text(800, 777, "独立纤芯保留ROI身份  ·  出纤端重排  ·  同一曝光提取五条光谱", 12.5, muted)
    line(35, 752, 1565, 752, lw=1.1)
    panel(35, 719, "a", "共用成像与五位置取样")
    panel(555, 719, "b", "五根光纤独立重排")
    panel(1065, 719, "c", "成像分光与面阵记录")

    # (a) The relay is a functional block, not a substitute ray-trace drawing.
    for i, ch in enumerate(config["channels"]):
        dx, dy = ch["offset"]
        port(125 + 49 * dx, 588 + 49 * dy, ch["color"], 15, ch["label"])
        port(453 + 42 * dx, 588 + 42 * dy, ch["color"], 14, ch["label"])
    text(125, 493, "样品平面", 12, weight="bold")
    text(125, 466, "五个不同的ROI", 10.5, muted)
    arrow((184, 588), (228, 588))
    ax.add_patch(Rectangle((237, 554), 139, 68, facecolor="#F8F3F9", edgecolor="#7C5183", lw=1.2))
    text(306, 588, "共用反射\n成像系统", 12)
    arrow((384, 588), (403, 588), scale=10)
    text(453, 493, "共用像面", 12, weight="bold")
    text(453, 466, "五个独立入纤端", 10.5, muted)
    text(306, 430, "空间坐标由前端成像映射确定", 10.5, muted)
    arrow((505, 588), (541, 588), color="#8A7E90", scale=11)

    # (b) List the independent fibers topologically, not at physical input coordinates.
    # The cross geometry is already shown in (a); avoid drawing a wire through a core.
    end_ys = [681, 634, 587, 540, 493]
    for ch, y, y0 in zip(config["channels"], end_ys, [659, 623, 587, 551, 515]):
        x0 = 631
        fiber((x0 + 17, y0), (922, y), ch["color"], left=110, right=100)
        port(x0, y0, ch["color"], 13, ch["label"])
        port(936, y, ch["color"], 13, ch["label"])
    text(630, 456, "同(a)的五根光纤", 11)
    text(936, 456, "出纤：一列", 11)
    text(790, 425, "仅重排位置，不混光、不五等分", 10.5, muted)

    # (c) A long-slit imaging spectrograph; not the echelle detector format.
    ax.add_patch(Rectangle((1074, 522), 155, 130, facecolor="#F8F3F9", edgecolor="#7C5183", lw=1.2))
    text(1151, 587, "入口耦合 / 狭缝\n成像光谱仪", 11.5)
    detector_ys = [635, 611, 587, 563, 539]
    for ch, y0, yd in zip(config["channels"], end_ys, detector_ys):
        fiber((954, y0), (1065, yd), ch["color"], left=38, right=38, lw=1.6)
        arrow((1236, yd), (1292, yd), ch["color"], 1.2, 7)
    ax.add_patch(Rectangle((1299, 520), 243, 136, facecolor="#FCFBFD", edgecolor=ink, lw=1.25))
    for ch, y in zip(config["channels"], detector_ys):
        ax.add_patch(Rectangle((1307, y - 7), 227, 14, facecolor=ch["color"], alpha=.23, edgecolor="none"))
        line(1307, y, 1534, y, ch["color"], 1.5)
    text(1420, 682, "二维探测器", 12, weight="bold")
    arrow((1320, 500), (1524, 500), ink, 1, 8)
    text(1422, 478, "波长 λ", 10.5)
    text(1151, 471, "保留五个空间通道", 10.5, muted)
    text(1305, 425, "功能示意；不表示内部镜面结构", 10.5, muted)
    line(35, 394, 1565, 394, lw=1.1)

    # (d) Expanded sensor: each colored track covers several pixel rows.
    panel(35, 365, "d", "同一曝光中的五条光谱带与独立提取")
    text(1110, 365, "同一光纤：同一编号、同一颜色", 11, muted, ha="left")
    xleft, xright, ybottom, ytop = 187, 1044, 68, 309
    ax.add_patch(Rectangle((xleft, ybottom), xright - xleft, ytop - ybottom,
                           facecolor="#FAF9FB", edgecolor="#AFA6B4", lw=1))
    for x in range(xleft + 13, xright, 13):
        line(x, ybottom, x, ytop, "#EAE5EC", .35)
    for y in range(ybottom + 7, ytop, 7):
        line(xleft, y, xright, y, "#EAE5EC", .35)
    big_ys = [283, 236, 189, 142, 95]
    for ch, y in zip(config["channels"], big_ys):
        text(155, y, ch["label"], 12, ch["color"], ha="right", weight="bold")
        ax.add_patch(Rectangle((xleft + 1, y - 14), xright - xleft - 2, 28,
                               facecolor=ch["color"], alpha=.21, edgecolor="none"))
        for yy in [y - 10.5, y - 3.5, y + 3.5, y + 10.5]:
            line(xleft + 1, yy, xright - 1, yy, ch["color"], .45, alpha=.48)
        # Relative stripe modulation is only a visual cue, not spectral data.
        for xx in [259, 336, 439, 562, 679, 824, 961]:
            ax.add_patch(Rectangle((xx, y - 13), 3.0, 26, facecolor=ch["color"], alpha=.55, edgecolor="none"))
        arrow((1061, y), (1133, y), ch["color"], 1.2, 9)
        text(1151, y, f"{ch['label']} 通道光谱  S(λ)", 11.5, ch["color"], ha="left")
    arrow((210, 326), (1025, 326), ink, 1, 9)
    text(618, 344, "横向：波长 λ（各通道分别标定）", 11)
    arrow((91, 91), (91, 289), ink, 1, 9)
    text(56, 190, "纵向：光纤通道", 11, rotation=90)
    text(1298, 58, "一条谱带通常覆盖多行像素", 10.5, muted)
    text(613, 45, "示意像元与条带；并非测量或仿真光谱数据", 10, muted)
    text(800, 15, "原理示意 · 非等比例 · 非Zemax输出 · 不代表200–600 nm / 0.02 nm指标已满足", 10.2, muted)

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    frame = fig.bbox
    outside = []
    for item in texts:
        box = item.get_window_extent(renderer)
        if box.x0 < frame.x0 or box.y0 < frame.y0 or box.x1 > frame.x1 or box.y1 > frame.y1:
            outside.append(item.get_text())
    if outside:
        raise RuntimeError(f"Text outside figure: {outside}")
    fig.savefig(paths["png"], dpi=config["dpi"], metadata={"Description": config["scope"]})
    fig.savefig(paths["svg"], metadata={"Description": config["scope"], "Date": "2026-10-29"})
    plt.close(fig)
    manifest = {
        "figure_id": config["figure_id"], "status": "rendered_pending_visual_review",
        "scope": config["scope"], "python": sys.version, "executable": sys.executable,
        "platform": platform.platform(), "matplotlib": matplotlib.__version__,
        "font": str(font_path), "random_seed": "not used", "text_within_canvas": True,
        "source": [{"path": str(p.relative_to(root)), "sha256": sha256(p)} for p in [source, config_path]],
        "outputs": [{"path": str(p.relative_to(root)), "sha256": sha256(p), "bytes": p.stat().st_size}
                    for p in paths.values()],
        "channel_order": [ch["id"] for ch in config["channels"]], "notes": config["notes"],
        "scientific_simulation": False,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"outputs": [str(p) for p in paths.values()], "manifest": str(manifest_path),
                      "status": manifest["status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
