"""Create stage-2 evidence report from final saved, hash-checked results."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';F=R/'postproduction_final_01';W=ROOT/'wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md'
if W.exists():raise FileExistsError(W)
def read(p):return json.loads(p.read_text(encoding='utf8'))
state=read(F/'state.json');assert state['status']=='FINISHED';guard=read(F/'recovery_guard/report.json');hard=read(F/'recovery_hard/report.json');qa=read(F/'quality_guard/quality.json');audit=read(F/'production_audit_01fa8e7aba278fc8.json');grid=read(F/'guard_grid_endpoint_audit_02/report.json');grid8=read(F/'grid_4x8x_region_audit_01/report.json');raw=read(F/'raw_spectrum_fullband_01/report.json');assert audit['verified_wavelength_count']==93 and not audit['failed'] and qa['node_count']==93
archives=sorted((R/'collected_wave_archives_01').glob('manifest_*.json'),key=lambda x:x.stat().st_mtime)[-1];arm=read(archives);assert len(arm['rows'])==93 and all(x['status']=='verified' for x in arm['rows']);manifest=read(R/'final_integrity_01/manifest.json');assert manifest['count']>400
rows=[]
for h in guard['holdouts']:
 e=h['arm_a_sample_reference_ratio_absolute_error'];rows.append('| '+f"{h['wavelength_nm']:.3f}"+' | '+' | '.join(f'{x:.3g}' for x in e)+' | '+('通过' if h['legacy_ratio_gate_2e-5_pass'] else '**未通过**')+' |')
gridrows=[]
for x,y in zip(grid['rows'],grid8['rows']):
 r=x['regions'];gridrows.append(f"| {x['channel']} | {x['grid_max_abs']:.3g} | {x['grid_max_wavelength_nm']:.6f} | {r['0.0']['rms']:.3g} | {r['2.0']['max_abs']:.3g} | {r['2.0']['rms']:.3g} | {y['max_abs']:.3g} | {x['endpoint_same_frequency_exact']['max_abs']:.3g} |")
text=f"""# 五路共用迈克耳孙 FTS：阶段二样品全谱工程结果（2026-11-25）

## 结论与范围

固定阶段一布局下，**93/93 个冻结波长节点、各25个GH5源位置、双偏振（共4650个偏振贡献）及每个贡献13条相干返回路径已计算并保存**。全部节点的检查点哈希、有限值、低秩与自适应扫描局部门经核对；实际波场、名义源权重和PEC参考构造出200–600 nm五路样品/参考干涉图与恢复谱。全带硬切与带外余量两个结果均为**带未通过检查的工程候选**，不是精确预测或实测硬件性能。

八个真实冻结留出点中，201.113 nm 的样品臂A/PEC臂A比值最大绝对误差 **{qa['wavelength_holdout_ratio_max_abs']:.6g}**，未通过旧 **2×10⁻⁵** 门；其余七点通过该比值门。guard方案2×/4×频率积分比较的五芯最差相位比值差 **{max(guard['integration_metrics']['ratio_phase_grid_max_abs']):.6g}**，4×/8×最差 **{max(grid8['rows'],key=lambda x:x['max_abs'])['max_abs']:.6g}**；两者均未达到同一数值比较阈值。2×/4×代表点直接积分最大差/对应AC峰小于1e-5，但不能消除全带网格及留出失败。

阶段一受控输入91波长×5芯的最宽仪器线型 **0.02719645 nm**，角混合压力测试最大 **0.02765662 nm**，均小于0.06 nm；其适用范围和证据见 [[Michelson_FTS_Stage1_20261125]]。这些局部L2结果不构成真实硬件或全部实际源角谱的全带保证。本阶段的13路径、模式求和、传递和数值对照属于限定工程模型下的L2；历史OAP复场/窗口及GH5源积分未收敛，未重跑，不具有整体L3科学资格。

## 模型、归一与输出

- 名义EQ-99X二维高斯源、OAP及RF样品沿用冻结上游；每一源位置和偏振内13条反射场相干叠加，不同源模式和偏振按GH5及0.5偏振权重非相干相加。固定 P0→共用迈克耳孙→P1→0.5°球面镜及折转/校正/五芯与阶段一相同。
- 参考是同一冻结入射模式下**理想PEC**独立参考，不是实测标定镜。样品/PEC原始诊断比使用臂A功率；恢复比为 `Re(S·conj(R))/|R|²`，S/R为各芯样品/PEC复FFT，PEC振幅低于该芯峰值0.001时掩膜。这两个比值定义不同，均非绝对光功率。名义 `instrument.npz` 的 `electron_weight` 仅在199.854027–600.146027 nm数据支持内插值、按全局最大值归一；没有向外端点常数延拓。未使用旧0.02 nm高斯ILS。
- guard 积分支持199.854027–600.146027 nm、仅报告200–600 nm；hard 使用200–600 nm硬截断。共同扫描OPD −8至+8 mm、步长80 nm、保存200001点（近轴镜位±4 mm）。恢复FFT使用前 **200000** 点的半开区间 [−8 mm,+8 mm)，最后 +8 mm 点仍保存在干涉图中。对200001点在同一频率格直接加入末点贡献，五芯相位比值最大差为 **{max(x['endpoint_same_frequency_exact']['max_abs'] for x in grid['rows']):.3g}**；另用200001点自身FFT网格再插值的对照包含额外频率插值误差，不与端点效应等同。
- 已导出0.002 nm步长、200001点的样品和PEC原始臂A功率、零光程差臂B和复交叉；源场、名义源/QE及输出为工程归一量，**无法换算实际瓦特、探测器电流、电功率或绝对SNR**。源/QE、镜膜和材料吸收均无实际逐波长校准。

## 真实留出点：五芯样品臂A/PEC臂A比值绝对误差

| 波长 nm | ROI 0 | ROI 1 | ROI 2 | ROI 3 | ROI 4 | 最大误差 < 2×10⁻⁵ |
|---:|---:|---:|---:|---:|---:|---|
{chr(10).join(rows)}

留出点未加入支撑节点；先分离名义13路径中心系数，再对慢Gram进行波长插值并恢复相位。表格是臂A比值的独立结点对照，不是实际相位投影FFT误差的严格上界。

## guard频率积分与端点对照

| ROI | 2×/4×最大比值差 | 波长 nm | 全带RMS | 两端各去2nm最大差 | 去边RMS | 4×/8×最大差 | 全点同频端点最大差 |
|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(gridrows)}

2×/4×最坏位置各芯均在约599.970 nm，距离600 nm边界约0.030 nm；去边2 nm后最大值约2.05×10⁻⁵，RMS约1–2×10⁻⁶。4×/8×最大仍靠近长波边界，且数值格加密不修复独立波长留出误差。4×结果与原guard恢复中4×数组逐项一致；8×是独立加密诊断，不替换已保存工程主结果。

## 五路结果图

![五路样品与PEC原始臂A](../../work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/figures_channels_01/raw_sample_pec.png)

图中每条原始臂A曲线按自身峰值归一；不同通道的相对通量应查NPZ/CSV，不从该图读出。输入谱为未FFT、未叠加旧ILS的名义工程原始结果。

![五路原始及有限扫描恢复比](../../work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/figures_channels_01/raw_and_recovered_ratio.png)

左列每0.5 nm仅为显示的最小/最大范围，右列为399–401 nm局部。原始臂A比与PEC相位投影FFT比的定义、有限扫描和器件传递不同；曲线重合不能单独证明精度。

![五路样品及PEC干涉图](../../work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/figures_interferograms_01/five_channel_interferograms.png)

每条曲线为保存信号减去对应逐扫描位置DC，再按自身全扫描AC峰值归一；全扫描图每个显示分箱画真实采样极值，ZPD放大显示80 nm间隔逐点。图形分箱未参与FFT。

## 物理限制和未完成项

1. `q≤0.006` 是数值角谱截断、半径13 mm是数值有效瞳；200/400/600 nm离轴代表模式扩大q的比较是局部敏感性，不证明全源全带无截断误差。P0窗口边缘指标由逐模式记录保存；上游历史OAP及有限源GH门仍未通过。
2. 一级鬼像及RF上表面反馈没有完整并入全带生产，已保存的400 nm片段和8/16 mm比较只限该数值窗口，不能当全带鬼像泄漏上界。真实UV镀膜、体吸收、机械遮挡和光纤包层/多模传输尚无逐件实测；五芯全带导模接收和全带5×5串扰未验证。
3. 400 nm中心模式虚拟RF圆、双偏振条件串扰最大非对角为0.0011745，分母是**该隔离输入圆落入五芯的臂A功率总和**，排除芯外损失和区域相干交叉；不可作为全带系统串扰或总效率。
4. 已有1 nW/芯、QE 0.3、1 ms、10 pA暗电流、5电子读噪的单色情景仅是假设；200001点需约200 s，参见 `work/04_results_and_datasets/michelson_5roi_20261124_v1/detector_noise_assumed_01/report.json`。它不是实测功率、绝对SNR或完整FFT噪声结论。

## 数据与复现

- 主结果：`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/recovery_guard/`、`recovery_hard/`，以及 `raw_spectrum_fullband_01/`；独立加密 `grid_guard_4x8x_01/`。每个目录内NPZ保留float64/complex128、报告、逐波长源节点哈希；硬切/守护的回收哈希在各 `.done.json`。
- 可读压缩CSV：`postproduction_final_01/csv_exports_02/` 内 `raw_arm_a.csv.gz`、`guard_fft.csv.gz`、`guard_interferograms.csv.gz`，12位有效数字有舍入，完整精度以NPZ为准。数据列名、单位及掩膜解释在同目录 `report.json`。
- 93个完整聚合节点在 `work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/collected_production_01/nodes/`；93份逐波长原始模式tar及每个双偏振检查点核验清单在 `.../collected_wave_archives_01/`。生产/后处理日志、失败与修复记录、质量台账、PNG/SVG/PDF在 `.../postproduction_final_01/`。`work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/final_integrity_01/manifest.json` 汇总 {manifest['count']} 个本地文件哈希；冻结上游输入另见 `.../freeze_01/manifest.json`。
- 执行代码、环境、GPU标识、命令、检查点与限制见 `work/02_analysis_code/michelson_5roi_gpu_20261125_v1/REPRODUCE.md`。生产后控制器v6曾因路径变量误用停止，保留原日志；v7从已核验断点续行，未重跑生产。GPU现有实例未被释放或关机。
"""
W.write_text(text,encoding='utf8');print(W)
