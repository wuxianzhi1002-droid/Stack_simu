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

# TASK_OAP_TILT_DE60_20261026_01：将差分进化上限改为60代并检查收敛

## 目标与范围

针对`TASK_OAP_TILT_DEFAULT_20261026_01`中两个M0反演均达到40代上限的情况，保持GH5观测、M0、候选策略、七参数边界、目标函数、局部拟合、初始群体规则与两个搜索seed不变，只把DE最大代数由40改为60，以验证是否达到优化器的停止条件。不得以先前解/候选作为初值；不重新生成全谱、不改科学门槛、不扩大到新seed或更高代数。

## 当前状态

**已完成验证；结果为两seed在60代仍未收敛。** 两个DE均以`success=false`、`nit=60`退出，末代收敛指标为2.01297e-8和1.86372e-8，均高于`tol=1e-8`。最佳全局MSE较40代下降，但局部最佳RMSE基本不变且局部拟合成功；这不改变全局DE未收敛结论。

## 已完成

- 创建独立v3运行包和结果目录，保留v2。M0前向/局部模型相关文件与v2哈希相同；新包只将DE上限设为60并更新运行标识/入口。
- 复用v2原始GH5 observation与known-only输入，SHA分别为`13a7e3aba3f78ff6e6f28b4d01601a74778930ab5d2081698289a4c7598c55e0`和`1722b48397f22a5941a6f73de3a018a6c444ee4c08ec7c5b943b2dfba33136c8`。输入清单位置改为v3 run，但来源数据和校准不变。
- GPU-cloud4090身份、RTX4090、持久盘UUID、包校验、输入哈希、GPU锁和进程状态确认后，单GPU串行完成两seed；墙钟约212.57秒、退出0。
- 两seed远端36文件SHA全部回收匹配；200–600nm五ROI输出有限，residual闭合及summary-RMSE复核通过。

## 未完成/未通过

- DE全局停止条件：两seed均未通过，达到60代上限。
- 本任务不重跑其它物理资格；原全谱holdout/场采样/窗口资格状态仍按v2报告记录，不因本次反演而改变。
- 是否继续提高代数或改变全局搜索方案：未授权，本状态页不自动续跑。

## 关键文件与可复现信息

- 结果报告：[[04_Experiments/OAP_Tilt_DE60_Convergence_20261026]]
- 原任务状态/输入生成报告：[[OAP_Tilt_Default_TASK_STATE]]、`wiki/04_Experiments/OAP_Tilt_Default_Fullband_Inverse_20261026.md`
- 代码：`work/02_analysis_code/oap_tilt_default_20261026_v3/`，冻结manifest与哈希见`package_manifest.json`和`package.sha256`。
- 结果/日志：`work/04_results_and_datasets/oap_tilt_default_20261026_v3/run_20261026_01/`；核心文件、哈希、环境、退出状态见`delivery_manifest.json`。
- 只读审计脚本：`work/02_analysis_code/oap_tilt_de60_audit_20261026_v1/`至`v3/`。
- 资源：单卡RTX4090；软预算3300秒、硬限3500秒；实际墙钟212.57秒；无额外块。

## 验证等级和结论边界

远端过程成功执行、结果完整性/数组闭合通过；数值优化器的DE停止条件未通过。该运行只评估当前近似M0下的两个固定seed，不证明全局唯一、真实系统精度或实验准确度。
