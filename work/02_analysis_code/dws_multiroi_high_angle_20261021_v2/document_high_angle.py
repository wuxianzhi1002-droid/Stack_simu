"""Publish the 0.1-degree conditional comparison and append code/source indexes."""
from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[3]
w=root/'wiki';data=root/'work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2'
j=json.loads((data/'results.json').read_text(encoding='utf-8'))
v=json.loads((data/'derivative_check.json').read_text(encoding='utf-8'))
d=j['dws'][1];r=j['roi'];configs=j['config']
p=w/'04_Experiments/DWS_ThreeFiber_vs_MultiROI_HighAngle_20261021.md'
if p.exists():raise RuntimeError('Report exists; preserve it')
rows='\n'.join(f"| {a['fiber_radius_mm']:.3f} | {a['pair_baseline_mm']:.3f} | ±{a['unambiguous_half_range_deg']:.4f} | {a['shot_noise_nrad_at_truth'][0]:.2f} |" for a in j['dws'])
noise='\n'.join(f"| {s['spectral_white_sigma']:.0e} | {s['angle_sigma_nrad'][0]:.2f} | {s['angle_sigma_nrad'][1]:.2f} |" for s in r['local_noise_scenarios'])
report=f'''---
type: experiment
status: draft
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/high_angle.py
  - ../../work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2/results.json
  - ../../work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2/derivative_check.json
  - ../../work/04_results_and_datasets/tmm_only_1688228/gpu/manifest.json
tags: [DWS, three-fiber, multi-ROI, high-angle, simulation]
---

# 0.1°附近三路光纤 DWS 与五 ROI 倾角仿真

## 结论与口径

2026-10-21 完成本地 **0.1°附近条件仿真**。以共同几何真值 `(βx,βy)=(+0.1°,-0.07°)` 作比较；Y 值是保留原算例两轴反号且同量级的明示设计假设，用户只指定了 0.1°附近。原五 ROI 代码和旧结果均未修改；高角度 ROI 采用同一冻结 TMM-only 预测内核在原 ±0.005°界限外作探索，**未通过高倾角完整空间模型资格**。DWS 新模型采用用户确认的三根光纤按 120°等角分布。两者角度真值定义为相同表面法线转角仅为对比假设；实物参考面映射仍待核实。

**最关键的实际差别：** 三光纤基线下，0.1°已跨过数个外差相位周期。单帧 DWS 无法无歧义获取绝对 0.1°；从已知零角连续跟踪并相位解缠，或由独立粗角度通道确定整周数，才可得到该工作点附近的增量角。ROI 光谱反演不存在同一种相位单帧歧义，但高角度空间模型收敛、全局多谷和噪声资格尚未完成。

## 三根光纤位置与 DWS 方法

将 1.8 mm 定义为探测面高斯光束 **1/e² 强度直径**，故 `w=0.9 mm`。三根光纤位置取无限高斯强度在 120°等角扇区的二维重心；不是实测中心坐标，也不是硬边圆盘质心。径向位置公式 `r=w·sqrt(pi)/(2sqrt(2))·sin(pi/3)/(pi/3)={j['nominal_fiber_radius_mm']:.6f} mm`，角度为 0°/120°/240°。名义坐标（mm）：`({d['fiber_coordinates_mm'][0][0]:.6f},0)`、`({d['fiber_coordinates_mm'][1][0]:.6f},+{d['fiber_coordinates_mm'][1][1]:.6f})`、`({d['fiber_coordinates_mm'][2][0]:.6f},{d['fiber_coordinates_mm'][2][1]:.6f})`；相邻中心距 `{d['pair_baseline_mm']:.6f} mm`。另计算径向 0.75×和 1.25×敏感性。

每路复拍频由 633 nm 两高斯场及 50 µm 接收模权重积分生成，反射镜倾角相位斜率为 `2k θ·(x,y)`；测量/参考束名义曲率半径各 1 m。三路相位去公共 piston 后，用零角附近 3×2 响应矩阵恢复角度。仿真步长 `0.0005°`，从零角到目标点逐路相位解缠。数值上该步长小于名义基线的单步半周期 `{d['unambiguous_half_range_deg']:.4f}°`；真实信号还须满足每步信噪比和失锁门槛。

## DWS 的 0.1°结果

| 项目 | X | Y | 解释 |
|---|---:|---:|---|
| 目标角 | +0.100000° | −0.070000° | 共同仿真真值 |
| 只读目标帧包裹相位 | {d['wrapped_single_frame_deg'][0]:+.6f}° | {d['wrapped_single_frame_deg'][1]:+.6f}° | 整周未知导致假角度 |
| 从零角逐步解缠 | {d['tracked_from_zero_deg'][0]:+.9f}° | {d['tracked_from_zero_deg'][1]:+.9f}° | 理想连续跟踪 |
| 连续跟踪模型偏差 | {d['tracked_error_nrad'][0]:+.2f} nrad | {d['tracked_error_nrad'][1]:+.2f} nrad | 固定零角标定矩阵非线性；非实机精度 |
| 高角拍频幅度/零角幅度 | {d['beat_amplitude_ratio_at_truth'][0]:.3f} | 三路近似相同 | 有限光纤接收模下相干对比度下降 |
| 假定散粒噪声角标准差 | {d['shot_noise_nrad_at_truth'][0]:.2f} nrad/1 s | {d['shot_noise_nrad_at_truth'][1]:.2f} nrad/1 s | 每路 10 nW、零角可见度 0.5、QE 0.8；电子学/RIN未知 |

名义单帧无歧义半范围仅 `±{d['unambiguous_half_range_deg']:.4f}°`，0.1°对应名义相邻基线约 `{d['phase_turns_pair_approx']:.2f}` 个相位周期量级。若先在 0.1°重新置零，再分别扫描 X/Y `±0.001°` 与 `±0.005°`，在这一理想模型下最大局部非线性偏差 `{max(abs(v) for row in d['local_rezero_scan'] for v in row['error_nrad']):.3f} nrad`；不含真实波前畸变和重新置零的不确定度。

| 光纤半径 / mm | 相邻距 / mm | 单帧半范围 / ° | 假设散粒噪声 X / nrad·1s |
|---:|---:|---:|---:|
{rows}

增大基线改善局部角度随机分辨率，同时缩小单帧无歧义范围；位置越靠近光斑边缘，实际到达功率可能下降，本表仍固定每纤 10 nW，因此**不是纤位优化结论**。

## 光斑横移敏感性

额外设定镜面反射后到接收面的有效传播臂 `0/50/100 mm`，横移按 `2·臂长·tan(角度)`，分别得到约 0/175/349 µm 的 X 移位。该传播臂**不是**用户给的 100 mm 不共路长度；只是未建成像中继前的敏感性参数。匹配曲率 `Rm=Rr=1 m` 时，50 mm 臂长的连续跟踪偏差约 `({d['walk_scenarios'][1]['tracked_error_nrad'][0]:.0f},{d['walk_scenarios'][1]['tracked_error_nrad'][1]:.0f}) nrad`；100 mm 时约 `({d['walk_scenarios'][2]['tracked_error_nrad'][0]:.0f},{d['walk_scenarios'][2]['tracked_error_nrad'][1]:.0f}) nrad`。这是**强烈依赖未知中继/波前曲率的算例**，不是实物漂移测量；共轭成像或曲率匹配的改变会改变耦合。

## 原五 ROI 模型在高角度的条件结果

以原冻结 TMM-only 五 ROI 预测内核在 `(L0,βx,βy)=(100.173 µm,+0.1°,-0.07°)` 生成 200–600 nm、每路 20001 点合成谱；波段、五 ROI 中心与直径等保持原配置。对三参数在该点作局部有限差分并联合传播五路谱点**独立**归一化白噪声：

| 每谱点强度噪声标准差 | X 角标准差 / nrad | Y 角标准差 / nrad |
|---:|---:|---:|
{noise}

与此前 0.0011°算例的同一 σ=1e-4 局部值约 0.56 nrad 对照，高角度 X/Y 约 8.55/8.90 nrad，灵敏度明显降低；这是同一 TMM proxy 的局部数学比较，**不证明完整空间系统在 0.1°仍准确**。将有限差分步长减半/加倍，预测标准差最大相对变化 `{v['max_relative_spread']:.2e}`，说明该局部导数数值稳定。固定 Y 与 L 扫描 X 的 `[0.08°,0.12°]` 上，81 点谱均方差仅找到真值这一局部极小值；这不能证明三参数全域唯一或噪声反演不跳谷。数据生成与估计使用同一 TMM proxy，本轮没有独立 full-spatial 高角真值、模型失配偏差或完整优化重复统计。

## 如何理解两法优势

在本次**人为指定且不等价**的噪声输入下，ROI 的 σ=1e-4 局部角标准差为 8.55/8.90 nrad；DWS 每纤 10 nW、1 s、只考虑散粒噪声约 4.77 nrad。不能由此排名，因为 ROI 的光谱积分时间、相关噪声、通量和 DWS 的实际纤端功率/电子学均未知。DWS 更突出的高角风险是相位整周歧义及光斑横移/曲率导致的系统偏差；ROI 更突出的高角风险是空间前向资格和谱敏感度下降。两者都有可借鉴处：DWS 需要 ROI 式的宽工作区模型失配审计，ROI 需要 DWS 式的时间序列/零位标定。

## 验证状态与缺口

- **已执行：** 三光纤 120°几何、纤位 ±25% 敏感性、零到 0.1°的连续解缠、单帧包裹、近工作点扫描、光斑横移敏感性；原五 ROI 冻结 TMM proxy 的高角合成谱、局部雅可比、导数步长检查、一维 X 谱误差扫描。`results.json`、`derivative_check.json` 持久保存；代码哈希位于 JSON。
- **未验证：** 0.1°高角完整空间 forward 采样收敛、真实全角盲反演、独立误差模型、三纤实际芯径/模式与坐标、接收端功率/拍频可见度、20 MHz 相位读取噪声、真实中继臂长与波前曲率、同一参考面和角度标准。先前 Stage3 在 0.019365° 的 `large_tilt` 空间联合加密已未通过；0.1°更不能从原小角结果直接外推。[Stage3 记录](MultiROI_Stage3_Results_20261012.md)。
- 压力 50 Pa 与 100 mm 不共路光程主要影响长度读数；本轮角度仿真未注入压力时间序列，不能推断数小时位移漂移已解决。

## 本地代码与复现

- 本轮最终入口：`../../work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/high_angle.py`；局部导数检查：`../../work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/validate_high_angle.py`。v1 平面波版本及 `make_v2.py` 保留历史，不覆盖旧科学结论。调用此前已保存的 `dws_multiroi_comparison_20261021_v1/compare.py` 以装载哈希通过的冻结 ROI CPU 源码；原 GPU TMM manifest 提供配置。
- 工作目录：仓库根；Windows Python 3.12.4，NumPy 1.26.4、SciPy 1.13.1、FINUFFT 2.4.1、threadpoolctl 2.2.0；本地环境 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。全部条件参数和随机种子 20261021 在入口 `C` 字典。高角结果写 `../../work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2/`；不覆盖旧输出。

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/high_angle.py' --output 'work/04_results_and_datasets/dws_multiroi_high_angle_20261021_replay'
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/validate_high_angle.py' --output 'work/04_results_and_datasets/dws_multiroi_high_angle_20261021_replay/derivative_check.json'
```
'''
p.write_text(report,encoding='utf-8')
append=[
('05_CodeNotes/Analysis_Code_Function_Index.md','''\n\n### 2026-10-21 高角度三路 DWS 与原五 ROI 条件对比\n\n| 文件（work/02_analysis_code下） | 功能/输入输出 | 验证状态 |\n|---|---|---|\n| dws_multiroi_high_angle_20261021_v1/high_angle.py | 平面波初版三纤高角跟踪与 TMM-only ROI 探索；输出 v1 results.json | 本地执行，未包含曲率下横移相位；保留历史非最终物理版本 |\n| dws_multiroi_high_angle_20261021_v2/high_angle.py | 加入匹配曲率场、三纤解缠/纤位/横移敏感性、原冻结五 ROI 高角代理；输出 v2 results.json | 本地执行；高角完整空间资格未验证 |\n| dws_multiroi_high_angle_20261021_v2/validate_high_angle.py | ROI 局部雅可比半/双步长诊断；输出 derivative_check.json | 本地执行，局部数值稳定，非物理资格 |\n| dws_multiroi_high_angle_20261021_v2/make_v2.py、document_high_angle.py | 从 v1 保留历史生成 v2 与报告/索引 | 本地执行的辅助脚本 |\n'''),
('sources.md','''\n\n### 2026-10-21 0.1° DWS/五 ROI 仿真\n\n| 路径 | 用途 | 状态 |\n|---|---|---|\n| `../work/02_analysis_code/dws_multiroi_high_angle_20261021_v1/` | 无波前曲率初版，保留历史 | 本地已执行；不作为最终耦合解释 |\n| `../work/02_analysis_code/dws_multiroi_high_angle_20261021_v2/` | 匹配波前曲率、三纤相位解缠和五 ROI 高角 TMM 探索 | 本地已执行；未通过高角完整空间资格 |\n| `../work/04_results_and_datasets/dws_multiroi_high_angle_20261021_v2/` | results.json、derivative_check.json 原始结果 | 本地已生成；条件仿真 |\n'''),
('log.md','''\n\n- 2026-10-21：按用户 0.1°附近及三根光纤 120°等角分布要求，新增高角 DWS 相位整周/连续解缠、纤位和光斑横移敏感性，与原五 ROI 冻结 TMM proxy 作局部条件比较；报告 [[04_Experiments/DWS_ThreeFiber_vs_MultiROI_HighAngle_20261021]]。高角完整空间资格和实机精度未验证。\n''')]
for rel,chunk in append:
    f=w/rel;s=f.read_text(encoding='utf-8')
    key='dws_multiroi_high_angle_20261021_v2/' if rel!='log.md' else 'DWS_ThreeFiber_vs_MultiROI_HighAngle_20261021'
    if key in s:raise RuntimeError('Index exists: '+rel)
    f.write_text(s+chunk,encoding='utf-8')
print(str(p))
