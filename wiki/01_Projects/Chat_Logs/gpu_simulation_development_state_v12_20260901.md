---
type: project
status: reviewed
created: 2026-09-01
updated: 2026-09-01
sources:
  - ../../../work/01_simulation_models/01_Lumerical_Workflow/main_v12.py
  - ../../../work/02_analysis_code/tmm_joint_inversion_v12.py
  - ../../../work/02_analysis_code/gpu_acc/v12_optimizer/fixed_angle_gpu.py
  - ../../../work/02_analysis_code/gpu_acc/v12_optimizer/gpu_runner.py
  - ../../../work/02_analysis_code/gpu_acc/run_v12_stackrt_450_580_gpu_global_401.sh
  - ../../../work/04_results_and_datasets/tmm_joint_inversion_v12_stackrt_450_580_gpu_job1525880_20260901/results/v12_fixed_angle_gpu_results.json
tags:
  - V12
  - GPU
  - StackRT
  - fixed-angle
---

# GPU 仿真开发状态快照：V12

## 当前正式结论

- V12 只采用 Angle 方案 A：固定独立测量值；MAP 先验禁用。
- 建议 1 的边界软惩罚和等价候选排序已实现，边界结果不删除。
- 本地 StackRT API 数据 `static_stackrt_v12_20260901_010407` 已通过 401 NPZ 门禁。
- GPU smoke job `1525852` PASS。
- GPU production job `1525880`：401/401、closure 401/401、exit code 0。
- 正式波段为 450–580 nm，不得与早先 TMM 220–580 nm 批次混写。

## V12 关键文件

- 数据生成：`work/01_simulation_models/01_Lumerical_Workflow/main_v12.py`
- CPU 解算：`work/02_analysis_code/tmm_joint_inversion_v12.py`
- GPU 后端：`work/02_analysis_code/gpu_acc/v12_optimizer/fixed_angle_gpu.py`
- GPU runner：`work/02_analysis_code/gpu_acc/v12_optimizer/gpu_runner.py`
- StackRT Slurm：`work/02_analysis_code/gpu_acc/run_v12_stackrt_450_580_gpu_global_401.sh`
- 结果分析：`work/02_analysis_code/gpu_acc/v12_optimizer/analyze_v12_stackrt_results.py`

## 正式结果摘要

- Air 绝对误差：mean `3.88817 nm`，P95 `18.6069 nm`。
- 薄膜 MAE：mean `2.72568 nm`，P95 `6.94211 nm`。
- 边界命中：`131/401`；PSS/SOC/HSQ 命中次数为 `86/50/45`。
- 五参数条件数中位数：`305245`。
- 净运行时间：`703.120 s`；吞吐率 `34.219 case/min`；峰值显存 `0.944 GiB`。

## 下一入口

下一项最有价值的验证是生成 StackRT 220–580 nm 同协议数据，和现有 TMM 220–580 nm 做只改变前向后端的消融。当前 StackRT 450–580 nm 结果已经证明工程闭环，但不能隔离后端与波段效应。

详细报告：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V12_StackRT_Fixed_Angle_20260901]]

