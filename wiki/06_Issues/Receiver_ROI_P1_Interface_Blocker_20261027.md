---
type: issue
status: draft
created: 2026-10-27
updated: 2026-10-27
sources:
  - wiki/01_Projects/TASK_RECEIVER_ROI_INTEGRATION_20261027_01.md
  - wiki/01_Projects/Receiver_ROI_Integration_TASK_STATE.md
  - work/02_analysis_code/receiver_roi_integration_20261027_v1/
  - work/02_analysis_code/receiver_roi_integration_20261027_v2/
  - work/02_analysis_code/receiver_roi_integration_20261027_v3/
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v1/run_20261027_01/block_01/
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v2/run_20261027_01/block_02/
tags: [receiver, P1, execution-blocker]
---

# Receiver ROI P1接口阻塞（2026-10-27）

## 结论

`TASK_RECEIVER_ROI_INTEGRATION_20261027_01` 尚未通过P1，实现控制没有放行P2；没有完整光谱或反演结果。按任务书“超过两次接口修复仍未通过应记录阻塞”的限制，当前停止自动重试。未修改正式网页、旧模型、ILS、GH5或旧数据。

## 实际失败记录

| 尝试 | 结果 | 证据 |
|---|---|---|
| v3首次上传校验 | Windows CRLF使Linux sha256sum把回车当文件名；无计算 | v3本地清单改LF后逐文件通过 |
| v3首次启动 | Bash `set -o pipefail` 因入口CRLF退出；无科研进程 | `block_01/failed_launcher_attempt01.sh`；退出前未生成计算输出 |
| v3 P1 | `KeyError: 'spatial'`：把receiver_config误当完整冻结forward config | `v3_attempt01_failure.json`及stderr；退出码1，6.43秒 |
| v2 P1 | `TypeError`：`al_two_mirror_jones`把CuPy scalar list交给`xp.asarray`隐式转NumPy | `block_02/failure.json`和`console.stderr`；退出码1，34.55秒 |

v2已把forward config与receiver config分开读取，说明前一KeyError修复有效。CuPy接口错误尚未修复；依据既定修复上限不在本任务中再创建或启动新版本。

## 云端最后状态

同一RTX4090和持久盘身份核验通过；最后检查GPU占用0 MiB、无Python计算进程、共享锁可取得。v2包SHA逐文件通过。科学执行共计约45秒，低于块限，但任务规定的接口修复次数与v1-v3版本数已到上限；额度尚未耗尽。

## 尚缺

P1四项实现控制未完成核验，P2独立空间标定/13案例未运行；未选择A*/B*/A_bad；未生成新5×20001全谱，未做M0/M_R双seed盲反演；无工程/科学资格结论。

## 继续条件

需用户明确允许超出原任务版本/修复上限，或给出新的任务版本范围。续行时仍须先修复CuPy矩阵构造、更新代码索引与新包哈希，在独立版本中从P1重做完整控制；本页保留失败记录。
