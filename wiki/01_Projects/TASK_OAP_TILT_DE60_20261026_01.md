---
type: project
status: reviewed
created: 2026-10-26
updated: 2026-10-26
tags: [task, OAP, DE, convergence]
sources:
  - work/02_analysis_code/oap_tilt_default_20261026_v3/
  - work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/
---

# TASK_OAP_TILT_DE60_20261026_01：60代差分进化收敛验证

## 目标

对上一任务中达到40代上限的两次M0搜索，将差分进化最大代数提高到60，验证是否满足原优化器收敛准则。

## 固定范围与控制变量

- 复用上一任务的同一GH5五ROI观测和known-only输入；不重新生成全谱。
- 仍使用原近似M0、七参数定义与bounds、`S_both`、种群56、`tol=1e-8`、`atol=0`、deferred/vectorized、无polish及原局部拟合设置。
- 只将DE `maxiter`从40改为60；运行两个seed 2026102601、2026102602。
- 两个seed各自从确定性seed对应的新bounds-uniform初始群体开始；不把上一轮参数/候选/检查点用作初值。
- 保留原v2代码、观测与结果；代码、输出均写入独立v3目录。
- 单GPU、有界运行：3300秒软预算、3500秒硬限；不自动继续提高代数。

## 验收

1. 两seed均保存DE终态、nit、success/message、完整代际轨迹和局部候选。
2. 检查`success`、停止指标与`tol`，不能以局部最小二乘成功代替DE收敛。
3. 回收结果及日志并核对远端文件SHA；核查输出有限性及残差闭合。
4. 明确报告最佳目标变化与是否达到停止准则；不改变任何科学门槛，也不把该近似模型结果解释为全局唯一或实验精度。

## 完成结果

两seed均达到60代上限，`success=false`，最后指标仍高于`1e-8`；此任务完成了验证，但验证结论为DE在60代内仍未收敛。详见[[04_Experiments/OAP_Tilt_DE60_Convergence_20261026]]及[[OAP_Tilt_DE60_TASK_STATE]]。
