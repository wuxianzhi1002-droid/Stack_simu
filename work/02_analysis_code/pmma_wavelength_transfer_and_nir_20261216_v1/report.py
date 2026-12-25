"""Render the Chinese technical report from sealed numerical outputs."""
from __future__ import annotations
import csv
from freeze import OUT, REPORT, read
from pmma_baseline import PARAMS
import numpy as np

def table(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def wave_text(values):
    return "、".join(str(int(v)) for v in values)

def sigma_text(values):
    return " / ".join(f"{v:.4g}" if v is not None else "∞" for v in values)

def main():
    m0=read(OUT/"m0.json")
    a=read(OUT/"design_a.json")
    a2=read(OUT/"blind_a2/summary.json")
    a2_cases=table(OUT/"blind_a2/case_scores.csv")
    b=read(OUT/"design_b.json")
    blind=read(OUT/"blind_b/summary.json")
    etalon=read(OUT/"b_etalon_summary.json")
    spacing=read(OUT/"b_rf_spacing_summary.json")
    frozen_state=read(OUT/"frozen_input_hashes.json")
    detector_audit=read(OUT/"b_detector_datasheet_validation.json")
    systematic=read(OUT/"b_proxy_local_projection_summary.json")
    transfer=table(OUT/"a1_directed_transfer.csv")
    overlaps=table(OUT/"a1_jaccard.csv")
    polishing=table(OUT/"blind_m0/post_blind_integral_score.csv")
    closures=sum(x["local_closure"]["threshold_pass"] for x in m0.values())
    b_lookup={(r["config"],r["regime"],r["cohort"]):r for r in blind}
    robust=lambda key,typ:min(r[key] for r in a["robust_metrics"] if r["design"]==typ)
    nominal_min=robust("tol_fisher_min_eigenvalue","A2_nominal_D")
    robust_min=robust("tol_fisher_min_eigenvalue","A2_worst_E")
    paired={ (r["config"],r["regime"]):r for r in a2}
    d11=paired["A2_nominal_D","A11"]; e11=paired["A2_worst_E","A11"]
    max_b=max(r["films_and_geometry_lt_2_count"] for r in blind if r["cohort"]=="cross")
    best_b=[r for r in blind if r["cohort"]=="cross" and r["films_and_geometry_lt_2_count"]==max_b]
    b_joint_text=(f"{len(best_b)} 个跨工况分支的联合通过率均为 0/24。" if max_b==0 else
                  f"跨工况最高联合通过计数为 {max_b}/24，共 {len(best_b)} 个分支达到。")
    a2_geom_text=(f"两套 K10 的五区域几何均为 {d11['geometry_pass_count']}/24。" if d11['geometry_pass_count']==e11['geometry_pass_count'] else
                   f"两套 K10 的五区域几何分别为 {d11['geometry_pass_count']}/24 和 {e11['geometry_pass_count']}/24。")

    etalo=etalon["by_material_width"]["II_0.05"]
    max_j=max(float(r["jaccard"]) for r in overlaps)
    core=[
        "# PMMA 波长跨配方迁移与近红外可行性",
        "",
        "2026-12-16 · 验证 B 并行 A 线专项 · 合成数据",
        "",
        "## 核心结论速览",
        "",
        f"- **M0**。冻结 HSQ K10 与该 K10 换用 PMMA 后的缩放条件数分别为 {m0['frozen_HSQ_K10']['frozen_definition']['kappa_s_8']:.2f} 和 {m0['PMMA_on_frozen_K10']['frozen_definition']['kappa_s_8']:.2f}。{closures}/5 组达到代数解调和零噪声局部闭合门槛。原始冻结盲搜与精确积分复核分别列示。",
        f"- **A1**。六配方的 12 套 K10 中，任意两套的最大精确 Jaccard 为 {max_j:.3f}。按同准则重选的目标配方作为分母，72 组有向比较给出条件数和八参统计精度的迁移倍率。",
        f"- **A2**。六配方的最小容差归一化 Fisher 特征值由 {nominal_min:.4g} 提升至 {robust_min:.4g}。在相同 24 个工况，A11 的四膜 1 nm 联合通过由 {d11['films_lt_1_count']}/24 变为 {e11['films_lt_1_count']}/24。{a2_geom_text}",
        f"- **B**。四窗口、两种光学口径及两种选点准则均完成盲评。跨工况四膜 2 nm 且五区域几何 1 nm 的联合通过数最高为 {max_b}/24。文献约束口径使用 Cu 与 TiO₂ 文献数据，SOC、PSS 和宽带双臂传递仍采用代理。",
        f"- **RF 窗**。在文献约束口径、0.05 nm 高斯线宽下，最大复振幅泄漏为 {etalo['rf_minus_no_rf_complex_max']:.4g}，出现在 {etalo['wavelength_nm']} nm。两档积分网格最大差为 {etalon['max_refinement_error']:.3g}。",
        "",
        "| 术语与符号 | 定义 |",
        "|---|---|",
        r"| 8P | $[L_0,\beta_x,\beta_y,t_{\mathrm{PMMA}},t_{\mathrm{PSS}},t_{\mathrm{SOC}},t_{\mathrm{TiO_2}},\Delta Z_{\mathrm{arm}}]$ |",
        r"| $\kappa_{s,8}$ | 无权重复雅可比按冻结参数尺度缩放后的最大与最小奇异值之比 |",
        r"| CRLB | 统计噪声的 Fisher 逆矩阵对角线开方。参数顺序为间隙、双轴倾角、四膜、参考臂位置，单位依次为 nm、度、度、nm、nm、nm、nm、nm |",
        r"| D / E | 最大化容差归一化 Fisher 的 $\log\det$ 或最小特征值 |",
        "| A01 / A11 | 模型底噪均为 0.01。A01 使用观测与公开边界，A11 加入每层 0.5 nm 的独立合成标定先验 |",
        "| I / II | 冻结简化材料口径 / 文献约束与工程代理结合的口径 |",
        "| RF / Tier‑1 | 参考窗 / 冻结验证 B 的一档扰动组合 |",
        "",
        "## M0｜PMMA 替代与零噪声闭合",
        "",
        r"样品为 PMMA/PSS/SOC/TiO₂/Cu，膜厚 30/10/40/40 nm，$L_0=100\,\mu\mathrm{m}$。同定义对照取零倾角和零参考臂位移。归档 HSQ 工作点另按冻结几何及原最优参数计算。模型保留 OAP 五区域载波、圆盘平均、p 偏振与 13 条相干反射路径。BARC 由调用方明确提供层序、厚度和复折射率。",
        "",
        r"| 对照 | $\kappa_{s,8}$ | 八参 CRLB 1σ，按定义表顺序 | 最大解调偏差 | 局部最大膜误差 nm |",
        "|---|---:|---|---:|---:|",
    ]
    for key,data in m0.items():
        d=data["frozen_definition"]; c=data["local_closure"]
        labels={"frozen_HSQ_K10":"冻结 HSQ K10","PMMA_on_frozen_K10":"PMMA 沿用 K10","PMMA_reselected_D":"PMMA 重选 D","PMMA_reselected_E":"PMMA 重选 E","archived_HSQ_operating_point":"历史 HSQ 工作点"}
        core.append(f"| {labels[key]} | {d['kappa_s_8']:.2f} | {sigma_text(d['crlb_1sigma'])} | {c['demod_max_abs']:.3g} | {max(c['local_abs_error'][3:7]):.3g} |")
    original=read(OUT/"blind_m0/summary.json")
    n_original=sum(r["m0_blind_strict_count"] for r in original)
    n_polish_a01=sum(row["strict_pass"]=="True" and row["regime"]=="A01" for row in polishing)
    n_polish_a11=sum(row["strict_pass"]=="True" and row["regime"]=="A11" for row in polishing)
    core += [
        "",
        r"门槛为复振幅解调偏差 $<10^{-12}$、腔长绝对误差 $<10^{-3}$ nm、各膜 $<10^{-4}$ nm。代数解调使用冻结四步线性方程，局部闭合在已知扰动起点使用精确积分。M0 盲搜另外用 4 组零噪声数据执行冻结搜索。",
        f"原盲搜有 {n_original}/8 个分支达到同一闭合门槛。以盲搜估计为起点的精确积分再拟合，A01 通过 {n_polish_a01}/4，A11 通过 {n_polish_a11}/4。A11 保留先验项，因此零噪声目标也受独立膜厚标定牵引。",
        "",
        "## A1｜六配方选点及交叉迁移",
        "",
        r"Opt250 网格为 250–600 nm，步长 1 nm。0.05 nm 高斯带宽用 24 点 Gauss–Hermite 积分。用同样的 1 s 等总功率、四步读出和噪声分解计算 Fisher，K10 时单步 25 ms。候选集用逐点贪心选择和最多三轮单点交换。Fisher 的物理参数前乘阈值尺度 $[1,0.002,0.002,0.5,0.5,0.5,0.5,1]$。$\kappa_{s,8}$ 的冻结原生参数尺度为 $[0.1,0.001,0.001,10,10,10,10,0.1]$。",
        "",
        r"搜索评分加 $10^{-12}I$ 稳定早期贪心。交付的特征值与 CRLB 取未正则化系统。按白化、容差归一化雅可比的奇异值判秩，阈值为最大奇异值乘矩阵长维度和机器精度。秩亏时整组 CRLB 记无穷界，相关矩阵与涉及无穷界的比值留空。",
        "",
        "| 配方 | 四膜 nm | D-opt nm | E-opt nm | D / E 条件数 |",
        "|---:|---|---|---|---:|",
    ]
    for i in range(1,7):
        rd,re=[r for r in a["metrics"] if r["recipe"]==i]
        core.append(f"| {i} | {wave_text(rd['film_nm'])} | {wave_text(rd['wavelengths_nm'])} | {wave_text(re['wavelengths_nm'])} | {rd['kappa_s_8']:.1f} / {re['kappa_s_8']:.1f} |")
    core += [
        "",
        r"子波段采用 250–299、300–349、350–399、400–449、450–499、500–549、550–600 nm。子波段 Jaccard 分子为每段通道数逐段取最小后求和，分母对应逐段取最大后求和。精确 Jaccard 分别计算波长集合交集和并集。迁移时用目标膜系和目标噪声重算，CRLB 比值以目标配方同准则自选为分母。由于 D/E 目标各自是联合矩阵量，部分单参数比值低于 1。",
        "",
        "| 迁移指标 | D-opt 非对角最大倍数 | E-opt 非对角最大倍数 |",
        "|---|---:|---:|",
    ]
    for title,key in [("条件数","kappa_ratio")]+[(p, "sigma_ratio_"+p) for p in PARAMS]:
        maxima=[max(float(r[key]) for r in transfer if r[key] and r["criterion"]==criterion and r["source_recipe"]!=r["target_recipe"]) for criterion in ("D","E")]
        core.append(f"| {title} | {maxima[0]:.3f} | {maxima[1]:.3f} |")
    core += [
        "",
        "## A2｜两套 K10 的 24 组配对盲评",
        "",
        f"名义 D-opt 波长为 {wave_text(a['wavelengths_nm']['A2_nominal_D'])} nm。最大化六配方中最坏容差归一化特征值的 E-opt 波长为 {wave_text(a['wavelengths_nm']['A2_worst_E'])} nm。设计比较同时改变配方覆盖目标与选点准则。",
        "",
        r"同一独立拉丁超立方取样驱动两套 K10。四膜范围依次为 13–88、4–21、21–75、18–78 nm。双轴倾角各为 $\pm0.015^\circ$，参考臂位移为 $\pm6\,\mu\mathrm{m}$，RF 温差为 $\pm0.5$ K。腔长真值 100 µm，盲搜上下界 90–110 µm。五区域几何门槛为腔长绝对误差与各区域由腔长和倾角推算的局部间隙误差均小于 1 nm。",
        "",
        r"采集从 0.05 nm 光谱积分生成四步强度。扰动含 3 mm 参考窗 0.5% AR 剩余反射、PZT 0.2% / 0.2 nm、16 bit 同步光源监测、B1b 吸收、E2 参考臂差分损耗、B3 空气折射率、D1 五区域位置变化与 B2 漂移和振动。科学光电通道使用 24 bit ADC。A01/A11 拟合只读封存观测与公开搜索边界，A11 另读独立校准中心，评分才开封真值。",
        "",
        "| 配对配置 | 方案 | 几何 <1 nm | 四膜 <1 nm | 四膜 <1.5 nm | 四膜 <2 nm | 几何与四膜 <1 / 1.5 / 2 nm |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for row in a2:
        values=[row["geometry_pass_count"]]+[row[f"films_lt_{t}_count"] for t in ("1","1.5","2")]
        joint=[row[f"films_and_geometry_lt_{t}_count"] for t in ("1","1.5","2")]
        core.append(f"| {row['config']} | {row['regime']} | "+" | ".join(f"{v}/24" for v in values)+" | "+ " / ".join(str(v) for v in joint)+"，分母 24 |")
    core += [
        "",
        "五区域最大误差中位数（nm）为名义组 A01/A11 {:.3f}/{:.3f}，最坏配方优化组 A01/A11 {:.3f}/{:.3f}。".format(*(float(np.median([float(case["geometry_max_nm"]) for case in a2_cases if (case["config"],case["regime"])==(group,regime) and case.get("geometry_max_nm")])) for group in ("A2_nominal_D","A2_worst_E") for regime in ("A01","A11"))),
        "",
        "逐样本有符号误差、五区域最大误差、各膜三个阈值、饱和和膜厚触界标记见 CSV。另列参考臂位移 1 nm 门槛，以及将参考臂位移纳入几何的联合项。配对增益表按两方案的逐样本通过状态计算，同时报告两种仅单侧通过的计数。",
        "",
        "## B｜四窗口材料模型与盲反演",
        "",
        "### 材料与接收口径",
        "",
        r"- **PMMA**。本轮统一用 $n^2=1+1.1819\lambda_{\mu\mathrm{m}}^2/(\lambda_{\mu\mathrm{m}}^2-0.011313)$。原标定为 0.437–1.052 µm。两端均外推，250 nm 及以上的通道假设 $k=0$。250 nm 通道的高斯积分少量延至中心以下，仍采用相同连续模型。实际薄膜在 240 nm 以下有吸收。 [Sultanova 等](https://doi.org/10.12693/aphyspola.116.585) · [PMMA 薄膜 UV 测量](https://www.hajim.rochester.edu/optics/sites/boyd/assets/pdf/publications/Chang_JMO_2006.pdf)",
        r"- **C79‑80**。I 使用冻结三项 Sellmeier，原厂拟合区间为 185–1129 nm。II 使用 Corning 22 °C 的四项 Sellmeier，拟合覆盖 185–2326 nm。II 将色散用于载波折射、参考窗相位和群折射率，温漂采用厂商 20–25 °C 公式。 [Corning HPFS 7980 表](https://www.corning.com/media/worldwide/csm/documents/HPFS_Product_Brochure_All_Grades_2025_11.pdf)",
        r"- **Cu**。I 使用 $1.1+2.5i$。II 使用 Johnson–Christy 室温蒸镀薄膜复折射率，表覆盖 187.9–1937 nm。对 $n$ 与 $k$ 分别做 PCHIP，无带外外推。250–1700 nm 逐纳米比对线性插值，并对区间内原节点逐点留出复算。 [原始论文](https://doi.org/10.1103/PhysRevB.6.4370) · [数据表](https://refractiveindex.info/?shelf=main&book=Cu&page=Johnson)",
        r"- **TiO₂**。I 保留冻结 Cauchy。II 使用 Siefke 的 350 nm ALD 见证膜数据，数据库覆盖 120 nm 至 125 µm。项目 40 nm 膜的沉积条件、结晶度和相态未确证。制备引用显示 PEALD 条件会影响 anatase 结晶。DeVore 数据为单晶 rutile 普通光和非普通光，在 430–1530 nm 内分别替换作敏感性，并在该区间外采用主模型。 [Siefke 等](https://doi.org/10.1002/adom.201600250) · [Ratzsch 等](https://doi.org/10.1088/0957-4484/26/2/024003) · [DeVore](https://doi.org/10.1364/JOSA.41.000416)",
        r"- **PSS / SOC**。两种口径均暂用冻结中心值 $n_{\mathrm{PSS}}=1.5+0.05i$、$n_{\mathrm{SOC}}=1.55+0.005/\lambda_{\mu\mathrm{m}}^2$。现有资料无法匹配私有配方、涂布/烘烤批次或 250–1650 nm 完整复光学常数。PEDOT:PSS 的公开椭偏显示配方和各向异性影响。SOC 专利的 193 nm 示例只约束对应示例配方。II 的代理低/高扰动分别取 PSS $-0.12-0.04i$ / $+0.15+0.10i$、SOC $-0.10$ / $+0.20+0.08i$。另对 PMMA 外推加 $0.02+0.005i$，对 Cu 比较线性插值。表中敏感性是在固定 K10 下重算 Fisher 的结果。 [PEDOT:PSS 原始研究](https://doi.org/10.1021/acsomega.2c05945) · [SOC 示例](https://patents.google.com/patent/EP4343435A1/en)",
        r"- **探测器**。II 的 Si S1337‑16BQ 使用典型曲线图读值、50 pA 暗电流上限、0.6 GΩ 典型并联电阻与 65 pF 电容。InGaAs G12180‑003A 使用 25 °C 曲线读值、0.1 nA 典型暗电流、1 GΩ 典型并联电阻和 7 pF 工程值。曲线工作范围分别裁到 250–1050 和 900–1700 nm。900–1050 nm 重叠区固定在 1000 nm 切换，由每个波长的单探测器读出，未叠加两路光功率。I 的可见端沿用冻结 UV‑Si 响应和电路参数，近红外端使用同一 InGaAs。 [Si 数据表](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1337_series_kspd1032e.pdf) · [InGaAs 数据表](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/g12180_series_kird1121e.pdf)",
        r"- **宽带光功率**。EQ‑99X 厂商给出的光源覆盖为 170–2500 nm。冻结 Port 1 双臂复传递只覆盖 200–600 nm。600 nm 以上固定在 600 nm 边界值，再对每套 K10 归一化等总功率。E2 和监测色漂在 600 nm 处保持边界值。II 加入并联电阻热噪声 $4k_{\mathrm B}T/R_{\mathrm{sh}}$ 和暗电流散粒噪声，两种口径均使用对应 TIA 和 ADC 量化。厂家暗电流和电容规格的偏置条件各异，采用数据表代表值计算预算。 [EQ‑99X 数据表](https://www.energetiq.com/hubfs/Product%20Data%20Sheets/LDLS/EQ-99X_Data_Sheet.pdf)",
        "",
    ]
    check=read(OUT/"b_material_validation.json")
    core += [
        f"Cu 节点回代最大偏差 {check['Cu_max_knot_error']:.3g}。PCHIP 与线性在目标波段最大差为 n {check['Cu_pchip_linear_max_dn']:.4f}、k {check['Cu_pchip_linear_max_dk']:.4f}，留出节点 RMSE 分别为 {check['Cu_held_knot_rmse_dn']:.4f} 和 {check['Cu_held_knot_rmse_dk']:.4f}。Corning 五个表节点最大差为 {check['C7980_22C_max_data_error']:.3g}。",
        "",
        f"用厂商 PDF 曲线的矢量路径复核响应后，固定 K10 的八参 CRLB 与盲评使用的工程曲线之比为 {detector_audit['ratio_range_over_selected_K10'][0]:.3f}–{detector_audit['ratio_range_over_selected_K10'][1]:.3f}。两曲线在切换策略下的最大响应差为 {detector_audit['max_absolute_curve_difference_A_W']:.3g} A/W。",
        "",
        f"材料代理低/高组合的最大一阶投影膜厚偏差为 {systematic['proxy_low']['max_projected_film_abs_nm']:.3g} / {systematic['proxy_high']['max_projected_film_abs_nm']:.3g} nm。该计算把名义材料与扰动材料的复振幅差投影到八参局部雅可比，大幅扰动时仅用于衡量局部敏感性。",
        "",
        "### 波长与盲评结果",
        "",
        "窗口为 Opt250 250–600 nm、Pure_NIR 700–1650 nm、Vis_NIR 400–1650 nm、Hybrid_UV_NIR 250–1650 nm。每种组合分别选择 D/E 两种 K10。每套在 1 个名义和 24 个跨工况全 Tier‑1 观测上拟合 A01 与 A11。下表联合通过要求五区域几何和腔长 <1 nm，且四膜各 <2 nm。名义列分母各为 1，跨工况列各为 24。",
        "",
        r"| 口径 | 窗口 | 准则 | K10 nm | $\kappa_{s,8}$ | 名义 A01 / A11 | 跨工况 A01 / A11 |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    for row in b["metrics"]:
        count=lambda kind,a:b_lookup[row["design"],a,kind]["films_and_geometry_lt_2_count"]
        core.append(f"| {row['material']} | {row['window']} | {row['criterion']} | {wave_text(row['wavelengths_nm'])} | {row['kappa_s_8']:.1f} | {count('nominal','A01')} / {count('nominal','A11')} | {count('cross','A01')} / {count('cross','A11')} |")
    best_detail=max((r for r in blind if r["cohort"]=="cross"),key=lambda r:r["films_lt_2_count"])
    core += [
        "",
        f"{b_joint_text}几何门槛合计通过 {sum(r['geometry_pass_count'] for r in blind)}/800，包含 32 个名义和 768 个跨工况分支。单看四膜 2 nm，最高计数为 {best_detail['films_lt_2_count']}/24。逐膜、几何和联合通过按各自原始样本分母报告。各组合的四膜相关性矩阵、八参 CRLB 以及代理敏感性结果见数据表。",
        "",
        "### 3 mm 参考窗的 Etalon 泄漏",
        "",
        r"以短线宽近似 $\Delta\lambda_{\mathrm{FSR}}=\lambda^2/(2n_gd)$ 核对波长标度。3 mm 是物理厚度，往返相位光程为 $2nd$，往返群光程为 $2n_gd$。以高斯复相干幅度衰减到 $1/e$ 定义 $L_c=2\sqrt{\ln 2}\,\lambda^2/(\pi\Delta\lambda_{\mathrm{FWHM}})$。波长积分分别计算参考窗回波相干幅度和有窗/无窗复振幅差的五区域最大值。",
        "",
        "| 口径 | FWHM nm | 最大差对应波长 nm | 最大复振幅差 | 对应群光程 mm |",
        "|---|---:|---:|---:|---:|",
    ]
    for name,v in etalon["by_material_width"].items():
        core.append(f"| {v['material']} | {v['fwhm_nm']:.2f} | {v['wavelength_nm']} | {v['rf_minus_no_rf_complex_max']:.5g} | {v['rf_group_roundtrip_mm']:.4f} |")
    core += [
        "",
        f"由精确色散相位相邻根得到的条纹间距与群折射率公式最大相对差为 {spacing['max_relative_difference']:.3g}。II 的间距从 250 nm 的 {spacing['model_II_250_nm_fsr']:.5f} nm 增至 1700 nm 的 {spacing['model_II_1700_nm_fsr']:.5f} nm。",
        "",
        f"覆盖 250–1700 nm 的 12 个波长、两口径与 4 个线宽，共 96 个数值积分。起始采样按 RF 往返群光程的两倍设置，逐组合加密一次。加密最大绝对差为 {etalon['max_refinement_error']:.3g}。",
        "",
        "## 模型边界与未验证项",
        "",
        "- **M0 L2**。同定义 HSQ 对照、零厚 BARC 等效、导数步长与积分加密通过数值检查。代数解调、真值邻域局部求解和盲搜各自评分。原始盲搜低残差候选仍可能达不到严格的零噪声闭合门槛。",
        "- **A1 L2**。在指定五区域、1 s、0.05 nm 条件下验证 Fisher、重选和有向交叉。有限贪心交换支持所给候选的经验最优设计。",
        "- **A2 L2**。通过封存与配对流程检查。几何指标的实际通过率决定联合验收。A11 精度依赖独立标定在实验上达到 0.5 nm 的条件。",
        "- **B L2**。材料查表、光学积分、离散选点与封存盲反演完成数值核验。项目专用 SOC/PSS、40 nm TiO₂ 相态、PMMA 外推区、电路偏置及 600 nm 以上 RF 膜相和双臂谱传递缺少实物匹配证据。0.20–0.50 nm 线宽仅用于 Etalon 积分，宽线宽条件下的 A01/A11 精度仍需单独评估。当前四窗口的物理可行性为工程代理结果。",
        "",
        "## 产物与复现索引",
        "",
        "- 代码与复现说明位于 \u0060work/02_analysis_code/pmma_wavelength_transfer_and_nir_20261216_v1/\u0060。入口分别为 \u0060pmma_baseline.py\u0060、\u0060designs.py\u0060、\u0060blind.py\u0060、\u0060etalon_figures.py\u0060 和 \u0060REPRODUCE.md\u0060。",
        "- 结果位于 \u0060work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/\u0060。M0 对照为 \u0060m0.json\u0060 和 \u0060blind_m0/\u0060，A1 为 \u0060a1_designs.csv\u0060、\u0060a1_jaccard.csv\u0060、\u0060a1_directed_transfer.csv\u0060，A2 为 \u0060a2_design_metrics.csv\u0060 和 \u0060blind_a2/\u0060。",
        "- B 的八参和相关性结果为 \u0060design_b.json\u0060、\u0060b_designs.csv\u0060、\u0060b_proxy_sensitivity.csv\u0060，观测、候选和后评分为 \u0060blind_b/\u0060。器件曲线和 Etalon 核查为 \u0060b_detector_response.csv\u0060、\u0060b_detector_datasheet_sensitivity.csv\u0060、\u0060b_etalon.csv\u0060、\u0060b_rf_spacing.csv\u0060、\u0060b_proxy_local_projection.csv\u0060、\u0060b_cu_interpolation_loo.csv\u0060 和 \u0060b_material_validation.json\u0060。",
        "- 四幅 320 dpi 图在结果目录下，依次为 M0、A1 跨配方迁移、材料/Etalon、盲评通过率。输入快照、Vis400 报告补充核查、模块自检和结果哈希分别为 \u0060frozen_input_hashes.json\u0060、\u0060vis400_report_sha256.json\u0060、\u0060delivery_selfcheck.json\u0060、\u0060manifest_sha256.json\u0060。",
        "- 历史 manifest 核对覆盖 v1–v5、Vis400、OAP 修正全带 bundle、Stage 2 v2 与配套祖先。较早的冻结输入快照有两份历史 Wiki 报告内容漂移记录，已发布的 v1–v5 结果清单和 Stage 2 聚合 SHA 的比较结果另存。Vis400 报告独立核对，三份共享索引属于共享活动文件。",
        "",
        f"冻结目录开工记录 {frozen_state['before']['file_count']} 个文件，收工复核 {frozen_state['after']['file_count']} 个文件。差异为新增 {len(frozen_state['changes']['added'])}、移除 {len(frozen_state['changes']['removed'])}、变更 {len(frozen_state['changes']['modified'])}。",
        "",
        "### 待主控追加的共享索引条目",
        "",
        "- \u0060wiki/sources.md\u0060 添加本报告、复现说明、Corning 和 Hamamatsu 厂商资料、PMMA/Cu/TiO₂ 原始数据及 PSS/SOC 代理证据。",
        "- \u0060wiki/log.md\u0060 记录 M0、A1、A2、B 与 Etalon 的数值验证级别、检查点恢复和最终冻结一致性。",
        "- \u0060wiki/05_CodeNotes/Analysis_Code_Function_Index.md\u0060 添加 \u0060pmma_baseline.py\u0060 材料与有序层接口、\u0060designs.py\u0060 Fisher 及交叉指标、\u0060blind.py\u0060 分离采集/反演/计分、\u0060etalon_figures.py\u0060 RF 积分与图，以及封存、材料取数、文档渲染和自检入口。版本为 \u0060pmma_wavelength_transfer_and_nir_20261216_v1\u0060，输入输出和环境见同目录复现说明。",
        "",
    ]
    REPORT.write_text("\n".join(core),encoding="utf-8")
    print(REPORT)

if __name__=="__main__":
    main()

