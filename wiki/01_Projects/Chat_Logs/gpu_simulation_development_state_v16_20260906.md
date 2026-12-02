---
type: project
status: reviewed
created: 2026-09-06
updated: 2026-09-06
sources:
  - ../../../work/02_analysis_code/gpu_acc/v16_optimizer/
  - ../../../work/04_results_and_datasets/v16_eq99x_nonzero_stage3_remote_collected/
  - ../../../work/04_results_and_datasets/v16_stage1c_equal_bandwidth_v15_angles_gpu_job1559816_20260906/
tags:
  - V16
  - GPU
  - EQ-99X
  - multi-angle
  - bandwidth
---

# GPU 仿真开发状态快照：V16

## 当前正式状态

- V16 Stage 3 已将 0° 从角度候选中排除。
- 角度设计网格为 0.02°–0.20°、步长 0.02°；45 个双角组合 × 9 个测角扰动场景。
- 220–580 与 200–800 nm 均选出 0.02°/0.20°。
- 正式 Stage 3 jobs `1558779`、`1558780` 均 PASS，共 200 组、400 fits、400/400 closure。
- 多角度使 σmin 提高约 51%–53%、条件数降低约 11%，但 Air 绝对误差均值增加约 6%。
- Stage 1C job `1559816` 使用 V15 Stage 1 的 100 个逐 NPZ 固定测量角，完成五个 200 nm 等带宽窗口的信息对照。
- 等带宽结果支持 200–500 nm 为高信息区，600–800 nm 为五参数联合辨识最弱区。
- 所有正式数值任务使用 RTX 4090、严格 EQ-99X/TMM/ILS GPU 前向；没有在登录节点执行数值仿真。

## 正式结果入口

- 知识报告：[[04_Experiments/Simulation_Reports/TMM_Joint_inversion/TMM_Joint_Inversion_V16_Nonzero_Angle_Band_Information_20260906]]
- Stage 3：`work/04_results_and_datasets/v16_eq99x_nonzero_stage3_remote_collected/`
- Stage 1C：`work/04_results_and_datasets/v16_stage1c_equal_bandwidth_v15_angles_gpu_job1559816_20260906/results/`

## 下一步

1. 用真实实验最小可靠角度替代当前 0.02° 下界后重新做角度组合枚举。
2. 对 200–500 nm 高信息区核验材料色散、光源、QE 和探测器模型可信度。
3. 多角度测试逐角度协方差归一化、共享/独立 nuisance 和等总前向预算。
4. 在获得多次真实标定残差曲线后进入 PCA nuisance Stage 4。
