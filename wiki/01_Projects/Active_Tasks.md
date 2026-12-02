---
type: project
status: reviewed
created: 2026-10-23
updated: 2026-11-18
tags:
  - task-state
  - project-index
---

# Active Tasks

## 用途

本页只指向当前需要跨会话恢复的长期任务，不保存完整运行日志。每个长期任务在对应项目目录维护独立 `TASK_STATE.md`。

## 当前活跃任务

| 任务 | 状态文件 | 状态 | 最后更新 | 下一步 |
| --- | --- | --- | --- | --- |
| 接收端A顺序测量/B五路同步整合与确定性反演 | [状态](Receiver_ROI_Integration_TASK_STATE.md) | P4 v5正式结果已交付；独立P6六组1000代收敛跟进已完成；整体科学资格仍不完整 | 2026-10-28 | M_R需独立全带空间标定；P4与P6分开保存，不将M0收敛等同实验认证 |
| 真实光路输入、宽带光谱生成与腔长/薄膜联合反演 | [当前状态](TASK_STATE_TEMPLATE.md) | 进行中；入腔准直诊断已完成，整体数值资格未通过 | 2026-10-23 | 依据已保存结果整理采样/窗口/源积分/离轴传输补验清单；新计算与网页改动待后续指令 |
| 双持久Agent协作系统 | [状态与限制](Agent_Collaboration/TASK_STATE.md) | 核心已交付；桌面与独立调度器同时接管未完成，暂停待选择 | 2026-10-24 | 两个会话可用；若继续无人值守集成，先明确独占调度或原生工具驱动，不抢占writer |

## 已完成但仍有后续验证的阶段

| 任务 | 状态页 | 交付边界 |
|---|---|---|
| 接收端A/B整合的P4 M0首轮及P6收敛跟进 | [状态](Receiver_ROI_Integration_TASK_STATE.md)；[报告](../04_Experiments/Receiver_ROI_Integration_20261027.md) | P4 v5三case×双seed：DE 0/6在60代内收敛；独立P6六组在1000代上限下均满足停止条件。M_R因无全带空间校准输入而未支持；不是整体工程实验认证。 |


## 已冻结归档（不自动恢复）

| 任务 | 归档入口 / 状态 | 冻结日期 | 结论与恢复条件 |
|---|---|---|---|
| 五光纤阶梯光栅双臂参考模型 / TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 | [冻结报告](Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118.md)；[状态](Optiland_MAROONX_Unsliced_Reference_20261116/TASK_STATE.md) | 2026-11-18 | 本轮方法冻结；有限几何/红端局部L2已审，0.04nm未达标、仪器未资格化。仅在用户明确授权新版本后恢复设计，不自动执行历史待办。 |

## 使用规则

- 新增长期任务时，参照 `TASK_STATE_TEMPLATE.md` 的章节结构，在对应项目目录新建独立 `TASK_STATE.md` 并在此登记；不要复制当前主线的已完成事实或运行回执作为其他任务状态。
- 任务暂停或完成后更新状态并移出当前活跃表，但保留原状态文件。
- 本页不替代实际结果、日志或代码文件。
- 当前主线按用户要求直接填写原`TASK_STATE_TEMPLATE.md`并保留文件名；它现在是实际状态记录，不再是空白模板。其他长期任务另建独立`TASK_STATE.md`，勿覆盖本主线。
