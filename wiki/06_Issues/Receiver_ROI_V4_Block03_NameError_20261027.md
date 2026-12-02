---
type: issue
status: reviewed
created: 2026-10-27
updated: 2026-10-27
sources:
  - work/02_analysis_code/receiver_roi_integration_20261027_v4/
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v4/run_20261027_01/block_03/
tags: [receiver, ROI, GPU, failure]
---

# Receiver ROI v4 block_03 P1入口失败

## 结论

2026-10-27 16:58（北京时间），冻结 v4 包通过远端逐文件 SHA 校验后启动 block_03。Python 入口约 30.3 秒后以退出码 1 结束，异常为 `NameError: name 'rotation' is not defined`。`rotation` 已在 `receiver_fourf.py` 定义，但 `run_p1_p2.py` 的导入列表遗漏该符号。这是入口代码缺陷，不是光学控制数值失败。

没有生成 `p1_control_report.json` 或 `p1_continuation.json`；P2 未启动。4090 随后为 0 MiB、0% 利用率，没有本任务进程或共享锁持有者。

## 保留的证据

- 冻结代码：`work/02_analysis_code/receiver_roi_integration_20261027_v4/`。远端包校验清单全部通过；本地 Python 7个文件的内存编译、四个 JSON 解析及包 manifest 哈希/大小检查通过。
- block：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4/run_20261027_01/block_03/remote_block/`，含原始 stderr/stdout、launcher 起止时间、退出码、身份、运行时版本和包校验输出。
- 失败记录：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4/run_20261027_01/block_03/output/failure.json`。
- 主机：machine-id `0e62539d025cd1a765069ab2265665d0`；RTX4090 UUID `GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`；持久盘 UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`。运行结束后GPU空闲，数据盘约4.5 GB可用。

## 当前边界

P1没有执行到物理控制的完成与判定；不能报告接收数值闭合、能量守恒、Detector闭合或P1通过。A/B锚点、全谱、M0/M_R反演均未执行。现有 v4 包与失败回执均保留，未热改或覆盖远端代码。继续前需由用户明确授权新的独立修复版本及相应重试；仅使用剩余预算，保留此前消耗。
