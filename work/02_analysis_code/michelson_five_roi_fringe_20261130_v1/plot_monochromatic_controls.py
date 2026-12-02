"""绘制已保存的单色结果；不运行仿真。请从任意目录调用本脚本。"""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.ticker import FixedLocator, FuncFormatter

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1/snr_v2"
parser = argparse.ArgumentParser(description="绘制已保存的单色对照结果")
parser.add_argument("--output", type=Path, default=DATA / "monochromatic_controls.png",
                    help="输出 PNG 路径；默认写入结果目录，已有文件不会被覆盖")
OUTPUT = parser.parse_args().output
WAVELENGTHS = [200, 400, 500, 600]
CASES = {
    "mirror": ("标准镜", "#2864A5", "o", "-"),
    "prompt": ("腔口反射", "#CC6B2B", "s", "--"),
    "back": ("背板首返", "#56853B", "^", "-."),
    "sample_sum": ("样品合成（腔口与首返相干合成）", "#A64767", "D", ":"),
}
FONT = FontProperties(fname="C:/Windows/Fonts/msyh.ttc")
plt.rcParams.update({"font.size": 11, "axes.unicode_minus": False, "figure.dpi": 150, "savefig.dpi": 300})


def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def collect(rows, value_column, time_check=False):
    values = {}
    seen = set()
    for row in rows:
        wavelength = int(row["wavelength_nm"])
        case = row["case"]
        roi = int(row["roi"])
        key = (wavelength, case, roi)
        if key in seen:
            raise ValueError(f"重复数据：{key}")
        seen.add(key)
        if time_check and abs(float(row["phase_exposure_s"]) - 0.01) > 1e-12:
            raise ValueError(f"每相位曝光时间不是 10 ms：{key}")
        values.setdefault((wavelength, case), []).append(float(row[value_column]))
    expected = {(w, c, roi) for w in WAVELENGTHS for c in CASES for roi in range(5)}
    if seen != expected:
        raise ValueError(f"数据组合不完整或出现额外组合：缺少 {expected - seen}；额外 {seen - expected}")
    return values


visibility = collect(read_rows("monochromatic_results.csv"), "V")
photons = collect(read_rows("snr_photons.csv"), "incident_photons_per_phase_for_SNR5", True)
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), layout="constrained")
for case, (label, color, marker, linestyle) in CASES.items():
    style = dict(label=label, color=color, marker=marker, linestyle=linestyle,
                 linewidth=2, markersize=6, markeredgecolor="white", markeredgewidth=0.6)
    axes[0].plot(WAVELENGTHS, [min(visibility[w, case]) for w in WAVELENGTHS], **style)
    axes[1].plot(WAVELENGTHS, [max(photons[w, case]) for w in WAVELENGTHS], **style)

axes[0].set_title("（a）五芯最小条纹可见度", fontproperties=FONT, loc="left")
axes[1].set_title("（b）五芯最大入射光子数需求", fontproperties=FONT, loc="left")
axes[0].set_ylabel("最小可见度 V", fontproperties=FONT)
axes[1].set_ylabel("每相位入射光子数 N（SNR = 5）", fontproperties=FONT)
axes[1].set_yscale("log")
axes[1].yaxis.set_major_locator(FixedLocator([50, 100, 200, 500]))
axes[1].yaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{value:g}"))
for ax in axes:
    ax.set_xlabel("波长（nm）", fontproperties=FONT)
    ax.set_xticks(WAVELENGTHS)
    ax.set_xlim(180, 620)
    ax.grid(True, which="major", color="#d5dbe0", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("单色对照：每相位曝光 10 ms", fontproperties=FONT, fontsize=15)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=False, prop=FONT)
if OUTPUT.exists():
    raise FileExistsError(f"为保留已有结果，拒绝覆盖：{OUTPUT}")
fig.savefig(OUTPUT, bbox_inches="tight")
plt.close(fig)
print(f"已保存：{OUTPUT}")
