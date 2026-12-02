---
type: experiment
status: reviewed
created: 2026-07-24
updated: 2026-07-30
sources:
  - ../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/README.md
  - ../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/report/global_optimizer_comparison.md
  - ../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/benchmark_runs/v2_cma_ipop_verified/algorithm_summary.csv
  - ../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/benchmark_runs/v2_cma_ipop_verified/benchmark_metadata.json
tags:
  - experiment
  - stackrt
  - tmm
  - inversion
  - benchmark
  - latency
  - static-spectrum
  - angle
---

# 高速静态光谱 TMM 反演基准 v2

## 一句话结论

`high_speed_static_spectral_inversion_v2` 在 v1 基础上把参数扩展为 `Air + 4 层膜厚 + Angle`，并引入 `pycma + IPOP` 的 CMA-ES smoke 基准。当前 smoke 运行虽已能稳定逼近真值，但中位延迟仍在 `3.1-4.9 s`，距离 `100 Hz` 在线目标仍差约 `300-500x`。

## 背景

该基准面向“仅凭静态 `I(lambda)` 反演空气腔、四层膜厚和微小角度偏移”的速度与精度评估。相较 [[04_Experiments/Simulation_Reports/High_Speed_Static_Spectral_Inversion_v1_20260717|v1]]，v2 主要增加了 `Angle` 维度，并把验证重点放到 `pycma` 的 `CMAEvolutionStrategy` 及其 IPOP 重启策略上。

## 关键设置

- 栈结构为 `RefReflector / Air / HSQ / PSS / SOC / TiO2 / Cu`。
- 搜索范围：
  - `Air: 998-1002 um`
  - `HSQ: 20-40 nm`
  - `PSS: 1-20 nm`
  - `SOC: 30-50 nm`
  - `TiO2: 30-50 nm`
  - `Angle: 0-0.1 deg`
- 前向模型按斜入射 `Rp` 口径计算，保持与 StackRT/TMM 对照中使用的 `q = n / cos(theta)`、`k0 * n * cos(theta) * d` 与 `3e8 / lambda_nominal` 约定一致。
- 拟合波段为 `450-580 nm`，波长步进 `0.02 nm`，共 `6501` 个采样点。
- `benchmark_metadata.json` 还记录了单次前向计算量级约 `0.6765 ms`，因此当前瓶颈主要在“全局搜索轮数与候选评估总量”，而非单次谱线生成本身。

## 结果

### 1. 已核验的 CMA-ES smoke 结果

`algorithm_summary.csv` 目前只核验了 `cmaes / absolute` 这一组 smoke case：

| 日期 | `Air_MAE (um)` | `Angle_MAE (deg)` | 四层膜厚 `MAE (nm)` | `spectral_rmse_mean` | `latency_p50_ms` |
|---|---:|---:|---:|---:|---:|
| `20260717` | `0.00846` | `0.01738` | `0.00036-0.00235` | `2.11e-07` | `3136.10` |
| `20260718` | `0.00456` | `0.00741` | `0.00018-0.00123` | `1.14e-07` | `4880.96` |

两次 smoke 均表明，CMA-ES 已能把 Air、Angle 和四层膜厚误差压到很低，但 `under_10ms_rate = 0.0`，说明它距离在线推理仍有数量级差距。

### 2. 参数可观测性比 v1 更接近真实问题

README 强调，`Angle` 与 `Air` 会共同影响谱线相位和包络，因此 v2 比 v1 更接近真实装调场景；当前 smoke 结果说明在理想闭环下二者可以被同时校正，但代价是搜索维度和优化成本明显上升。

### 3. 当前更像算法筛选台，而不是实时方案

`global_optimizer_comparison.md` 给出的候选评估吞吐包括：

- `scipy_workers_style_thread_map_4` 约 `344 candidates/s`
- `single_thread_loop` 约 `224 candidates/s`
- `numpy_vectorized_batch` 约 `95 candidates/s`

这意味着现阶段更适合把 v2 当作“优化器路线筛选平台”，而不是已经接近实时部署的反演器。

## 当前结论

- v2 成功把 v1 的静态基准扩展到更贴近实际的 `Angle` 联合反演场景，并验证了 CMA-ES smoke 路线可收敛。
- 当前主要矛盾已从“能否拟合对”转为“能否把 `3-5 s` 延迟压到接近 `10 ms` 以内”。
- 后续是否继续投入 `cmaes`，还是切向 `de/direct/fft_hybrid/local/sobol` 等候选算法，值得单独做体系化比较。

## 待确认问题

- 是否继续沿 `high_speed_static_spectral_inversion_v2` 当前 README 路线，把更多优化器纳入统一 benchmark？
- `development` 与 `final` 数据集是否需要彻底分层，避免 smoke case 与正式验收口径混用？

## 来源路径

- `../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/README.md`
- `../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/report/global_optimizer_comparison.md`
- `../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/benchmark_runs/v2_cma_ipop_verified/algorithm_summary.csv`
- `../../../work/04_results_and_datasets/high_speed_static_spectral_inversion_v2/benchmark_runs/v2_cma_ipop_verified/benchmark_metadata.json`
