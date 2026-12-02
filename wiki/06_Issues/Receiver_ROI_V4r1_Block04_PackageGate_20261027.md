---
type: issue
status: reviewed
created: 2026-10-27
updated: 2026-10-27
sources:
  - work/02_analysis_code/receiver_roi_integration_20261027_v4r1/
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v4r1/run_20261027_01/block_04/
tags: [receiver, ROI, GPU, failure]
---

# Receiver ROI v4r1 block_04 package gate failure

## 结论

在v4 block_03发现缺少`rotation`导入后，依据已批准的一次额外接口修复，建立独立v4r1，仅增加该导入并修改包版本/部署根路径。远端上传后最终校验通过：29项逐文件SHA/size、LF格式SHA清单和`bash -n`均通过。

block_04于2026-10-27 17:15:20 +08:00启动，约0.55秒后退出码1。`run_p1_p2.py`在`validate_package()`中仍要求manifest版本必须为`v4`，与v4r1清单身份不符，故在P1初始化前阻断。没有运行光学控制；无P1报告/continuation、P2进度或科学数组。该身份门控未随新包版本更新。

## 回收证据

- v4r1完整源码与配置：`work/02_analysis_code/receiver_roi_integration_20261027_v4r1/`。
- block_04原始回执：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4r1/run_20261027_01/block_04/remote_block/`；failure记录：同目录`output/failure.json`。
- 主机身份与盘仍与登记一致，退出后RTX4090为0 MiB/0%，没有本任务进程或共享锁持有者。
- block_03 v4失败继续保留于`work/04_results_and_datasets/receiver_roi_integration_20261027_v4/run_20261027_01/block_03/`。

## 资格与后续边界

本轮已用完4个预算块中的block_03、block_04，历史block_01/02及保守耗时继续计账；累计硬预算不重置。v4r1是本授权的唯一额外接口修复。本任务P1未通过，P2/全谱/反演未执行。保持v4/v4r1原样，不再创建版本或重提；任何后续修复需用户明确追加版本/预算授权。
