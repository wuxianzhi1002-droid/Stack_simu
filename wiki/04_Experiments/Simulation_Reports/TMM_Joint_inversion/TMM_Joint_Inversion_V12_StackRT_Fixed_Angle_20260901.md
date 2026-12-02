---
type: experiment
status: reviewed
created: 2026-09-01
updated: 2026-09-01
sources:
  - ../../../../work/01_simulation_models/01_Lumerical_Workflow/main_v12.py
  - ../../../../work/02_analysis_code/tmm_joint_inversion_v12.py
  - ../../../../work/02_analysis_code/gpu_acc/v12_optimizer/fixed_angle_gpu.py
  - ../../../../work/02_analysis_code/gpu_acc/v12_optimizer/gpu_runner.py
  - ../../../../work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_stackrt_results.py
  - ../../../../work/04_results_and_datasets/static_stackrt_v12_20260901_010407/simulation_manifest.json
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_fixed_angle_gpu_results.json
  - ../../../../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_stackrt_450_580_analysis.json
tags:
  - V12
  - StackRT
  - fixed-angle
  - boundary-penalty
  - GPU
  - Paratera
---

# TMM Joint Inversion V12：StackRT 固定角度与边界处理

## 一句话结论

V12 已完成建议 1 和建议 2 的方案 A，并用真实 StackRT API 数据完成 401 例 RTX 5090 正式反演；流程 401/401 PASS，但 450–580 nm 下五参数条件数中位数为 `3.05245e5`、边界命中 `131/401`，说明下一瓶颈是窄波段下薄膜参数可辨识性，而不是 Angle 是否继续作为自由参数。

## 实施口径

### 建议 1：边界命中处理

- 参数进入归一化边界 2% 区域后启用软惩罚，权重 `0.05`。
- 最终排序先以纯光谱 cost 的 `0.1%` 相对等价带为门禁，再比较终止质量、边界严重度、硬边界命中、optimality 和光谱 cost。
- 显著更优的边界光谱解不会被强制丢弃，所有边界结果仍保留标志。

### 建议 2：只采用方案 A

- clean：真实角度和测量角度均为 `0 deg`。
- 非 clean：真实设置角度均匀分布在 `0.1–0.2 deg`。
- 独立测量满足 `b=a+e`，`e ~ N(0, 0.01^2 deg^2)`。
- 反演中 Angle 固定为测量值 `b`，仅拟合 Air、HSQ、PSS、SOC、TiO2 五参数。
- 不实现、不启用方案 B 的 Angle MAP 先验。

## 数据门禁

用户本地生成的数据目录：

`work/04_results_and_datasets/static_stackrt_v12_20260901_010407`

检查结果：

- manifest：`backend=api`、`version=main_v12`、`dataset_count=401`、`failures=[]`。
- 逐个 NPZ：401/401 可读取，`optical_backend=api`，无 NaN/Inf 或损坏。
- 波段：450–580 nm；输出 6501 点，采样 0.02 nm。
- 角度关系 `b-a-e` 最大绝对数值误差：`1.39e-17 deg`。
- 上传后本地/远端 401 NPZ 组合 SHA-256 一致：`ee1ae0fd5ff4e878b17fd9cff4cc152debd5831efa9f0b4ead5a49b78a9ce677`。

## GPU 正式运行

- smoke：job `1525852`，exit code 0，closure PASS。
- production：job `1525880`，exit code 0，401/401 terminated、closure 401/401。
- GPU：RTX 5090，单卡；CUDA 12.8 / `tmm5090`。
- global：CuPy strict full-ILS、fresh population、B=40。
- local：五参数中心差分批量 B=11。
- 净求解时间：703.120 s；吞吐率 34.219 case/min。
- global/local：291.809 / 315.059 s。
- 峰值显存：0.944 GiB。

## 正式误差

| 指标 | mean | median | P95 | max |
|---|---:|---:|---:|---:|
| Air 绝对误差 / nm | 3.88817 | 1.52264 | 18.6069 | 48.2825 |
| 薄膜 MAE / nm | 2.72568 | 1.44549 | 6.94211 | 8.61675 |
| Angle 测量绝对误差 / deg | 0.00780762 | 0.00661757 | 0.0192415 | 0.0339188 |
| strict exact RMSE | 0.00711193 | 0.000337193 | 0.0406597 | 0.0772913 |
| 五参数条件数 | 303113 | 305245 | 356483 | 392843 |

## 结果分析

### 边界惩罚有效但不能消除不可辨识边界解

- 最终边界命中 `131/401`，near-boundary `140/401`。
- 参数命中次数：PSS `86`、SOC `50`、HSQ `45`；同一案例可命中多个参数。
- 软惩罚在 `320/401` 个案例中改变等价候选排序。
- 所选候选相对最低光谱 cost 的增量中位数仅 `5.06e-11`，P95 为 `2.00e-9`，说明排序变化发生在真正近似等价的候选间。

### 固定 Angle 可执行，但强相关物理结构仍存在

- 角度测量误差样本标准差 `0.009785 deg`，符合 0.01 deg 设置。
- `|Angle error|` 与 Air 绝对误差 Pearson 相关系数 `0.111`，与薄膜 MAE 为 `0.041`；测角误差不是薄膜误差恶化的唯一主因。
- 将 Angle 临时加入六参数诊断后，`|rho(Air,Angle)|` 中位数接近 1。固定 Angle 避免优化器沿该方向漂移，但不会增加波段内的薄膜独立信息。

### 与 TMM 220–580 nm V12 的对照限制

按同名案例对齐后，StackRT 450–580 nm 的 Air 误差更低 `183/401`，薄膜 MAE 更低仅 `54/401`。总体上：

- Air 绝对误差均值增加 `20.06%`。
- 薄膜 MAE 均值增加 `107.47%`。
- 边界命中率由 `12.47%` 增至 `32.67%`。
- 条件数中位数增加约 `28.17` 倍。

但该对照同时改变后端和波段，不能把差异单独归因于 StackRT。严格消融需要另行生成 StackRT 220–580 nm 同协议数据。

## 高风险噪声组

Air 和薄膜误差最高的组集中在：

- `absolute_accuracy / out_of_spec_stress`：Air `24.56 nm`，film `7.081 nm`，边界 `10/10`。
- `combined / out_of_spec_stress`：Air `19.21 nm`，film `6.411 nm`，边界 `10/10`。
- `combined / spec_limit`：Air `17.58 nm`，film `6.737 nm`，边界 `10/10`。
- `absolute_accuracy / spec_limit`：Air `15.95 nm`，film `6.767 nm`，边界 `10/10`。
- `absolute_accuracy / in_spec`：Air `9.237 nm`，film `5.877 nm`，边界 `10/10`。

## 后续建议

1. 继续采用方案 A，不引入 Angle MAP 先验。
2. 下一优先级是 StackRT 220–580 nm 同协议消融，以隔离后端与波段影响。
3. 优先研究 absolute accuracy、axis scale、combined 对膜厚 Jacobian 的影响，不通过无限增大边界惩罚掩盖不可辨识性。
4. 正式报告继续同时保留光谱 RMSE、参数误差、边界标志和条件数。

## 来源路径

- 数据 manifest：`../../../../work/04_results_and_datasets/static_stackrt_v12_20260901_010407/simulation_manifest.json`
- 正式结果：`../../../../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_fixed_angle_gpu_results.json`
- 可复现分析：`../../../../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_stackrt_450_580_analysis.md`

