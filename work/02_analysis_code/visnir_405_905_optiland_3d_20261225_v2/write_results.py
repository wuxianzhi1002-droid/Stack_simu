"""Summarize numerical checks using the completed v2 run."""
from runtime_lock import OUT
import json
import pandas as pd


def read(name):
    return json.loads((OUT/name).read_text(encoding="utf-8"))


def write():
    optics=read("m1_summary.json")
    uv=read("m1_filter_aoi_audit.json")["collimated_FS_OAP2_NA0.0125"]["blue_shift_by_neff"]["neff_1.65"]
    spec=read("m2_spectrometer_summary.json")
    lp=spec["short_long_filter_edge"]
    channels=pd.read_csv(OUT/"m2_spectrometer_channels.csv").query("defocus_mm==0")
    orders=pd.read_csv(OUT/"m2_spectrometer_second_order.csv").query("core_idx==2")
    laser=read("laser_oap2_alignment.json")
    mech=read("m3_clearance_audit.json")[-1]
    collect=read("m4_summary.json")
    ghost=pd.read_csv(OUT/"m5_ghost_branches.csv").query("mode=='AR005'")
    pzt=read("m5_pzt_summary.json")
    gate_rows,thermo_rows,order_rows,inj_rows=[],[],[],[]
    thermal_fit_counts={}
    grating_injections=pd.read_csv(OUT/"layer2_injections_4b.csv").set_index("scenario")
    for r in orders.itertuples():
        order_rows.append(f"| {r.lambda_m1_nm:.0f}/{r.lambda_m2_nm:.0f} | {r.same_window_m1:.0f}/{r.same_window_m2:.0f} | {100*r.raw_power_ratio_blaze:.2f}% | {100*r.raw_power_ratio_conservative:.2f}% | {r.lp550_suppressed_ratio_blaze:.3g} / {r.lp550_suppressed_ratio_conservative:.3g} |")
    for route in ("4b","5a"):
        gate=read(f"layer2_gate_{route}.json")
        e=gate["closure_metrics"]
        status="通过" if gate["closure_pass"] and gate["degeneration_pass"] else "未通过"
        gate_rows.append(f"| {route} | {gate['degeneration_max_abs']:.3g} | {e['center_nm']:.3g} | {e['five_roi_nm']:.3g} | {e['film_nm']:.3g} | {status} |")
        data=pd.read_csv(OUT/f"layer2_injections_{route}.csv")
        for r in data.itertuples():
            inj_rows.append(f"| {route} | {r.scenario} | {r.center_nm:.3g} | {r.five_roi_nm:.3g} | {r.max_tilt_deg:.3g} | {r.film_nm:.3g} | {r.status} |")
        heatfile=OUT/f"pmma_thermal_redlines_{route}.json"
        if not heatfile.exists():
            thermo_rows.append(f"| {route} | 运行尚未完成 | — | — | — |")
            continue
        heat=pd.read_csv(OUT/f"pmma_thermal_sweep_{route}.csv")
        thermal_fit_counts[route]=(len(heat),int((~heat.accepted).sum()))
        signed_redlines=[r for r in read(heatfile.name) if r["gate"]=="film_5"]
        signed_redlines+=read(f"pmma_film_only_redlines_{route}.json")
        for r in signed_redlines:
            if r["mode"] != "both":
                continue
            high=r["upper_fail_abs_K"]
            bracket=f"[{r['lower_pass_abs_K']:.4f}, {high:.4f}]" if high is not None else f"≥{r['lower_pass_abs_K']:.4f}（扫描上限）"
            thermo_rows.append(f"| {route} | {r['case']} | {'+' if r['sign']>0 else '−'} | {0.5 if r['gate']=='film_0p5_only' else 5:g} | {bracket} |")
    raw_percent=100*orders.loc[orders.lambda_m1_nm>=890,"raw_power_ratio_blaze"]
    retry_path=OUT/"pmma_thermal_trf_retries_5a.json"
    retries=read(retry_path.name) if retry_path.exists() else []
    retry_text=" ".join(
        f"5a 带倾仅空气置换在 {r['dT_K']:.3f} K 原始拟合达到预算，延续到追加预算后状态 {r['retry']['status']}，"
        f"最大膜厚误差 {r['metrics']['film_nm']:.3g} nm。"
        for r in retries)
    thermal_status="、".join(f"{route} 共 {n} 次拟合，其中 {fail} 次未获 TRF 接受"
                            for route,(n,fail) in thermal_fit_counts.items())
    ghostmax=lambda branch,m: ghost.loc[(ghost.branch==branch)&(ghost.M==m),"ghost_power_ratio"].max()
    result=f"""# 405–905 nm 三维光机、公差与第二层接口

## 核心结果

- 898 nm 中心芯色散绝对值为 **{spec['dispersion_898_center']:.5f} mm/nm**，对应 **{.0135/spec['dispersion_898_center']:.4f} nm/像素**。890–898 nm 同窗的标称二阶功率比为 **{min(raw_percent):.1f}%–{max(raw_percent):.1f}%**。分段长通模型将其压到约 $10^{{-6}}$。
- FS 和 F1 的八线名义几何跨度分别为 **{laser['routes']['FS']['span_um']:.3g} µm** 和 **{laser['routes']['F1']['span_um']:.3g} µm**。FS 使用可单独平移的侧源，F1 使用 0.15 mm 二向色镜基片代理和两支路共同调节。
- PMMA 差温限值随谱型、试样和温差符号变化。空气置换与 RF etalon 分开计算，两个膜厚门槛分别通过非线性逆解评估。

## 仿真条件

共 18 个工作波长和 400 nm 应力点，905 nm 已包含于工作线。成像每区用 20,000 和 60,000 条独立加扰 Sobol 光线，扩展圆盘用 8192 条/ROI。采用名义折射模型、代理镀膜和五个直径 200 µm 的物方圆区。五幅图均为三维追迹或仿真估算。

### 主机几何与光阑

四主类最小凸包净空 **{min(list(mech['min_clearances_mm'].values())[:4]):.3f} mm**，实体最小 **{mech['min_clearances_mm']['cat1_solid_solid']:.3f} mm**。最小实体对由旧处方 Ref/PZT 的 0.980 mm 变为新处方照明折镜座与 BS 座。TO-18 两两净空 **{mech['min_clearances_mm']['cat4_to18_can_can']:.3f} mm** 单列。补偿窗沿全局 $-X$ 从 −34.0 mm 移至 −36.5 mm，$Z$ 固定。

![三维处方与净空](figures/fig1_三维处方与净空.png)

| LP405 相邻件 | 中心距（mm） | 镜座代理凸包间距下界（mm） |
| --- | ---: | ---: |
| 场阑 | {mech['lp405_adjacent']['FS']['center_distance_mm']:.3f} | {mech['lp405_adjacent']['FS']['convex_mount_clearance_bounds_mm'][0]:.3f} |
| OAP2 | {mech['lp405_adjacent']['OAP2']['center_distance_mm']:.3f} | {mech['lp405_adjacent']['OAP2']['convex_mount_clearance_bounds_mm'][0]:.3f} |

### 两臂成像与 405 nm 截止

准直段 406 nm 全 AOI 样本按 $n_{{eff}}=1.65$ 计算，P95 蓝移 {uv['delta_lambda_p95_nm']:.6f} nm。

![名义成像与通量](figures/fig2_名义成像与通量.png)

200–400 nm 分子加 20 ppm 旁路模型后，以 200–905 nm 为分母得到 {uv['sub400_total_with_bypass_aoi']:.4g}，以 200–1100 nm 为分母得到 {uv['sub400_optical_plus_bypass_200_1100']:.4g}。AOI 等权来自通过前准直面的 406 nm 光线。累计光程的展开与物理坐标最大差为 {optics['crosscheck_max_opd_diff_mm']:.3g} mm，范围到 BS 出射面。两臂功率账本使用标量镀膜，真实 s/p 复色散和实际相位需要校准。

### 五芯光栅、分段长通与狭缝

名义五芯线型 FWHM 为 {channels.fwhm_nm.min():.3f}–{channels.fwhm_nm.max():.3f} nm。两种中心差分步长的最大色散差为 {spec['max_diff_fd']:.3g} mm/nm。逐芯保存绝对坐标、光谱模态偏移、正负翼和 ±0.5 mm 离焦数据。

![光栅线型与二阶](figures/fig3_光栅线型与二阶.png)

| 一阶／二阶波长（nm） | 中心芯同窗命中数 | 标称闪耀 | 二阶效率取一阶的 25% | LP550 后标称／代理 |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(order_rows)}

M1 到光栅 95 mm，光栅到相机镜 105 mm。二阶与一阶用同一批各芯 4096 条光线，谱向 ±2 px，空间 24 px 等于 324 µm。0.1258 适用 200 µm 圆芯 × 20 µm 狭缝 × 两端 AR。0.4904 使用 50 µm 圆芯代理，柱面压缩增加的角展度仍需评估。

分段长通面位于焦面前约 1 mm。以符号 {lp['sign']:+d} 乘局部 $x$，接缝坐标为 {lp['signed_x']:.3f} mm，短、长波最小净空分别为 {lp['short_clearance_mm']:.3f} 和 {lp['long_clearance_mm']:.3f} mm。中心芯同窗长波最大 P95 AOI 为 {orders.aoi_p95_deg.max():.2f}°。445–449 nm 蓝移后透过率接近 $10^{{-5}}$。实际基片厚度、镀膜、接缝散射和探测器尺寸影响实物余量。

### 装配与光纤接收

装配统计由 100 个共同姿态样本计算各工况几何偏移。逐波长第 95 顺位与四波长共用同一姿态分别以 1024² 圆瞳卷积导出。

![装调公差与串扰](figures/fig4_装调公差与串扰.png)

完整 100 次试次的自收 Q05 与串扰 Q95 含零捕获。512² 与 1024² 最大自收差 {collect['max_grid_512_vs_1024_self_diff']:.4g}、最大串扰差 {collect['max_grid_512_vs_1024_xt_diff']:.4g}。固定矩阵用于确定性灵敏度。FS 和 F1 共用实体 OAP2 入口参考面，两正交转角均有效。二向色镜口径半径 12.7 mm，入口面代理半径 22.86 mm。30/35/40 dB 是消光模型值，实际发散与偏振尚需核验。

### 鬼像、差温与偏摆

1° 补偿窗楔前面与后面最大功率比分别为 {ghostmax('CompRF_front_1deg_wedge',1):.3g} 和 {ghostmax('CompRF_rear_1deg_wedge',1):.3g}。B2 0° 前／后面为 {ghostmax('B2_win_front_0deg',24):.3g} / {ghostmax('B2_win_rear_0deg',24):.3g}，3° 对照是有限样本零命中。

![鬼像差温与偏摆](figures/fig5_鬼像差温与偏摆.png)

B2 正向信号使用 0.5 mm 保护窗，轴向玻璃光程 $0.5n$ mm，空气置换增量 $0.5(n-1)$ mm。Stage B 外窗 etalon 处理 RF 前面，微腔次序处理 RF 后面首反，适配器显式排除重复注入。光栅共享六步、激光逐线重置四步、激光共享 32 步在 10 µrad 峰值下的最大伪倾角分别为 {pzt['grating_6step']['peak_10urad']['max_spurious_tilt_urad']:.3f}、{pzt['laser_4step']['peak_10urad']['max_spurious_tilt_urad']:.3f}、{pzt['laser_shared32']['peak_10urad']['max_spurious_tilt_urad']:.3f} µrad。

PMMA/PSS/SOC/TiO₂/Cu 采用口径 II、四层无 BARC、各路全谱采样域、Stage B A01 逆标准差与 0.01 模型误差地板，以及有界 TRF。第一组膜厚误差门槛为 0.5 nm。第二组同时要求膜厚误差小于 5 nm、中心误差小于 1 nm、每轴倾角误差小于 0.002°、五区最大误差不超过 2.5 nm。下表给出离散扫描从零差温按符号搜索到的首个失效区间。{thermal_status}。{retry_text}红线表使用统一生产预算。所有单机制区间、实际拟合状态和边界命中见热数据表。旧 HSQ 的 0.55 ppm/K 局部对照在 K10/K8 单膜 0.5 nm 门槛约 0.03679/0.03352 K。v5 原代理取 0.52 ppm/K，采用自身符号约定。

| 路线 | 工况 | 温差号 | 膜厚门槛（nm） | 两项热效应同施的首失效区间（K，绝对值） |
| --- | --- | --- | ---: | --- |
{chr(10).join(thermo_rows)}

## 第二层验收与注入

| 路线 | 退化复响应最大差 | 中心误差（nm） | 五区最大误差（nm） | 最大膜厚误差（nm） | 门禁 |
| --- | ---: | ---: | ---: | ---: | --- |
{chr(10).join(gate_rows)}

退化使用单位两臂传递、冻结 Stage B 名义光谱响应和零附加光机串扰。Stage B 自带 5a 消光矩阵为校准响应的一部分。实际 4b 模型接入五芯非对称 LSF 并使用每芯绝对质心定标，5a 使用冻结的五线模谱及翼。两条路线以匹配正反模型、两个近邻起点做无噪闭合。拟合不覆盖全局条纹级次唯一性。下表为向名义标定前向模型注入、逆解忽略扰动所得偏差。4b 的纯空间串扰注入使最大膜厚误差达到 {grating_injections.loc["spatial_cross_core","film_nm"]:.3f} nm，超过 5 nm。分段滤片压低二阶项，空间混合仍须另行标定。

| 路线 | 注入 | 中心误差（nm） | 五区误差（nm） | 最大倾角误差（°） | 最大膜厚误差（nm） | TRF 状态 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(inj_rows)}

## 适用边界和复现

已通过的追迹一致性、凸包数值界、局部退化和闭合属于各自工况的 L2。当前没有 L3 实物数据，仍需逐芯扫描、分段滤片装调测量、F1 薄基片与消光验证、双窗同期热测及 PZT 位移角度测量。工程上优先验证 4b 分段方案的阶次抑制与 5a 的 F1 实物合束。

传递 NPZ/JSON 记录参考面与有效域。M4 两种姿态数据、全部热扫与注入结果保留在本目录。四个热工况包括零倾与带倾两个人为处方、Stage B 冻结样本中膜厚最接近边界的样本，以及对应波长组中心模型列归一雅可比条件数最大的其余样本。两路线对应样本 ID 和全谱条件数保留在各自的 cases JSON。

| 审稿项 | 归档依据 |
| --- | --- |
| M1 成像和截止 | m1_imaging_convergence.csv、m1_filter_aoi_audit.json |
| M2 通量、谱型和合束 | m2_polarization_flux.csv、spectrometer_response.npz、laser_oap2_alignment.json |
| M3 结构净空 | m3_clearance_audit.json、m3_clearance_top10.csv |
| M4 装配分位和共姿态 | m4_mc_quantiles.json、m4_joint_same_pose.json |
| M5 支路、热和偏摆 | m5_ghost_branches.csv、pmma_thermal_sweep_*.csv、m5_pzt_steps.csv |
| M6 传递与闭合 | optical_transfer_contract_405_905_v2.npz、contract_selfcheck.json、layer2_gate_*.json |

复现说明见 work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2/REPRODUCE.md。完整命令见 execution_logs/，运行库与冻结档案证据见 runtime_environment_lock.json。最初冻结范围之外的上游依赖由独立加载探针记录首次实际发现时间，并在封存时复核。补录项如能与 Stage B 的历史哈希相配，则同时记录历史锚点。其余补录项的状态只追溯到探针运行。
"""
    (OUT/"RESULTS.md").write_text(result,encoding="utf-8",newline="\n")


if __name__=="__main__":
    write()
