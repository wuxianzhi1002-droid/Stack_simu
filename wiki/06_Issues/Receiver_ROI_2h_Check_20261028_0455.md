---
type: issue
status: reviewed
created: 2026-10-28
updated: 2026-10-28
tags: [receiver, heartbeat, quota, partial-delivery]
---

# 接收端任务两小时检查：04:55

task_id=`TASK_RECEIVER_ROI_INTEGRATION_20261027_01`；heartbeat=`automation-2`；触发时间2026-10-28 04:55:15 +08，云端实际检查04:57:54 +08。

## 实际状态与处理

- 指定Executor `01a169a0-5a23-78b1-8f42-4a0560789ec4`，turn `01a17da8-5f48-7853-a302-8df589c5f651` 已failed，状态systemError；快照cursor `9211d39a-a472-4123-bb38-e7390494d2cc:35`。工具返回真实错误：`You’ve hit your usage limit ... try again at 2:56 AM.` 此时间文字没有时区，不据此断言目前额度已恢复或仍不足。
- 按本次heartbeat“确认额度限制后结束主动重试，等下一次2小时检查”的要求，本轮续行消息数0、新计算启动数0、重置/购买/换账户/换模型数0。不另开执行者。下次先核当前额度、进程与断点再决定单次续行；不因本次可用的Research额度代替Executor绕过限制。
- 云主机machine-id `0e62539d025cd1a765069ab2265665d0`、GPU UUID `GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`、数据盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d` 与记录一致。盘余4.1GB、占78%；GPU 0MiB/0%，精确PID697755不存在，无计算进程或共享锁持有者。进程搜索唯一匹配为本次只读检查自身，未误当科研运行。
- block_30已正常exit0：2026-10-28 02:23:06.579至03:18:32.738 +08，约3326.16秒；stderr为空。A_D47的continuation为complete，644/644节点（199.000–600.875nm，输出支持区间200–600nm）。这是A*一个case完成，不是原任务全部完成。
- 已回收block_30原始回执及最终NPZ、report、continuation，保存到独立block_30目录；不覆盖本地block_29的385节点旧continuation。远端原始数据不改、不删，未启动后续B0/A_Yp或反演。

## 已有结果及资格边界

`spectrum_report.json` 声明五ROI各20001点，8个holdout最大绝对反射率误差 `3.905490342903661e-6`，小于原门槛`2e-5`；样品/参考分别过冻结Detector后求比。此次核对了报告、真实退出、SHA及continuation身份；没有执行新的光学模型或拟合。

最终NPZ已下载并与远端及continuation记录的SHA一致，但本次没有逐数组读取最终NPZ、检查全部644节点/holdout数组及残差闭合，不能将本次文件完整性核对称为独立完整L3审计。后续Executor需补最终数组与全部缓存的审计/回收，再继续B0、A_Yp全谱和P4双seed；M_R需独立标定依据或如实说明未实现原因。旧总报告仍是v4/v4r1历史失败快照，不能作为当前进度。

## 本地证据

- 冻结源码/复现说明：`work/02_analysis_code/receiver_roi_integration_20261028_accel_v4/`。manifest SHA256 `84d77c498b11146f37a2f49a9a90cdbec01aa825cb7b757943c3be381692b276`，与远端相同。
- 回执：`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/runs/run_20261027_01/block_30/`（launcher起止/exit、stdout/stderr、identity、environment、package检查）。
- 本次回收光谱：上述目录的`recovered_spectrum_A_D47/`。
- `full_spectrum.npz` SHA256：`89a3a05e7fcdb35b79254113b0f8bcd149436d7cfec32912526d1d4736261d8c`。
- `spectrum_report.json` SHA256：`0b5b1de308813d521316bfce9ddb1fd8c54a7ae2636a4b93e2ccdc62d5bad9e0`。
- `continuation.json` SHA256：`c498f2436542b1bc9b82e75d5980dcebcac1425385aafb456eaa1386c544df99`。
- 原117节点导入索引：`work/04_results_and_datasets/receiver_roi_integration_20261028_accel_v4/cache_import/accel_cache_import_index.json`，SHA `bbc5712aef59fe040542a1d446a4cc967f80cefc726f1f4293520611c641dd59`；最终报告仍绑定该索引与相同selection/native/config哈希。

原采样、物理、精度和科学矩阵未更改。任务尚未完成，不暂停automation-2，不创建新预约。
