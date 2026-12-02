---
type: project
status: reviewed
created: 2026-08-31
updated: 2026-08-31
sources:
  - ../../../work/02_analysis_code/gpu_acc/PHASE0_PHASE1_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE3_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE4_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE5_README.md
  - ../../../work/02_analysis_code/gpu_acc/PHASE6_README.md
  - ../../../work/04_results_and_datasets/tmm_joint_inversion_v11_gpu_acc_20260831_020723/v11_pipeline_summary.md
  - ../../../work/04_results_and_datasets/tmm_joint_inversion_v11_220_580_gpu_global_20260831_163456/v11_220_580_gpu_global_401_summary.md
  - ../../../work/04_results_and_datasets/tmm_joint_inversion_v11_450_580_gpu_global_20260831_170913/v11_450_580_gpu_global_401_summary.md
tags:
  - STACK_simu
  - Paratera
  - CuPy
  - GPU
  - TMM
  - V11
---

# GPU 仿真开发状态快照

## 当前目标

当前项目采用全量 GPU 评价架构：

```
GPU population-batched strict full_ILS differential evolution
    -> GPU strict local residual + B=13 center-difference Jacobian
    -> CPU SciPy optimizer orchestration and result aggregation
```

“全量 GPU”指所有物理模型、strict TMM、spectrometer response、ILS、残差和目标函数评价在 GPU；SciPy 的差分进化/least_squares 控制流、文件 I/O、排序和汇总仍在 CPU。

默认约束：

- 正式 V10 物理模型、参数定义、bounds、residual、loss、差分步长、容差和输出逻辑不修改。
- 使用 float64/complex128、单 GPU、resident CuPy arrays。
- Global 默认 strict `full_ils`、fresh population、`vectorized=True`、`updating="deferred"`。
- 六参数 `popsize=8` 时 global population batch 为 B=48。
- Local 六参数中心差分为 B=13。
- 不默认使用 CPU scalar global、`fast_no_ils`、coarse ILS、旧 population/starts、JAX、autodiff、混合精度或多 GPU。
- 登录节点只做文件管理、环境/依赖、import、资源查询、提交和收集；数值任务只能在 Slurm GPU 节点执行。

## 正式 V10 冻结状态

正式文件：

- `work/02_analysis_code/tmm_joint_inversion_v10.py`
- 冻结 SHA-256：`d0c5076deef971a3cce169220e37072fa8dd61a24f6a21401707f6150474b321`

V10 Phase 0–6 已完成并作为架构参考冻结。Phase 4 单 NPZ endpoint equivalence 曾为 FAIL，但 initial residual/Jacobian closure 通过，原因归因于 Air–Angle 病态 valley；不得把该历史审计误读为 GPU forward/Jacobian 错误。

Phase 3 identifiability 已确认：

- `||J_Angle|| -> 0` 接近正入射。
- `|rho_Air_Angle| ~= 1`，存在强局部相关。
- raw/scaled Jacobian condition number 可能很高。
- 不得仅用“角度不可辨识”概括，需分别报告 Angle norm、Air–Angle correlation、singular values 和 condition number。

## 关键 GPU 代码

核心 backend 与 strict path：

- `work/02_analysis_code/gpu_acc/v10_gpu/backend/base.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/backend/cupy_backend.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/spectrometer/cupy_backend.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/jacobian/batched.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/phase5_cache.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/phase5_runner.py`
- `work/02_analysis_code/gpu_acc/v10_gpu/phase6_full_runner.py`

全量 GPU global path：

- `work/02_analysis_code/gpu_acc/v10_gpu/global_search.py`
  - CuPy resident strict full-ILS population objective。
  - 只把每个候选的 scalar energy 返回 CPU。
  - 支持 SciPy vectorized 输入、批量/分块和 timing profile。
- `work/02_analysis_code/gpu_acc/v11_optimizer/gpu_global_batch_benchmark.py`
  - global objective semantics、ranking、B=48 和 speedup 验证。
- `work/02_analysis_code/gpu_acc/v11_optimizer/wideband_gpu_global_401_runner.py`
  - 每个 NPZ 独立 fresh population。
  - B=48 GPU full-ILS DE。
  - 选择多样候选后执行 GPU strict q-local。
  - 单 backend 跨所有案例复用。
- Slurm 入口：
  - `work/02_analysis_code/gpu_acc/run_v11_220_580_gpu_global_401.sh`
  - `work/02_analysis_code/gpu_acc/run_v11_450_580_gpu_global_401.sh`

## 已验证 V11 运行

### Stage 1–2 / q=theta^2

- JOBID：`1498778`
- 401/401 完成，GPU closure 全部通过。
- ranking 修正后，clean case strict cost 显著下降。
- q=theta^2 用于该 V11 分支，不能回写正式 V10。

### Global basin diagnostic

- JOBID：`1499959`
- `full_ils` 与 `fast_no_ils` 五案例比较。
- strict same-basin：3/5。
- 该结果仅为诊断，不是 401-case 统计，也不改变当前全量 GPU 默认契约。

### 220–580 nm 全量 GPU 401-case

- JOBID：`1514049`
- 状态：COMPLETED，ExitCode 0:0。
- 401/401，terminated 401/401，strict closure 401/401。
- fresh GPU DE 401/401，B=48 始终成立。
- backend 初始化 1 次，resident constants reused=True。
- 总 runtime：1936.343 s；平均 4.791 s/case；12.425 cases/min。
- GPU global：984.819 s；GPU local：928.383 s。
- peak GPU memory：3.126 GiB。
- 输出目录：`/vast/scxl838/v11_optimizer_runs/1514049/results`。
- 本地归档：
  `work/04_results_and_datasets/tmm_joint_inversion_v11_220_580_gpu_global_20260831_163456/`

### 450–580 nm 全量 GPU 401-case

- JOBID：`1514759`
- 状态：COMPLETED，ExitCode 0:0。
- 401/401，terminated 401/401，strict closure 401/401。
- fresh GPU DE 401/401，B=48 始终成立。
- backend 初始化 1 次，resident constants reused=True。
- runner runtime：886.975 s；平均 1.930 s/case；27.126 cases/min。
- GPU global：329.801 s；GPU local：375.499 s。
- peak GPU memory：1.130 GiB。
- 输出目录：`/vast/scxl838/v11_optimizer_runs/1514759/results`。
- 本地归档：
  `work/04_results_and_datasets/tmm_joint_inversion_v11_450_580_gpu_global_20260831_170913/`

## 波段诊断结论

450–580 相比 220–580 更快约 2.18x，但参数恢复整体更差：

| 指标均值 | 450–580 | 220–580 |
|---|---:|---:|
| Air error | 4.701 nm | 3.323 nm |
| film MAE | 2.768 nm | 1.394 nm |
| Angle error | 0.04122 deg | 0.02955 deg |
| exact RMSE | 0.006947 | 0.013222 |

Interpretation：

- 450–580 的 exact RMSE 更低，不等价于参数更准确；窄波段允许更多参数补偿。
- 至少命中边界的案例：450–580 为 220/401，220–580 为 137/401。
- 450–580 中 Angle 边界命中 128 次，220–580 为 90 次。
- closure 数值均在约 1e-15，问题是参数可辨识性/模型扰动，不是 GPU 数值路径不一致。

## 集群固定配置

- SSH alias：`Paratera-scxl838`
- SSH config：`C:\Users\wuxianzhi\paratera_config`
- remote project：
  `/vast/scxl838/phase5_workspace_20260828/02_analysis_code/gpu_acc`
- Conda：`tmm5090`，Python 3.11
- CUDA module：`cuda/12.8`
- Miniforge 优先：`miniforge3/26.3.2-3`
- 主队列：`gpu_5090`，备用：`gpu_4090`
- 默认 fallback：PENDING 600 s 后切换；RUNNING 作业不迁移。
- 一张 GPU；5090 默认 8 CPU cores。
- 数据集远端路径按作业单独确认，不要假设路径永久存在。
- 结果优先保存在 `/vast/scxl838/v11_optimizer_runs/<JOBID>/`，验证后再收集到本地。

## 继续工作时的入口

1. 新任务优先读取本页、对应结果 JSON/summary 和 `work/02_analysis_code/gpu_acc/` 现有脚本。
2. 不要重跑历史 V10 Phase 1–6，除非用户明确要求重新验证。
3. 新的生产作业默认采用 GPU population-batched strict full-ILS global + GPU strict local。
4. 提交前检查：formal V10 hash、数据集数量、GPU 可见数、resident backend、B=48、raw Slurm logs。
5. 报告必须区分执行 PASS 与科学参数恢复质量，不能只报告最终 cost。
6. 若涉及波段、Angle 参数化、ranking、global basin，应保持 V10 冻结，在 V11/独立分支中修改。
7. 远端空间紧张时，先本地备份并做 SHA-256 校验；删除只能针对明确单文件，禁止递归批量删除。
