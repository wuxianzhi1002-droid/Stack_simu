"""Document the completed conditional study; append only to shared indices."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[3]
w=root/'wiki'; out=root/'work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1'
a=json.loads((out/'comparison.json').read_text(encoding='utf-8'))
b=json.loads((out/'scan_drift.json').read_text(encoding='utf-8'))
r=a['roi']; d=a['dws']
p=w/'04_Experiments/DWS_ThreeFiber_vs_MultiROI_Simulation_20261021.md'
if p.exists(): raise RuntimeError('Existing report must be preserved')
report=f'''---
type: experiment
status: draft
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz
  - ../../work/04_results_and_datasets/tmm_only_1688228/gpu/joint_spectra.npz
  - ../../work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1/comparison.json
  - ../../work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1/scan_drift.json
tags: [DWS, three-fiber, multi-ROI, angle, simulation]
---

# 三路光纤 DWS 与原五 ROI 倾角仿真对比

## 一句话结论

保留原五 ROI 完整空间观测和 TMM-only 反演，新增三路光纤相干拍频模型。完成单点随机传播、小角扫描和固定角四小时条件时序。下列结果由指定假设决定，**不是实物精度排名或 1e-8° 准确度认证**。

## 共同口径和输入

共同角度真值为 (+0.0011°, -0.0007°)。ROI 使用原 200–600 nm、五通道各 20001 谱点完整空间观测，以及已保存 TMM-only 最佳解。原观测 SHA256=`{r['observation_sha256']}`；NumPy 复算冻结 TMM proxy 与保存的 GPU 拟合谱最大绝对差 `{r['fit_proxy_max_abs_closure']:.3e}`。使用仓库已有 snapshot 中通过原 `verify_sources()` 哈希门的冻结 CPU 源码；未修改原五 ROI 模型。两套装置的实际参考面/角度映射未实物确认，当前把腔长梯度角与镜面转角当作相同真值仅是比较假设。

DWS 为三根光纤中心在半径 0.5 mm 的等边三角形、相邻间距 {d['baseline_mm']:.6f} mm；假设探测面高斯光束 1/e² 强度半径 0.9 mm、单模接收权重半径 50 µm、测量/参考场曲率半径各 1 m。以接收权重积分 `E_measure * conjugate(E_reference)` 得三路复拍频，去共同相位后用 3×2 小角标定矩阵估计镜面倾角。光源为 632.9915 nm；每路到达功率、可见度、量子效率、积分时间分别**假设** 10 nW、0.5、0.8、1 s。光纤实际模式/芯径/位置及到达功率未知；未做 20 MHz 逐采样 ADC 或电子学噪声仿真。

## 单点条件结果

| 项目 | X / nrad | Y / nrad | 性质 |
|---|---:|---:|---|
| ROI 原无实验噪声 TMM-only 单例偏差 | {r['white_noise_scenarios'][0]['angle_bias_nrad'][0]:+.3f} | {r['white_noise_scenarios'][0]['angle_bias_nrad'][1]:+.3f} | 模型失配单例 |
| ROI 谱点独立白噪声 σ=1e-5 | {r['white_noise_scenarios'][0]['angle_sigma_nrad_analytic'][0]:.3f} | {r['white_noise_scenarios'][0]['angle_sigma_nrad_analytic'][1]:.3f} | 局部随机标准差 |
| ROI 谱点独立白噪声 σ=1e-4 | {r['white_noise_scenarios'][1]['angle_sigma_nrad_analytic'][0]:.3f} | {r['white_noise_scenarios'][1]['angle_sigma_nrad_analytic'][1]:.3f} | 局部随机标准差 |
| ROI 谱点独立白噪声 σ=1e-3 | {r['white_noise_scenarios'][2]['angle_sigma_nrad_analytic'][0]:.3f} | {r['white_noise_scenarios'][2]['angle_sigma_nrad_analytic'][1]:.3f} | 局部随机标准差 |
| DWS 10 nW/纤、V=0.5、1 s | {d['shot_sigma_nrad_analytic'][0]:.3f} | {d['shot_sigma_nrad_analytic'][1]:.3f} | 散粒噪声近似下限 |

ROI 随机项由原冻结 TMM proxy 在最佳解附近对 (L0,βx,βy) 的有限差分雅可比传播并以 500 次独立抽样核对；未对每次噪声重新执行完整盲反演。真实谱点经 ILS、源和接收可相关，以上独立白噪声并非实测谱噪声。DWS 每路散粒相位噪声近似 `{d['phase_sigma_rad_each_1s']:.3g}` rad/1s；实际相位计、RIN、模式噪声未知。两项光功率/噪声假设未经同采集时间校准，**不能按表中数字排序两种方法**。

DWS 名义无噪声闭合偏差小于 0.00002 nrad，是正逆模型相同造成的数值闭合。将测量束相对移位 50 µm、曲率由 1 m 改为 0.8 m，若仍用旧零位，X 偏差 `{d['changed_curvature_and_shift_stale_zero_bias_nrad'][0]:.1f}` nrad；若在新状态重新置零，X 偏差 `{d['changed_curvature_and_shift_rezero_bias_nrad'][0]:.3f}` nrad。这是同时改变两项的**压力测试**，不是实测漂移归因。

## 扫描和长期条件时序

DWS 双轴各在真值附近扫描 ±0.001°、±0.0001° 和零偏移，固定零位小角矩阵，最大偏差 `{max(abs(v) for row in b['scan'] for v in row['bias_nrad']):.3g}` nrad。仅为所选理想高斯场的小范围检查；无反向迟滞物理模型。ROI 尚未在各扫描点生成新的完整空间观测，所以**没有完成两方法全角度误差曲线的同条件检验**。

四小时条件时序固定真实角、每 60 s 一点：DWS 测量束位移 0→50 µm、曲率 1→0.8 m，零位固定；ROI X+ 增益变化 0→1e-4，且每点添加谱噪声 σ=1e-4 的局部传播结果。扰动并不等强，不作方法排名。DWS X 末端约 `{b['fixed_angle_drift']['dws'][0]['end_nrad']:.1f}` nrad；ROI X 峰峰值约 `{b['fixed_angle_drift']['roi'][0]['peak_to_peak_nrad']:.2f}` nrad。JSON 含两轴标准差、60/600 s Allan 偏差和约 1 mHz ASD。ROI 的 60 s 噪声未经真实积分时间标定；DWS 60 s 随机项按散粒近似缩放。

## 验证状态和下一步

已执行：冻结源 SHA 检查、原观测 SHA 检查、GPU 拟合谱 NumPy 闭合、三路复场模型、500 次随机传播、DWS 小扫描及条件时间序列。未执行：ROI 各角度完整空间再生成/全局盲反演；实际光纤多模/单模接收、实测拍频/ADC/RIN；统一物理参考面标定、重新装夹和外部角度标准。`1e-8°` 仍只可作目标，不能据此宣称实验准确度。旧 [DWS 比较页](../03_Methods/DWS_vs_MultiROI_Angle_Precision_20261015.md)的“四象限相位”是 QPD 口径；本装置应保存三路光纤原始外差相位、直流光功率与拍频幅度。

## 复现

- 入口：`../../work/02_analysis_code/dws_multiroi_comparison_20261021_v1/compare.py`，`scan_drift.py`；修复历史 `repair_*.py` 保留，最终入口为前两者。工作目录为仓库根目录。
- 环境：Windows Python 3.12.4，NumPy 1.26.4、SciPy 1.13.1、FINUFFT 2.4.1、threadpoolctl 2.2.0；Python 位于 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`。全部参数和随机种子 20261021 写在 `compare.py`；输出内保存源码 SHA。
- 原始输入：`multi_roi_known_film_fullband_20261009_run01/observations.npz`、`tmm_only_1688228/gpu/{{joint_spectra.npz,summary.json,manifest.json}}`、仓库已有冻结 snapshot、`height_identifiability_20260915_inputs/input.npz`。输出：`../../work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1/{{comparison,scan_drift}}.json`。不覆盖已有输出。

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/02_analysis_code/dws_multiroi_comparison_20261021_v1/compare.py' --output 'work/04_results_and_datasets/dws_multiroi_comparison_20261021_replay'
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/02_analysis_code/dws_multiroi_comparison_20261021_v1/scan_drift.py' --previous 'work/04_results_and_datasets/dws_multiroi_comparison_20261021_replay/comparison.json' --output 'work/04_results_and_datasets/dws_multiroi_comparison_20261021_replay/scan_drift.json'
```
'''
p.write_text(report,encoding='utf-8')
items=[
('05_CodeNotes/Analysis_Code_Function_Index.md','''\n\n### 2026-10-21 三路光纤 DWS 与原五 ROI 条件对比\n\n| 文件（work/02_analysis_code下） | 功能/输入输出 | 版本与验证状态 |\n|---|---|---|\n| dws_multiroi_comparison_20261021_v1/compare.py | 原五 ROI 冻结观测/TMM 局部噪声传播和新三光纤复场相位模型；输出 comparison.json | 本地已执行，哈希与谱闭合通过；条件仿真非实机资格 |\n| dws_multiroi_comparison_20261021_v1/scan_drift.py | DWS 双轴小扫描与两方法四小时条件时序；输出 scan_drift.json | 本地已执行；ROI 扫描新 forward 未做 |\n| dws_multiroi_comparison_20261021_v1/repair_*.py、document_results.py | 保存输入快照接入修复与报告/索引生成步骤 | 辅助脚本，本地已执行 |\n'''),
('sources.md','''\n\n### 2026-10-21 三路光纤 DWS 对比来源\n\n| 路径 | 用途 | 状态 |\n|---|---|---|\n| `../work/02_analysis_code/dws_multiroi_comparison_20261021_v1/` | 三路 DWS 条件模型和原五 ROI 局部比较代码 | 本地已执行；原模型未修改 |\n| `../work/04_results_and_datasets/dws_multiroi_comparison_20261021_v1/` | comparison.json 与 scan_drift.json 原始输出 | 条件仿真，不是实测 |\n| `../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/frozen_dependencies_01/frozen_snapshot/` | 与旧 ROI 输出匹配的冻结 CPU 源码 | 原哈希门通过；只读 |\n'''),
('log.md','''\n\n- 2026-10-21：保留原五 ROI 模型及观测，新增三路光纤 DWS 条件模型；完成本地单点、扫描、随机传播和四小时合成漂移。见 [[04_Experiments/DWS_ThreeFiber_vs_MultiROI_Simulation_20261021]]；结果不是实机精度认证。\n''')]
for rel,chunk in items:
    dest=w/rel;s=dest.read_text(encoding='utf-8')
    key='dws_multiroi_comparison_20261021_v1/' if rel!='log.md' else 'DWS_ThreeFiber_vs_MultiROI_Simulation_20261021'
    if key in s: raise RuntimeError('Index already updated: '+rel)
    dest.write_text(s+chunk,encoding='utf-8')
print(p)
