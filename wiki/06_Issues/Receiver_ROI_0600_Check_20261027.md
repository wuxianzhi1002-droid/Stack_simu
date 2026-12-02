---
type: issue
status: reviewed
created: 2026-10-27
updated: 2026-10-27
sources:
  - work/02_analysis_code/receiver_roi_integration_20261027_v2/receiver_package_manifest.json
  - work/02_analysis_code/receiver_roi_integration_20261027_v3/receiver_package_manifest.json
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v1/run_20261027_01/block_01/v3_attempt01_failure.json
  - work/04_results_and_datasets/receiver_roi_integration_20261027_v2/run_20261027_01/block_02/block_02_manifest.json
tags: [receiver, ROI, scheduled-check, execution-blocker]
---

# 接收端任务06:00检查回执

## 一句话结论

`TASK_RECEIVER_ROI_INTEGRATION_20261027_01` **未完成，暂停等待新增修复授权**：P1两次运行因配置和CuPy接口错误退出，未放行P2、全谱或反演。本次没有发现额度中断；不能使用额度恢复授权越过原v1-v3及接口修复上限。Research未发送新的续行请求、未启动计算或修改科研代码。

## 实际会话与云端状态

- 预约 `06-00-a-b` 于北京时间2026-10-27 06:00:23触发，绑定原任务及原Executor，不采用旧DE60完成状态。
- `STACK | Executor`（thread `01a169a0-5a23-78b1-8f42-4a0560789ec4`，host local）为idle；02:00检查恢复的turn `01a17966-b999-7981-a545-dc5eb42dee89` 已completed，error=null。最终回复明确接收端P1阻塞并等待修复授权，不是数值任务成功完成。
- 06:02:57通过当前 `GPU-cloud4090` 别名进行只读检查，严格校验既有主机公钥；machine-id `0e62539d025cd1a765069ab2265665d0`、GPU UUID `GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`、数据盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d` 与本任务记录一致。
- RTX4090显存0 MiB、利用率0%、compute-apps无条目；未查到本任务进程、共享锁持有者或tmux会话。数据盘可用4,785,565,696 B；未格式化、清理、上传或关闭实例。

## 实际失败和时间

| 执行 | 已核实错误 | 起止及状态 |
| --- | --- | --- |
| v3 / block_01 / P1 | 将接收配置用于完整前向模型，缺少`spatial`键；完整traceback指向`model.py`的配置读取 | 远端标记02:14:16.763750453→02:14:23.195332004，约6.43秒，退出码1 |
| v2 / block_02 / P1 | `receiver_fourf.py:40`将GPU标量放入嵌套列表再交给`xp.asarray`，触发禁止隐式转换NumPy的TypeError | 本地标记02:16:09.840623339→02:16:44.386212522，约34.55秒，退出码1 |

以上为启动器墙钟时间，不是GPU内核纯耗时。两次约40.98秒；另有约3秒的早期脚本行尾失败，现有预算账本保守估计约45秒，本轮不重置或减少记账。块/版本限制与14000秒时长限制独立，剩余时长不能自动授权新版本。早期校验清单和脚本CRLF问题已保留，不应描述为光学模型或数值场不稳定。

## 本地清单与固定输入审计

逐项读取清单的相对路径、SHA256和文件大小，只计算文件哈希，不导入科学模块、不执行仿真。

| 清单/证据 | 核对结果 |
| --- | --- |
| v2 `receiver_package_manifest.json` | 正确task_id；42个登记文件的当前本地SHA/大小全部匹配；清单SHA `08d086176a1696700f0d7a61e3b7b3e64b259e4569f4777691e7f5f98314f6c8` |
| v3 `receiver_package_manifest.json` | 正确task_id；36个登记文件的当前本地SHA/大小全部匹配；清单SHA `07b5a7cf2e7b1885ac3ac5a38cf665ba36c4dfc5c19998d10a880261cd31774f` |
| v2 `block_02_manifest.json` | SHA `07a5624cd2b9637ca86cdcf3dc6387eb681f661422c4ae41dfa5b61e0149007f`；其中8个回收文件SHA全部匹配，包含stderr、failure、起止、退出、身份、环境和包校验日志 |
| v3已回收 `v3_attempt01_failure.json` | SHA `fa992ed7f96b6c7c50697ce3f601edf1d9e4f7ffff5c778d6f262809a043c29e`，绑定正确task_id/P1并保存完整KeyError栈 |

06:03:52读取远端v2/v3的当前清单SHA，与上述本地值分别相同。这是**当前包一致性**，不是P1通过证明。

仪器输入 `instrument.json` SHA仍为 `854f9c2a1e10fc1ef9a1617a44a8c2a4f6ce347d7153eef35d55e392ee955e35`；`instrument.npz`为 `3c15ddce53251c5a36708729d3dce70f4364cbfae9b57457134d719e3329e635`；原生输入清单为 `10b52ca3c36ddbd26826b7b93afc1de3fc5c98d83e58bde2f9c47542bbc9d27b`。输入文件未变，不能据此声称新接收处理链已经完成ILS/Detector闭合。

已回收运行环境记录：Python3.11.17、NumPy1.26.4、SciPy1.17.1、CuPy13.6.0、FINUFFT/CUFINUFFT2.5.1；没有安装或升级环境。

## 未完成与交付缺口

1. 没有P1控制报告或完成continuation。本地结果只有P0及失败回执；远端两个run目录按JSON/NPZ/continuation名称筛查，仅各有`output/failure.json`，未查到新光谱NPZ或阶段完成记录。编译缓存不是科研结果。
2. A顺序与B五路同步尚无已验证比较，未完成独立接收标定、13锚点筛选或A*/B*/A_bad选择。
3. 新5×20001全谱为0份；M0/M_R双seed反演未执行。预定报告 `wiki/04_Experiments/Receiver_ROI_Integration_20261027.md` 不存在，当前问题页不能冒作最终实验报告。
4. v3的本地`block_01/prelaunch.json`仍记清单SHA `3d6531615458145dd680153e6c0e1feaa9afd095b67c8e6b7d7889bf6373401d`，不同于当前本地/远端清单值；前置记录与最终包的历史绑定尚未闭合。不得将当前一致性说成全部历史冻结记录一致，也不直接推断原文件被篡改。
5. v3起止、环境及包校验等原始文件仍在远端，部分未完整回收到本地block_01；本轮只读核实起止并记于上表，没有改写原回收目录。后续需补齐原始回收与清单，保留原错配记录。
6. 新代码索引已登记主要新增模块和失败状态；当前材料只能支持“实现尝试失败”，不能签L2执行成功、接收端L3或实物L4资格。

## 下一步建议与授权边界

建议由用户额外授权**一个独立v4接口修复版本和一次额外修复机会**，但仍保留原最多4块、累计14000秒、所有已耗时间及失败记录；本页不构成该授权。本轮不改任务书扩大范围。

获得授权后，先补齐历史清单/回收证据，统一检查`al_two_mirror_jones`及`rotation`、分支矩阵中同类GPU标量列表构造；后两处目前仅静态风险，不声称已实测失败。先做最小GPU接口单元检查，再执行完整P1；不得只绕过报错行就启动全谱，不改公式/ILS/GH/精度/反演初值隔离，不扩大噪声或网页范围。

## 预约关闭回执

06:04通过原生自动化工具将本次 `06-00-a-b` 设为PAUSED，并回读确认；未创建新预约。`02-00-a-b`仍为PAUSED，更新时间 `1793038138138` 未变，未重复发送02:00续行请求。当前无剩余已启用的这两项一次性检查；仿真任务本身仍为暂停待授权，而不是已完成。
