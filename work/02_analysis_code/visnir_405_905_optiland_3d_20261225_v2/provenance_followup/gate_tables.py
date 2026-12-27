"""Condense the already sealed optical and Stage B gate evidence."""
from __future__ import annotations

from collections import defaultdict
import csv
import math

from replay import FIRST, OUT, REPLAY, read, rt


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def interval(row):
    low, high = row["lower_pass_abs_K"], row["upper_fail_abs_K"]
    return f"{low:.4f}–{high:.4f}" if high is not None else f"≥{low:.4f}"


def spread(values, digits=3):
    return f"{min(values):.{digits}g}–{max(values):.{digits}g}"


def optical_numbers(base):
    summary=read(base/"m2_spectrometer_summary.json")
    channels=rows(base/"m2_spectrometer_channels.csv")
    center=next(x for x in channels if float(x["wavelength_nm"])==898 and int(x["core_idx"])==2 and float(x["defocus_mm"])==0)
    errors=[abs(float(x["dispersion_h01_mm_per_nm"])-float(x["dispersion_mm_per_nm"])) for x in channels]
    pairs=defaultdict(list)
    for r in rows(base/"m2_spectrometer_second_order.csv"):
        pairs[(int(float(r["lambda_m1_nm"])),int(float(r["lambda_m2_nm"])) )].append(r)
    out = dict(channels=len(channels), samples=summary["n_rays_per_core"],
               d898_h01=float(center["dispersion_h01_mm_per_nm"]),d898_h005=float(center["dispersion_mm_per_nm"]),
               fd_max=max(errors),relative_fd_max=max(a/abs(float(x["dispersion_mm_per_nm"])) for a,x in zip(errors,channels)),
               seam={k:v for k,v in summary["short_long_filter_edge"].items() if k!="trace_bounds"},
               fwhm=[min(float(x["fwhm_nm"]) for x in channels if float(x["defocus_mm"])==0),
                     max(float(x["fwhm_nm"]) for x in channels if float(x["defocus_mm"])==0)],
               pairs={})
    assert math.isclose(out["fd_max"],summary["max_diff_fd"],rel_tol=2.e-7,abs_tol=1.e-15)
    for (long,short), data in pairs.items():
        def span(key):
            z=[float(x[key]) for x in data]
            return [min(z),max(z)]
        out["pairs"][f"{long}/{short}"]={
            "m1_m2_counts_equal":all(x["same_window_m1"]==x["same_window_m2"] for x in data),
            "ray_count":span("same_window_m1"),
            "nominal":span("raw_power_ratio_blaze"),"conservative":span("raw_power_ratio_conservative"),
            "nominal_lp":span("lp550_suppressed_ratio_blaze"),"conservative_lp":span("lp550_suppressed_ratio_conservative"),
            "aoi_p95":span("aoi_p95_deg"),"aoi_max":span("aoi_max_deg"),"blue_T":span("lp550_t_m2"),
            "coverage":span("filter_coverage"),
        }
    return out


def thermal_rows(base):
    result=[]
    for route in ("4b", "5a"):
        strict=read(base/f"pmma_film_only_redlines_{route}.json")
        joint=[r for r in read(base/f"pmma_thermal_redlines_{route}.json") if r["gate"]=="film_5"]
        combine={(x["case"],x["mode"],x["sign"]):x for x in joint}
        assert len(combine)==len(strict)==24
        for row in strict:
            related=combine[row["case"],row["mode"],row["sign"]]
            result.append({"route":route,"case":row["case"],"mechanism":row["mode"],"sign":row["sign"],
                           "film_only":row,"joint":related})
    return sorted(result,key=lambda d: (d["route"],d["case"],d["sign"],d["mechanism"]))


def create():
    source=REPLAY if (REPLAY/"contract_selfcheck.json").is_file() else FIRST
    optics=optical_numbers(source)
    thermal=thermal_rows(source)
    compare_orig = thermal_rows(FIRST)
    thermal_labels={"nominal_30_10_40_40":"30/10/40/40，零倾",
                    "tilted_60_18_65_65":"60/18/65/65，带倾",
                    "StageB_endpoint_27":"Stage B #27，端值",
                    "StageB_high_condition_44":"Stage B #44，高条件数"}
    mechanism={"air_only":"空气置换", "etalon_only":"回光窗 etalon", "both":"两效应同施"}
    with (OUT/"thermal_gate_brackets.csv").open("w",encoding="utf-8",newline="") as stream:
        cols=("route","case","mechanism","sign","strict_lower_K","strict_upper_K","joint_lower_K","joint_upper_K",
              "first_v2_strict_lower_K","first_v2_strict_upper_K","first_v2_joint_lower_K","first_v2_joint_upper_K")
        writer=csv.DictWriter(stream,fieldnames=cols)
        writer.writeheader()
        for r,old in zip(thermal,compare_orig,strict=True):
            keys=cols[:4]
            assert [r[k] for k in keys]==[old[k] for k in keys]
            values=[]
            for row in (r,old):
                for gate in ("film_only","joint"):
                    values.extend([row[gate]["lower_pass_abs_K"],row[gate]["upper_fail_abs_K"]])
            writer.writerow(dict(zip(cols,[*(r[k] for k in keys),*values],strict=True)))
    align=read(source/"laser_oap2_alignment.json")
    poses={k:v["span_um"] for k,v in align["routes"].items()}
    gates={route:read(source/f"layer2_gate_{route}.json") for route in ("4b","5a")}
    gate_lines=[]
    inj_lines=[]
    for route, g in gates.items():
        m=g["closure_metrics"]
        statuses=" / ".join(str(s["status"]) for s in g["closure_starts"])
        gate_lines.append(f"| {route} | {g['degeneration_max_abs']:.3g} | {m['center_nm']:.3g} | {m['five_roi_nm']:.3g} | {m['film_nm']:.3g} | {statuses} |")
        for t in rows(source/f"layer2_injections_{route}.csv"):
            vals=[float(t[k]) for k in ("center_nm","five_roi_nm","film_nm","max_tilt_deg")]
            inj_lines.append(f"| {route} | {t['scenario']} | "+" | ".join(f"{x:.3g}" for x in vals)+f" | {t['status']} |")
    line_orders=[]
    for name,record in optics["pairs"].items():
        ratio=lambda key: spread([100*x for x in record[key]],4)
        line_orders.append(f"| {name} | {min(record['ray_count']):.0f}–{max(record['ray_count']):.0f} | {ratio('nominal')} | {ratio('conservative')} | {spread(record['nominal_lp'])} | {spread(record['conservative_lp'])} | {spread(record['aoi_p95'])} | {spread(record['blue_T'])} |")
    thermal_lines=[]
    for route in ("4b","5a"):
        for case,label in thermal_labels.items():
            sigs={r["sign"]:r for r in thermal if r["route"]==route and r["case"]==case and r["mechanism"]=="both"}
            thermal_lines.append(f"| {route} | {label} | {interval(sigs[-1]['film_only'])} | {interval(sigs[1]['film_only'])} | {interval(sigs[-1]['joint'])} | {interval(sigs[1]['joint'])} |")
    report=rf"""# 405–905 nm 光机 v2 四项阻断复核

数值采用 **{('本次隔离复现' if source==REPLAY else '首轮已封存结果')}**。首轮与本轮实算差异见同目录复现比较记录。运行取证与历史链见《生产前取证补遗》。

| 阻断项 | 门禁与判定 |
| --- | --- |
| 1 生产前证据 | 首轮直接快照与旧封存交叉锚定分列。本次复现的快照与实际依赖读取在独立清单核对。 |
| 2 色散与阶次 | {optics['samples']} 条/芯，共样中心差分 ±0.1、±0.05 nm 最大差 {optics['fd_max']:.3g} mm/nm，最大相对差 {optics['relative_fd_max']:.3g}。同窗一、二阶命中数逐芯相同。 |
| 3 PMMA 热与第二层 | 四个代表试样、两条路线、正负温差。有界非线性重算严格和综合阈值。两路线无噪闭合通过。4b 仅空间串扰注入越过 5 nm 膜厚门槛。 |
| 4 八线名义对准 | FS 与 F1 的共同 OAP2 入瞳面跨度分别为 {poses['FS']:.3g} 和 {poses['F1']:.3g} µm，均低于 1 µm。F1 是 0.15 mm 二向色镜基片代理。 |

## 光栅色散与分段长通

898 nm 中心芯两步长得到 {optics['d898_h01']:.10f} 和 {optics['d898_h005']:.10f} mm/nm。五芯 × 十波长 × 三焦位共 {optics['channels']} 个配置。下表功率比均为二阶／一阶。谱向窗口 ±2 px，空间窗口 24 px（324 µm）。812/406 为压力点。25% 一阶效率代理在压力点低于标称闪耀。

| 一阶／二阶（nm） | 五芯同窗命中数 | 滤前标称（%） | 滤前 25% 代理（%） | 滤后标称 | 滤后 25% 代理 | 长波 AOI P95（°） | 蓝波透过率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(line_orders)}

分段长通位于焦面前约 1 mm，带符号的局部接缝坐标为 {optics['seam']['signed_x']:.5f} mm。已采样短波和长波最小净空分别为 {optics['seam']['short_clearance_mm']:.5f} 和 {optics['seam']['long_clearance_mm']:.5f} mm。四对长波窗口在模型中的长通覆盖均为 100%。

## 温差阈值

区间为从零温差扫描得到的末通过点至首失效点，采用温差绝对值，单位 K。严格门槛为最大膜厚误差 $<0.5$ nm。综合门槛同时要求最大膜厚误差 $<5$ nm、中心误差 $<1$ nm、每轴倾角误差 $<0.002^\circ$、五区最大误差 $\le 2.5$ nm，并要求 TRF 接受。主表为两项热效应同施。空气置换、etalon 单独与同施的 48 行各两门槛在 [温差附表](thermal_gate_brackets.csv) 中，含首轮并列值。

| 路线 | 试样 | 严格负差温 | 严格正差温 | 综合负差温 | 综合正差温 |
| --- | --- | ---: | ---: | ---: | ---: |
{chr(10).join(thermal_lines)}

## 两路线闭合与注入

退化对照门槛为 $10^{{-12}}$。实际仪器响应下，中心、五区和膜厚三项门槛各为 0.001 nm。两个初值的 TRF 状态为正表示接受。注入表为忽略所注入扰动的逆解误差，保留 4b 单独空间串扰的失败工况。

| 路线 | 退化最大差 | 中心（nm） | 五区最大（nm） | 膜厚最大（nm） | 两起点 TRF |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(gate_lines)}

| 路线 | 注入项 | 中心（nm） | 五区（nm） | 膜厚（nm） | 每轴最大倾角（°） | TRF |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(inj_lines)}

空间串扰单项给出的 4b 最大膜厚误差 **{next(float(x["film_nm"]) for x in rows(source/"layer2_injections_4b.csv") if x["scenario"]=="spatial_cross_core"):.3f} nm**。原始与追加预算的 5a TRF 状态均保留。原始扫描维持统一生产预算。台架定标和 L3 尚未验证。
"""
    (OUT/"BLOCKER_CHECKS.md").write_text(report,encoding="utf-8",newline="\n")
    rt.write_json(OUT/"optical_gate_numbers.json",{"output_source":rt.key(source),"optical":optics,"oap2_span_um":poses,"closure":gates})

if __name__=="__main__":
    create()
