---
type: issue
status: reviewed
created: 2026-10-28
updated: 2026-10-28
tags: [receiver, heartbeat, recovery]
---

# 接收端两小时检查：06:59额度恢复后续行

task_id=`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`；heartbeat=`automation-2`。触发2026-10-28 06:59:17 +08；云端检查时间07:00:10 +08，本机同时约06:59:40 +08，保留两端时间差，不当作执行先后矛盾。

## 当前事实

- 新鲜额度查询：`ordinaryUsageAllowed=true`，5小时已用10%、周额度已用60%，`rateLimitReachedType=null`。仅只读查询，没有兑换重置、购买、换账户或模型。上次Executor usage-limit错误是旧turn终态，不能以旧错误认定额度仍不足。
- 指定Executor thread `01a169a0-5a23-78b1-8f42-4a0560789ec4` 查询仍为旧turn `01a17da8-5f48-7853-a302-8df589c5f651` failed/systemError，cursor `9211d39a-a472-4123-bb38-e7390494d2cc:35`；未在运行。
- 使用GPU技能规定的GPU-cloud4090别名、严格已知主机检查。machine-id `0e62539d025cd1a765069ab2265665d0`、GPU UUID `GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`、持久盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`符合记录。盘余4.1GB，GPU0MiB/0%，旧PID697755无进程、无run_stage34/launcher进程及共享锁持有者；实际目录仅block_29/30及A_D47，没有新块/其他case。
- block_30仍为exit0、03:18:32 +08完成；远端A_D47最终NPZ/report/continuation SHA与04:55回收件一致。v4 manifest及117节点缓存导入索引的本地SHA与记录一致；未改源码或科学参数，未执行新计算。

## 一次续行与去重回执

满足“已停止、当前额度允许、任务未完成、云端断点已核实”后，本次向原Executor发送**一次**绑定task_id的续行请求，工具成功返回相同threadId；没有新线程/子代理、模型覆盖或Research自行启动GPU。

请求指明准确状态/任务书/加速页及04:55证据页，冻结包`v4r18_accel_v4`与远端准确root/run、A_D47已完成的真实终态/哈希、本地`block_30/recovered_spectrum_A_D47/`位置和尚缺完整数组/缓存审计。先补审计/回收，再做B0/A_Yp全谱/holdout、M0/M_R双seed或有依据的M_R未实现说明；不重算A_D47/P1/P2，不减少采样或放宽门槛。要求后续写明实际本地交付，不把局部加速基准当任务全部完成。

立即回读新turn `01a17f97-9707-70c3-a441-94a7587e577f` 为active/inProgress、error=null，cursor `9211d39a-a472-4123-bb38-e7390494d2cc:36`。这是Executor已恢复的证据，**不是后续GPU作业已启动、B0/A_Yp或P4完成的证据**。不再重复发续行；若再次遇额度错误按下一次2小时检查处理。

## 证据与后续

沿用[04:55检查](Receiver_ROI_2h_Check_20261028_0455.md)中的最终三文件和代码/索引哈希。当前未新增科学代码或产物，仅记录额度/远端只读检查与实际续行回执。原完整任务仍未完成，不暂停automation-2，不创建新预约；后续由已恢复的同一Executor统一操作。
