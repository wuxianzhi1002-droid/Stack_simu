---
type: method
status: draft
created: 2026-08-26
updated: 2026-08-30
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v10.py
  - ../../../work/02_analysis_code/tmm_joint_inversion_v10.py
  - ../../../work/02_analysis_code/gpu_acc/PHASE0_PHASE1_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE2_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE3_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE3_IDENTIFIABILITY_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE4_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE5_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE3_DIAGNOSTICS_FREEZE_MANIFEST.json
  - ../../../work/02_analysis_code/gpu_acc/PHASE5_FREEZE_MANIFEST.json
  - ../../../work/02_analysis_code/gpu_acc/cluster_runs/1482539/phase4_result_summary.md
  - ../../../work/02_analysis_code/gpu_acc/cluster_runs/1484628/phase5_10npz_summary.md
  - ../../../work/02_analysis_code/gpu_acc/cluster_runs/1490550/phase6_401npz_summary.md
  - ../../../work/02_analysis_code/gpu_acc/cluster_runs/1485000/phase6_case46_cpu_gpu_diagnostic.json
  - ../../../work/04_results_and_datasets/static_stackrt_v10_20260825_232804/simulation_manifest.json
  - ../../../work/04_results_and_datasets/smoke_tmm_joint_inversion_v10_20260825_234110/analysis_report.md
  - ../../../work/04_results_and_datasets/smoke_tmm_joint_inversion_v10_fast_global_20260826_100832/fit_summary.json
tags:
  - V10
  - CUDA
  - GPU
  - TMM
  - inversion
  - performance
---

# V10 GPU 加速需求与阶段进展

## 一句话结论

V10 当前已经从“需要 GPU”推进到“Phase 2-6 已有可复核结果”的阶段，但它仍不是精度闭环结论：`full_ils` clean smoke 还存在 `541.717 nm` 的 Air 偏差，GPU 迁移解决的是吞吐与数值闭环，不自动解决 formal V10 自身的科学可用性问题。

## 背景

V10 相比 v9 的新增点主要是：

1. 生成端区分 `reported_wavelengths` 和 `true_pixel_center_wavelengths`
2. 引入 QE、光源包络和 Gaussian ILS 的正式合同
3. 继续保持六参数 `Air + 4 films + Angle` 的 formal 反演接口
4. 结果目录 `static_stackrt_v10_20260825_232804/` 当前 manifest 仍写 `Air=100.0`

因此，GPU 迁移的核心不是“把优化器搬上 GPU”，而是把 `strict TMM -> strict response(含 ILS/QE) -> B=13 Jacobian -> formal local fit` 这条最慢链路逐段冻结、闭环并验证。

## 当前阶段口径

### Phase 0 / Phase 1

- 目标：只做 strict TMM CPU/GPU 数值闭环，不碰 ILS、Jacobian、optimizer 和 formal V10 代码
- 约束：计算只能在集群 GPU 分区执行，登录节点只做 setup、submit、status、result、cancel
- 结论：GPU 迁移必须先冻结 strict TMM 数值合同，再谈后续阶段

### Phase 2

- 目标：在冻结 strict TMM 基础上加入 nominal source envelope、QE、Gaussian ILS、reported-axis sampling 和 sample/reference normalization
- 边界：仍不接入 `scipy.least_squares`、JAX、autodiff 或全局搜索
- 结论：Phase 2 把“物理响应链”与“优化器链”分开，避免一次迁移过多变量

### Phase 3

- 目标：对一个六参数向量构造 `(13, 6)` batch，完成中心差分 Jacobian
- 额外诊断：`PHASE3_IDENTIFIABILITY_README.md` 记录了 Air-Angle 可辨识性诊断与 near-zero angle sweep
- 关键冻结：`PHASE3_DIAGNOSTICS_FREEZE_MANIFEST.json`
- 结论：Phase 3 已明确当前 formal V10 存在强 Air-Angle 平坦谷，后续 Phase 4 的终点分离不能直接归咎于 GPU kernel

### Phase 4

- 范围：单个 clean NPZ 的 GPU local optimizer 集成，SciPy `least_squares` 仍在 CPU，GPU 只提供 residual/Jacobian callback
- 作业：`1482539`
- 结果：
  - 初始 residual/Jacobian 数值闭环 `PASS`
  - CPU / GPU 优化器都以相同 `ftol` 状态收敛
  - 严格终点等价 `FAIL`
  - warm optimizer speedup `16.54x`
  - cold single-NPZ speedup 只有 `1.07x`
- 解读：Phase 4 证明 GPU callback 数值链本身可用，但 formal 优化路径会沿 Air-Angle 平坦谷分叉，因此它不是“GPU defect”，也还不能宣称端到端严格等价

### Phase 5

- 范围：formal V10 本地拟合 GPU 集成，固定首批 10 个 NPZ
- 作业：`1484628`
- 关键冻结：`PHASE5_FREEZE_MANIFEST.json`
- 结果：
  - `10/10` 完成
  - `10/10` same-parameter CPU/GPU strict closure 通过
  - 最大 closure RMSE / max abs 为 `1.062e-13 / 3.501e-13`
  - 总运行时间 `252.639 s`
  - 启动摊销后相对 CPU 本地尝试约 `39.89x` 加速
  - 全部 10 个 case 都命中 `PSS` 边界，部分 case 命中 `Angle` 上界
- 解读：Phase 5 已证明 formal 本地拟合接口可以安全接 GPU，但科学拟合质量仍受模型与边界影响

### Phase 6

- 范围：401 个 NPZ 的 formal V10 GPU local-fit 全量执行
- 最终通过作业：`1490550`
- 结果：
  - `401/401` 文件全部处理完成
  - `380/401` GPU optimization success
  - `21/401` 被记录为 formal non-convergence，而不是 GPU runtime failure
  - `380/401` same-parameter CPU/GPU closure 通过
  - 总时长 `8745.756 s`，约 `2.429 h`
  - 吞吐 `2.751 NPZ/min`
  - 相对 CPU baseline 的摊销速度提升约 `32.16x`
- 解读：Phase 6 的验收口径已经从“所有 case 都要收敛”改成“GPU 计算链通过，formal non-convergence 单独记为科学问题”

## 特殊诊断：case46

`cluster_runs/1485000/phase6_case46_cpu_gpu_diagnostic.json` 说明：

- 输入为 `static_spectrum_angle_in_spec_r0005_seed22260830.npz`
- GPU 的 8 个 local starts 全部因为 `max_nfev=600` 耗尽而未收敛
- CPU 在同一组 starts 下有 2 个分支达到 `gtol` 收敛
- GPU / CPU 的前向数值链并未破坏，分类被记录为 `GPU-only convergence difference`

这说明当前问题已不再是“GPU forward 是否算对”，而是 formal local optimizer 在平坦谷中的收敛行为对实现细节仍很敏感。

## 当前可确认结论

- 需要优先加速的仍是 `strict TMM + ILS + Jacobian`，不是先换优化器框架
- GPU 路径已经能在 formal V10 局部拟合里提供稳定、可复核的吞吐提升
- GPU 迁移不应掩盖 formal V10 本身的精度问题，尤其是 `full_ils` clean smoke 和边界命中问题
- V10 当前的 `Air=100.0` 数据口径需要与 v9 主线分开表述，避免被误读成 `1 mm` 结论的延续

## 需要人工确认

1. V10 是否明确按 `100 um` 数据集管理，而不再沿用 `1 mm` 叙述。
2. `full_ils` clean smoke 的 `541.717 nm` Air 偏差是否要先在 CPU formal 路径归因关闭，再继续扩 GPU。
3. `21/401` formal non-convergence 是否可以作为正式验收口径接受。
4. `PSS / Angle` 大量边界命中是物理不可辨识、边界过紧，还是生成口径仍不一致。
