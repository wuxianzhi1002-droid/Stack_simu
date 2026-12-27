"""Render the local report from tabulated outcomes."""
import csv
import sys

sys.dont_write_bytecode = True
from design import FACTORS, OUT, PRIORS, ROUTES, read_json


def read_csv(name):
    with (OUT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def pp(value):
    return f"{float(value):+.1f}"


def rate(value):
    return "未定义" if value is None else f"{value:.1f}%"


def interval(values):
    return "未定义" if values[0] is None else f"[{pp(values[0])}, {pp(values[1])}]"


def render_report():
    summary = read_csv("combination_summary.csv")
    top5 = read_csv("top5_failure_decomposition.csv")
    air = read_csv("air_split_paired.csv")
    report = read_json(OUT / "interaction_and_top3.json")
    baselines = {(r["direction"], r["route"], r["prior"]): r for r in summary if r["group"] == "baseline"}
    body = [
        "# 五区干涉光谱反演的双向扰动消融",
        "",
        "在轨 1 等照度、总曝光 1 s 的合成观测中，48 组独立真值用于两条路线的逐例配对比较。"
        "每个扰动观测分别用无膜厚先验和 2 nm 膜厚先验解算。表内统计沿用相同的 48 例分母。",
        "",
        "## 综合通过率与前三项联合结果",
        "",
        "| 路线 | 先验 | 典型档通过 | 联合压力档通过 | 联合跌幅（百分点） | 十项正向跌幅和（百分点） | 非加性残差（百分点） | 前三项正向通过 | 跌幅解释度 | 前三项反向通过 | 恢复率 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in report["effects"]:
        body.append(f"| {ROUTES[r['route']]} | {PRIORS[r['prior']]} | {r['tier1_pass']}/48 | {r['tier2_pass']}/48 | "
                    f"{r['joint_loss_pp']:.1f} | {r['ten_forward_sum_pp']:.1f} | {pp(r['nonadditive_residual_pp'])} | "
                    f"{r['top3_forward_pass']}/48 | {rate(r['top3_explanation_pct'])} | "
                    f"{r['top3_reverse_pass']}/48 | {rate(r['top3_recovery_pct'])} |")
    selected = report["top3_selected"]
    for route, factors in selected.items():
        other = [row["group"] for row in top5 if row["direction"] == "forward"
                 and row["route"] == route and row["prior"] == "P2p0" and int(row["rank"]) <= 3]
        body.extend(["", f"- {ROUTES[route]}选入{'、'.join(FACTORS[k][0] for k in factors)}。"
                     f"2 nm 膜厚先验的正向前三项为{'、'.join(FACTORS[k][0] for k in other)}。"])
    body.extend(["",
        "前三项按各路线无膜厚先验的正向跌幅选取，并列按预先登记的十项扰动顺序。"
        "同一路线正向联合和反向同时去除采用同一组因素，两种先验共用每例观测。"
        "2 nm 膜厚先验和反向组的排名均独立报告。"
        "跌幅解释度为前三项正向跌幅除以联合档位跌幅，恢复率为前三项反向挽回量除以同一联合档位跌幅。",
        "",
        "![两条路线的正向跌落和反向挽回](figures/fig1_tier2_ablation_pareto.png)",
        "",
        "| 路线 | 先验 | 联合跌幅 95% 区间（百分点） | 残差 95% 区间（百分点） | 跌幅解释度 95% 区间（%） | 恢复率 95% 区间（%） |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ])
    for r in report["effects"]:
        body.append(f"| {ROUTES[r['route']]} | {PRIORS[r['prior']]} | {interval(r['joint_loss_bootstrap95_pp'])} | "
                    f"{interval(r['nonadditive_residual_bootstrap95_pp'])} | {interval(r['top3_explanation_bootstrap95_pct'])} | "
                    f"{interval(r['top3_recovery_bootstrap95_pct'])} |")
    body.extend(["",
        "残差为联合档位跌幅减十项正向跌幅之和。正值表示联合跌幅较大，负值表示联合跌幅较小。"
        "差值包含综合门槛的非线性，以及两档上游锚点使用不同环境、观测与求解随机标签产生的差异。"
        "据此无法归因到特定因素之间的物理交互。"
        "95% 区间来自保持原分层样本量的 10,000 次逐例配对自举。解释度和恢复率仅使用分母为正的重采样。"
        "这些区间基于已选定的前三项，因素筛选变动的影响尚未估计。",
        "",
        "## 前五项与失效分解",
        "",
        "正向表按通过率跌幅排序，反向表按通过率挽回排序。表中误差超限和跳级允许重叠，"
        "每个通过数及失效数都来自该因素改动后的 48 例。配对检验采用双侧精确 McNemar 检验。"
        "小的排序差异可能仅涉及一两例，逐项检验未作多重比较校正。Wilson 95% 区间用于描述各组通过率。",
        "",
        "![正向前六项的四类超限和误差第 95 百分位增量](figures/fig2_failure_mode_and_error_q95.png)",
        "",
    ])
    for direction, direction_name in (("forward", "正向加压"), ("reverse", "反向去除")):
        body.extend([f"### {direction_name}", ""])
        for route in ROUTES:
            for prior in PRIORS:
                base = baselines[direction, route, prior]
                body.extend([
                    f"#### {ROUTES[route]} · {PRIORS[prior]}",
                    "",
                    f"本方向基线通过 {base['pass_count']}/48。"
                    f"Wilson 95% 区间为 [{float(base['wilson95_low'])*100:.1f}%, {float(base['wilson95_high'])*100:.1f}%]。",
                    "",
                    "| 因素 | 通过数 | 跌落或挽回（百分点） | 中心 | 五区 | 膜厚 | 倾角 | 跳级 | 配对检验 $p$ |",
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                ])
                for r in top5:
                    if (r["direction"], r["route"], r["prior"]) != (direction, route, prior):
                        continue
                    failures = " | ".join(r[f"fail_{mode}"] for mode in ("L0", "5roi", "film5nm", "tilt", "jump"))
                    body.append(f"| {FACTORS[r['group']][0]} | {r['pass_count']}/48 | {pp(r['oriented_effect_pp'])} | "
                                f"{failures} | {float(r['mcnemar_exact_p']):.3g} |")
                body.append("")
    body.extend([
        "## 空气折射率幅值与双臂差模",
        "",
        "共模幅值对照保持双臂同号，双臂独立对照固定每臂扰动幅值为 3 ppm。"
        "原模型每臂从正负两个符号中抽取。两臂同号时差模为零，异号时差模为 ±6 ppm。"
        "全样本结果随两类实现的占比变化，分组配对结果见空气折射率对照数据。",
        "",
        "![膜厚先验下的排名迁移和空气折射率对照](figures/fig3_prior_2nm_and_b3_air_split.png)",
        "",
        "| 环境背景 | 路线 | 先验 | 共模 1 至 3 ppm（百分点） | 3 ppm 共模改为双臂独立（百分点） | 差模非零例数 |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ])
    for direction, direction_name in (("forward", "典型档背景"), ("reverse", "联合压力档背景")):
        for route in ROUTES:
            for prior in PRIORS:
                matched = {r["effect"]: r for r in air if (
                    r["direction"], r["route"], r["prior"]
                ) == (direction, route, prior)}
                cor, ind = matched["common_amplitude_1_to_3ppm"], matched["3ppm_common_to_independent"]
                body.append(f"| {direction_name} | {ROUTES[route]} | {PRIORS[prior]} | {pp(cor['delta_pp'])} | "
                            f"{pp(ind['delta_pp'])} | {ind['n_nonzero_differential']}/48 |")
    body.extend([
        "",
        "## 判定口径和验证范围",
        "",
        "- 综合通过要求中心绝对误差 $<1$ nm，双轴最大倾角误差 $<0.002$°，五区最大腔长误差 $\\le 2.5$ nm，"
        "四膜最大绝对误差 $<5$ nm，且 TRF 接受，无优化回退、中心跳级、饱和、缺道、病态解调、轨道不符或非半正定标记。"
        "中心跳级沿用中心绝对误差 $>100$ nm。旧膜厚搜索边界触边单列诊断。",
        "- 唯一主导分类依次检查执行状态、饱和、缺道、病态解调、轨道不符、非半正定、TRF 拒绝或回退、中心跳级。"
        "其余未通过案例取四项已超限误差中阈值归一化后最大的项目，并列依次取中心、五区、膜厚、倾角。",
        "- 折射率、窗口和步进等项改变原观测核中的多个参数时，相应效应归属于整项扰动。"
        "同一方向复用原环境、检测与拟合随机标签，条件泊松采样仍依赖改动后的光电子均值。",
        "- 十项排名及加和排除 3 ppm 共模专用对照。该对照两方向均报告，反向保持 3 ppm 幅值，只恢复共模。",
        "- 验证等级为本地合成模型 L2。结果适用于指定路线、先验、曝光、样本和模拟压力。实测校准与硬件容差仍需实验数据。",
        "",
        "## 数据索引",
        "",
        "- [通过率、Wilson 区间、配对转移、误差统计与唯一主导分类](combination_summary.csv)",
        "- [逐例误差与评分](case_scores.csv) · [十项完整排序](factor_rankings.csv) · [前五项失效计数](top5_failure_decomposition.csv)",
        "- [联合跌幅、十项加和、前三项与自举](interaction_and_top3.json) · [空气折射率幅值与差模](air_split_paired.csv)",
        "- [锚点评分复核](G_anchor_solve.json) · [逆序重放](G_replay.json) · [图件布置核验](figure_layout_audit.json)",
    ])
    (OUT / "RESULTS.md").write_text("\n".join(body) + "\n", encoding="utf-8")
    return 1
