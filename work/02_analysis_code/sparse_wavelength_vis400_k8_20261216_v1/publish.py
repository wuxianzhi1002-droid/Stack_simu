"""Generate the L2 report and verified delivery manifest."""
from __future__ import annotations

import platform
import sys
from collections import Counter

from audit_freeze import CODE, OUT, ROOT, VERSIONS, as_repo, digest, read, write
from design import CONTROLS, NEW
from score_cases import FILMS, read_csv

import numpy as np
import scipy

HERE = CODE / OUT.name
REPORT = ROOT / "wiki/04_Experiments/Sparse_Wavelength_Vis400_600_K8_20261216_v1.md"
LOG = ROOT / "wiki/log.md"
SOURCES = ROOT / "wiki/sources.md"
INDEX = ROOT / "wiki/05_CodeNotes/Analysis_Code_Function_Index.md"
MARKER = "<!-- sparse_wavelength_vis400_k8_20261216_v1 -->"
LABEL = dict(zip((*NEW, *CONTROLS), ("Vis400 D-opt", "Vis400 E-opt", "Opt250 D-opt", "FullUV E-opt")))
BUDGET = dict(zip(("equal_1s", "equal_20s", "eq99x_eta030_20s"),
                  ("等总功率 1 s", "等总功率 20 s", "EQ-99X 0.30、20 s")))
SOURCE = {
    "specialty": "专项实算", "matched_local_supplement": "K10 同口径补算",
    "frozen_v3_row_rescore": "_v3 逐例重计", "frozen_v4_row_rescore": "_v4 逐例重计",
}


def fmt(value):
    return f"{float(value):.4g}"


def ci(row, key):
    return (f'{row[key+"_k"]}/{row["n"]} '
            f'[{100*row[key+"_wilson_lo"]:.1f}, {100*row[key+"_wilson_hi"]:.1f}]%')


def quant(row, key):
    return f"{fmt(row[key + '_median'])} / {fmt(row[key + '_Q95'])}"


def table(head, rows):
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in (head, ["---"] * len(head), *rows))


def link(name):
    return f"[{name}](../../{as_repo(OUT / name)})"


def fig(name, caption):
    return f"![{caption}](../../{as_repo(OUT / name)})"


def main_totals(stats):
    out = []
    for stage, regime, topic in [("M3","C3_floor001_closedPZT","名义点"),("M4","A01","跨工况")]:
        results = []
        for cfg in NEW:
            r = next(r for r in stats if (r["stage"], r["regime"], r["config"]) == (stage, regime, cfg))
            vals = [ci(r, k) for k in ("films_lt_1p0", "films_lt1_and_L0", "films_lt1_and_geometry")]
            results.append(f"{LABEL[cfg]} 为 {', '.join(vals)}")
        out.append(f"- **{topic} {stage} {regime}**。依次为四膜均 $<1.0\\,\\mathrm{{nm}}$、四膜与腔长联合、"
                   f"四膜与几何联合。{'。'.join(results)}。")
    return out


def score_table(stats, stage):
    flags = ("films_lt_1p0", "films_lt1_and_L0", "films_lt1_and_geometry", "geometry",
             "fringe_skip", "bound_PSS", "converged")
    return table(
        ["配置","来源","工况","四膜 <1 nm","四膜+腔长","四膜+几何","几何","跳纹","PSS 触边","收敛","ADC 饱和帧"],
        [[LABEL[r["config"]], SOURCE[r["source"]], r["regime"], *[ci(r,k) for k in flags],
          r["adc_saturation_count"]] for r in stats if r["stage"] == stage],
    )


def visibility_tables():
    src = read_csv(OUT / "m2_visibility_201nm.csv")
    grid = {1: {}, 2: {}}
    for r in src:
        grid[int(r["grid_refine"])][(float(r["fwhm_nm"]), float(r["wavelength_nm"]), r["case_id"])] = r
    summary = []
    for dl in (0.05, 0.10):
        for wl in (400, 500, 597, 599, 600):
            g = [r for (a,b,_),r in grid[1].items() if a == dl and b == wl]
            summary.append([dl, wl, fmt(max(float(r["rf_visibility"]) for r in g)),
                            f'{min(float(r["cavity_visibility_min_roi"]) for r in g):.6f}–'
                            f'{max(float(r["cavity_visibility_max_roi"]) for r in g):.6f}',
                            fmt(max(float(r["rf_minus_clean_max_abs_complex"]) for r in g))])
    cols = ("rf_visibility","cavity_visibility_min_roi","rf_minus_clean_max_abs_complex")
    diff = [max(abs(float(r[k])-float(grid[2][idx][k])) for idx,r in grid[1].items()) for k in cols]
    assert len(grid[1]) == len(grid[2]) == 2010
    return summary, diff


def closures(cases):
    m2 = read(OUT / "m2_integral_verification.json")
    data = []
    for cfg in NEW:
        d = [r for r in cases if r["stage"] == "M2" and r["config"] == cfg]
        exact = next(r for r in d if r["regime"] == "closure")
        approx = next(r for r in d if r["regime"] == "integrated_no_RF")
        ref = next(r for k,r in m2.items() if cfg in k)
        d_e = fmt(ref["fit"]["four_step_demod_max_abs_difference"])
        data.extend([
            [LABEL[cfg],"代数观测、冻结反演",fmt(exact["algebraic_demod_max_abs_error"]),
             fmt(exact["abs_L0_nm"]),fmt(exact["abs_max_film_nm"]),"通过"],
            [LABEL[cfg],"积分观测、同模积分复核",d_e,fmt(abs(ref["signed_errors"][0])),
             fmt(max(abs(x) for x in ref["signed_errors"][3:7])),
             "通过" if ref["closure_pass"] else "未通过"],
            [LABEL[cfg],"积分观测、冻结反演",d_e,fmt(approx["abs_L0_nm"]),fmt(approx["abs_max_film_nm"]),
             "腔长与膜厚未达闭合门限"],
        ])
    return data


def make_report(audit):
    m1 = read(OUT / "m1_design.json")
    stats = read(OUT / "all_group_statistics.json")
    cases = read_csv(OUT / "all_case_scores.csv")
    count = Counter(r["stage"] for r in cases if r["source"] in ("specialty","matched_local_supplement"))
    latest = audit["after"]
    mismatch = {k for v in latest["manifest_checks"].values() for k in v["differences"]}
    check_count = sum(v["checked"] for v in latest["manifest_checks"].values())
    selected = [r for r in m1["metrics"] if r["selection"] in (m1["downstream_selection"],"frozen_k10")]
    vis, grid_diff = visibility_tables()
    halving = f"{m1['jacobian_step_halving']:.3g}"
    lines = [
        "# 验证 B 400–600 nm、K=8、100 µm 八参数反演专项", "",
        "## 核心结论速览", "",
        *main_totals(stats),
        "- **可见光条件数升高**。D-opt 和 E-opt 的八参缩放条件数为 4,007 和 3,329，冻结对照为 287 和 231。"
        "EQ-99X 滤光 20 s 下，可见光两组的 PSS 1σ CRLB 为 0.290 和 0.252 nm，冻结对照为 0.0318 和 0.0288 nm。",
        f"- **RF 长波泄漏**。600 nm 的 RF 残余可见度在 0.05 nm 线宽下为 {vis[4][2]}，0.10 nm 下为 {vis[9][2]}。"
        "两组无 RF 同模积分闭合均通过。", "",
        "方括号内区间为 Wilson 95% CI。几何联合包含腔长和双轴倾角门槛。", "",
        "## 术语与符号", "",
        table(["术语","定义"], [
            ["$L_0,\\beta_x,\\beta_y$","中心腔长、双轴样品倾角"],
            ["HSQ、PSS、SOC、TiO₂","四层共享膜厚"],
            ["$\\Delta Z_{\\mathrm{arm}}$","参考臂轴向偏置"],
            ["RF、ROI、PZT","参考窗、取样区、压电相移器"],
            ["D-opt、E-opt","容差归一化 Fisher 行列式与最小特征值准则"],
            ["CRLB、WLS、MAP","Cramér–Rao 下界、加权最小二乘和最大后验估计"],
            ["A00、A01、A11","无先验 WLS、无先验加 0.01 底噪、加 0.01 底噪与膜厚先验"],
            ["B1b、E2、B3、D1、B2","吸收系数扰动、参考臂色度损耗、空气折射率、ROI 配准、样品漂移和振动"],
        ]), "",
        "## M1　选波与 Fisher 信息", "",
        "400–600 nm 以 1 nm 步长取 201 点。冻结名义点 theta_opt、0.05 nm 线宽和零参考臂偏置时，"
        f"中心差分缩放步长 $10^{{-4}}$ 减半的最大列相对差为 {halving}，低于 $10^{{-6}}$。"
        "沿用 _v2 的贪心选波和最多三轮单点交换。八参 Fisher 容差依序为 1 nm、两轴各 0.002°、四膜各 0.5 nm、1 nm。", "",
        table(["选波口径","D-opt 波长（nm）","E-opt 波长（nm）"], [
            [BUDGET[k],*[", ".join(f"{w:g}" for w in sel[cfg]) for cfg in NEW]]
            for k,sel in m1["selection_by_budget_nm"].items()
        ]), "",
        "下游 M2–M4 使用等总功率 20 s 的两组选波。等总功率 1 s 只改变 E-opt 波长，EQ-99X 滤光改变两组波长。"
        "按各自实际入选通道重新计算通量、反馈电阻和 CRLB。两组 K10 波长取冻结 _v3，分别为 "
        + " nm 和 ".join(", ".join(f"{w:g}" for w in m1["downstream_wavelengths_nm"][cfg]) for cfg in CONTROLS) + " nm。", "",
        table(["配置","噪声口径","条件数","$\\rho_{L_0,\\Delta Z}$","$\\rho_{\\rm PSS,SOC}$",
               "$\\rho_{\\rm HSQ,PSS}$","八参 1σ，按参数表顺序"], [
            [LABEL[r["config"]],BUDGET[r["regime"]],fmt(r["scaled_condition"]),
             *[fmt(r["correlation"][i][j]) for i,j in ((0,7),(4,5),(3,4))],
             ", ".join(fmt(v) for v in r["sigma_1"].values())] for r in selected
        ]), "",
        "条件数使用未加统计权重的缩放 Jacobian。相关矩阵由加权 Fisher 的逆归一化。倾角 CRLB 使用度，其余使用 nm。"
        f"各口径完整 $8\\times8$ 矩阵及换波影响见 {link('m1_correlation_matrices.csv')}、"
        f"{link('m1_crlb_comparison.csv')}、{link('m1_design.json')}。", "",
        fig("fig1_wavelength_condition_crlb.png","波长、条件数和 PSS CRLB"), "",
        "## M2　零噪声闭合与 RF 窗线宽对照", "",
        "无 RF 上表面宽窗代数闭合沿用 _v2。光谱积分观测经独立四步差分核查 GLS 解调。"
        "同模积分复核从 _v4 宽窗盲解出发，按积分模型做有界 WLS，求解仅读取封存观测。"
        "三项门限分别为 $10^{-12}$、$10^{-3}\\,\\mathrm{nm}$ 和 $10^{-4}\\,\\mathrm{nm}$。", "",
        table(["配置","闭合定义","最大解调差","腔长误差（nm）","最大膜误差（nm）","结果"],closures(cases)), "",
        "冻结 _v4 高斯相干近似与逐帧光谱积分的确定性差异保留于 C0、M3 和 M4。"
        f"无 RF 积分对照见 {link('m2_integral_verification.json')}。", "",
        "C0 复用 _v2 的五组配对温漂和参考臂偏置，分别算 0.05 和 0.10 nm FWHM。"
        "仅启用第一性原理积分及 0° 平行 3 mm C79-80 RF 窗、0.5% AR。"
        "RF 可见度是热修正后 RF 往返相位因子在归一化高斯线型上的积分模长。"
        "腔可见度采用腔首返回波与参考臂的差分相位。复反射残差为 RF 模型与无 RF 模型的归一化复场差，"
        "含参考臂相位，积分后取五 ROI 最大模长。", "",
        table(["FWHM（nm）","波长（nm）","RF 最大可见度","腔可见度范围","复反射残差"],vis), "",
        f"积分网格加密两倍后，RF 可见度、腔可见度和复反射残差最大变化为 {', '.join(fmt(x) for x in grid_diff)}。"
        f"600 nm 的 0.10 nm RF 可见度仍高于 $10^{{-10}}$。全 201 点见 {link('m2_visibility_201nm.csv')}。", "",
        table(["配置","FWHM","腔长",*FILMS,"最大膜误差"], [
            [LABEL[r["config"]],r["regime"].split("_")[-1],quant(r,"L0_nm"),
             *[quant(r,f"{f}_nm") for f in FILMS],quant(r,"max_film_nm")]
            for r in stats if r["stage"] == "M2" and r["regime"].startswith("C0")
        ]), "",
        f"该表为绝对误差中位数 / Q95，单位 nm。同种子逐层带符号偏差见 {link('all_case_scores.csv')} 的 M2 行。", "",
        "## M3　名义点 20 种子蒙特卡洛", "",
        "C1 采用 EQ-99X 0.05 nm 滤光、$\\eta=0.30$、20 s，只开启探测噪声。"
        "C2 采用 _v2 等总功率 1 s、零探测噪声，拆解 B1b、E2 和联合影响。"
        "C3/C4 采用 _v3 EQ-99X 0.30、20 s 全因子。三组均使用 0.05 nm 光谱积分、RF 窗及配对温漂和参考臂偏置。"
        "全因子组开启 B1b/E2/B3/D1/B2 Tier-1，使用闭环 PZT 0.2% 标定和 0.2 nm OPD 抖动、"
        "16-bit 同步监测与 24-bit ADC。底噪项通过 $\\sqrt{\\sigma_r^2+0.01^2}$ 进入权重。"
        "C4 使用冻结名义膜厚为中心的独立随机测量先验，标准差 0.5 nm。", "",
        "K10 同口径补算使用专项相同的 _v4 求解架构、种子和工况。_v3 逐例重计保留原求解器结果。", "",
        score_table(stats,"M3"), "",
        "单独开启 B1b 时，两组可见光配置的四膜误差均低于 1 nm 的样本都为 0/20，单独开启 E2 时均为 20/20。"
        "两组名义点 C3 底噪主工况的最大膜厚误差 Q95 分别为 8.95 nm 和 7.53 nm，PSS 触边 4/20 和 1/20。"
        "0.5 nm 膜厚先验使两组四膜通过率均达到 20/20，联合几何均为 10/20。", "",
        fig("fig2_nominal_film_error_ablation.png","名义点逐层膜误差与 B1b、E2 拆解"), "",
        "## M4　mid_100um 跨工况盲评", "",
        "直接读取 _v4 封存样本 ID 10–19 的原始真值，复用等总功率 1 s、闭环 PZT 和 Tier-1 全因子。"
        "A11 使用冻结表的先验中心和 0.5 nm 标准差。A00/A01 的权重、起点和残差仅使用观测和公开边界。"
        "K10 对照重计冻结逐例表，并核对样本 ID、真值、温漂及 ADC 饱和数。", "",
        score_table(stats,"M4"), "",
        "无先验 A01 的最大膜厚误差中位数两组均约 4.63 nm，冻结 Opt250 和 FullUV 对照分别为 0.903 和 0.886 nm。"
        "四组 A01 全部解收敛，且跳纹和主 ADC 饱和计数均为零。", "",
        fig("fig3_mid100_blind_benchmark.png","同十组样本的 A01 通过率和逐例误差"), "",
        "### 统计口径", "",
        "分母为各工况全部预定样本，M3 为 20，M4 为 10。跳纹为 $\\lvert\\Delta L_0\\rvert>100\\,\\mathrm{nm}$。"
        "膜厚距离任一对应搜索边界不超过 0.05 nm 时计触边。收敛按所选有界最小二乘解的成功状态计数。"
        "ADC 饱和记录 24-bit 主探测器模拟电子数达到满阱的实际计数，零探测噪声工况未启用量化分支。"
        "多个反演分支共享同一观测的饱和计数。", "",
        "几何达标要求 $\\lvert\\Delta L_0\\rvert<1.0\\,\\mathrm{nm}$ 且双轴最大绝对倾角误差 $<0.002^\\circ$。"
        "通过率严格按所列门限统计。中位数与 Q95 采用 NumPy 线性分位数，包含有参数估计的跳纹、触边及回退例。"
        f"同表提供逐膜和任一膜触边、全套误差分位数、四膜 0.5/1.0/1.5/2.0 nm 阈值和 Wilson 区间。{link('all_group_statistics.csv')}",
        "",
        f"逐例答案、种子、带符号误差及失败样本见 {link('all_case_scores.csv')} 和 {link('failure_cases.csv')}。", "",
        "## 模型边界与未验证项", "",
        "L2 适用冻结 13 路径标量 TMM、五 ROI、指定线宽与 100 µm 工况。"
        "盲反演使用 _v4 ROI 0 倾角不变粗扫、双轴扫描、八维差分进化与有界多起点最小二乘。"
        "LHS 48 组，四膜范围依次为 20–40、1–20、30–50、30–50 nm。"
        "$L_0$ 搜索 90–110 µm，$\\Delta Z_{\\mathrm{arm}}$ 搜索 −10 至 +10 µm。"
        "实机线型、RF 镀膜复相位、PZT 轨迹及 Tier-2 场耦合仍待验证。", "",
        "## 产物与复现索引", "",
        f"- 共封存 444 组观测，新增结果分支 M2 {count['M2']}、M3 {count['M3']}、M4 {count['M4']}。"
        "observations/ 保存复谱、解调帧和统计标准差，solutions/ 保存 DE 种群和局部拟合起止参数、残差及终止状态。",
        f"- 冻结前后 {latest['file_count']:,} 个文件路径、哈希和集合一致。历史清单对照 {check_count:,} 条记录，"
        f"Stage 2 完整输入签名核对 {latest['stage2_inventory_signature']['file_count']:,} 项。"
        f"首次快照已有 {len(mismatch)} 个旧版报告路径的历史 SHA-256 差异。{link('frozen_input_hashes.json')}",
        f"- 复现命令见 [REPRODUCE.md](../../{as_repo(HERE/'REPRODUCE.md')})。产物校验见 {link('manifest_sha256.json')}。",
    ]
    return "\n".join(lines) + "\n"


def append_once(path, text):
    if MARKER.encode() not in path.read_bytes():
        with path.open("ab") as out:
            out.write(("\n\n" + MARKER + "\n" + text + "\n").encode("utf-8"))


def indexes():
    append_once(LOG, f"- 2026-12-16 验证 B 400–600 nm、K=8、100 µm 专项完成 M1–M4 数值验证。报告 {as_repo(REPORT)}。")
    append_once(SOURCES, f"- 验证 B 可见光专项使用 work/02_analysis_code/{VERSIONS[2]}/common_baseline.py、"
                f"work/02_analysis_code/{VERSIONS[3]}/blind_solver_v4.py、work/04_results_and_datasets/{VERSIONS[3]}/blind_truth_table.json。"
                f"完整冻结来源、封存与历史清单核对见 {as_repo(OUT/'frozen_input_hashes.json')}。")
    entries = [
        ("audit_freeze.py","before/after；冻结目录及历史清单 → SHA-256 与文件集合","标准库"),
        ("design.py","冻结名义点与辐射度 → 波长及 Fisher 数据","NumPy、SciPy、冻结 _v2–_v4"),
        ("run_cases.py","generate/solve；工况和盲观测 → NPZ、八参解、搜索记录","NumPy、SciPy、冻结 _v2/_v4"),
        ("m2_checks.py","封存无 RF 观测和盲解 → 同模复核与 RF/腔可见度","NumPy、SciPy、冻结 _v3/_v4"),
        ("score_cases.py","盲解、封存真值和冻结逐例表 → 逐例评分和汇总","NumPy、冻结 _v4"),
        ("figures.py","设计与汇总 → 三幅 PNG、完整 CRLB/相关矩阵 CSV","Matplotlib、NumPy"),
        ("publish.py","评分与核验 → 报告、索引、核验后的交付清单","NumPy、SciPy、标准库"),
    ]
    append_once(INDEX, "### 验证 B 可见光八参专项（2026-12-16）\n\n"
                + table(["文件","接口及输入输出","依赖","版本与验证"], [
                    [as_repo(HERE/name),action,deps,"v1，已执行"] for name,action,deps in entries
                ]))


def self_check():
    import ast

    for path in HERE.glob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    plan = read(OUT / "case_plan.json")
    seal = read(OUT / "observation_seal.json")
    assert len(plan) == len(seal["observations"]) == 444
    assert len(list((OUT / "observations").glob("*.npz"))) == len(list((OUT / "solutions").glob("*.json"))) == 444
    groups = read(OUT / "all_group_statistics.json")
    assert len(groups) == 54
    assert sum(row["n"] for row in groups) == len(read_csv(OUT / "all_case_scores.csv")) == 824
    design = read(OUT / "m1_design.json")
    assert design["jacobian_step_halving"] < 1e-6 and len(design["wave_grid_nm"]) == 201
    for case in design["metrics"]:
        matrix = np.asarray(case["correlation"])
        np.testing.assert_allclose(matrix, matrix.T, atol=1e-10, rtol=0)
        np.testing.assert_allclose(np.diag(matrix), np.ones(8), atol=1e-12, rtol=0)
        assert case["rank"] == 8
    assert all(v["closure_pass"] for v in read(OUT / "m2_integral_verification.json").values())
    assert len(list(OUT.glob("fig*.png"))) == 3


def main():
    self_check()
    audit = read(OUT / "frozen_input_hashes.json")
    assert not any(audit["changes"].values())
    assert all(audit[k]["stage2_inventory_signature"]["matches"] for k in ("before","after"))
    REPORT.write_text(make_report(audit),encoding="utf-8")
    indexes()
    manifest = OUT / "manifest_sha256.json"
    files = sorted({p for d in (HERE,OUT) for p in d.rglob("*") if p.is_file() and p != manifest
                    and "plot_runtime" not in p.parts and p.suffix != ".tmp"} | {REPORT,LOG,SOURCES,INDEX})
    write(manifest, {
        "hash_algorithm": "SHA-256", "freeze_verified_unchanged": True,
        "freeze_file_count": audit["after"]["file_count"], "environment": {
            "python":sys.version,"platform":platform.platform(),"numpy":np.__version__,"scipy":scipy.__version__,
        }, "artifacts": {as_repo(p):digest(p) for p in files},
    })
    assert all(digest(ROOT / key) == value for key,value in read(manifest)["artifacts"].items())
    print(f"Verified {len(files)} artifact digests. Manifest {digest(manifest)}")


if __name__ == "__main__":
    main()


