---
type: issue
status: reviewed
created: 2026-11-01
updated: 2026-11-01
tags: [executor, task-identity, context-recovery, echelle]
sources:
  - wiki/01_Projects/Multifiber_Echelle_Zemax_Dispatch_20261101.md
  - wiki/01_Projects/Multifiber_Echelle_Zemax_TASK_STATE.md
  - work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/config_p0.json
  - work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1/p0_api_probe.json
---

# Echelle任务执行中恢复到旧B1任务：确认与纠正

## 15:08 第二次复发与执行上下文更换

### 15:53 恢复后的实际交付完整性复核

隔离执行已连续推进至v30设计修复，不是单次派发后口头称恢复。v25完成200–600nm/1nm固定原生格式扫描，单OAP像质失败如实保留；v26已定位成像瓶颈；正式当前TASK_ID报告草稿存在。Research独立核v29 `p0_p1_stage_manifest.json`共194件本地代码/模型/结果，存在/字节/SHA全部匹配，报告快照SHA也匹配，清单SHA=`d5f9d5cdaf13955781f33c2cb7f47463e59b4706be0431b19ce3321b173a7373`。该阶段清单明确task_complete=false及谱仪资格未取得；不能把此完整性审计写成科学目标完成。隔离上下文已避免本次续行再次落入旧B1，但不声称桌面压缩的内部缺陷已修复。

纠正turn `01a195d5-ceb4-78c3-99a9-b12922e07d3e`完成v6原生单光栅6例测试后，在`contextCompaction`事件`01a195de-0338-76d1-a9fa-7be9ec0d85c6`后再次宣称当前仅做旧B1 P0，另写`b1_shared_image_zemax_20261101_p0_v2`，约14:54:52以旧任务完成结束。当前已核idle且无OpticStudio。没有观察到额度不足或调度排队证据；也不能从此断言桌面内部算法的完整根因。

入口防错没有失效为“接受错误配置”：它没有被用于这次旧任务动作，无法拦截助手在入口之外转读旧报告、另写旧任务结果和发最终答复。仅在同一历史聊天追加ID/提醒不足以解决此复发。旧B1复核及其索引保留，但其“本轮用户仅授权旧B1 P0”的描述与本轮Echelle授权不符，不作为当前科研验收。

用户再次要求检查并继续后，确认旧会话/进程均停止，改为当前Research任务内部的无历史Executor子代理`/root/echelle_executor_isolated`单一接续，不新建用户侧桌面聊天，不启动第二份运行。子代理已明确核正确TASK_ID和v6断点，将从新版本继续棱镜/材料与缩像验证。协调状态/索引由Research写，科研代码/模型/结果由单一子代理写；不第三次向旧聊天原样重发。

v6结果入口SHA与身份测试SHA一致，原生模型SHA已独立复算匹配。v7复制件仍指v6配置/输出，未运行且禁止直接运行覆盖v6；此问题已交接处理。科学全谱/分辨率/五路串扰尚未完成，不把上下文调整等同科研成功。

## 事实

- 当前应执行TASK_ID=`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`，REPORT_ID=`REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`；不是`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`。
- Research原派发会话`01a169a0-5a23-78b1-8f42-4a0560789ec4`的新turn `01a195cb-d0b0-70d3-85b0-078375e30978`在2026-11-01 14:28:44 +08开始，14:33:17结束，终态completed/error=null；这只表示会话回合结束，不是科研任务完成。
- 同一turn前段明确接收新TASK_ID，实际保存新任务v1代码与结果，并执行自有空系统API探针、原生表面目录和原厂样例只读审计。
- 随后可见`contextCompaction`事件 `01a195cf-6341-7291-bbe3-a17c8fbc4aa2`。紧接其后，首条可见执行说明改称“本轮严格限于旧B1 P0”，转读旧任务书/旧P0结果，最终以旧B1 P0已完成而结束。审查所见记录未有新的用户改派本任务到旧B1的证据。
- 用户贴出的最终回复与该新turn最后agentMessage完全对应，不是只看到了旧窗口或将历史最终回复误当当前。
- 2026-11-01 14:36–14:37 +08实查会话idle、新turn completed、未见OpticStudio进程。新任务v1已有6个代码/配置/说明文件、6个探针/审计/日志文件；未见完整光谱、原生正式模型或新任务交付manifest。

## 可核验断点

- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/config_p0.json`：实际task_id/report_id正确。SHA256 `51b1b1e8179514c066b9c0b5401251453ee79185b3dbd3b2a596c1b10418a6d7`。
- `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1/p0_api_probe.json`：task/report均为新任务，probe_passed=true、许可证PremiumEdition、自己创建/关闭实例均true；探针后有短暂PID5364，随后已退出，无强杀。SHA256 `5e301c007c358242e7a42f7bdbceede52fc3e9ca8bb862481c9bba4bcf186155`。
- `work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/run_native_grating_p0.py`：14:32:38保存；审查时未见其输出，不能当追迹已经成功。SHA256 `1a1524a175415a82d8fb21cdf3ee06db4c45162d2dc1f0dd2c1219abee3e2097`。
- 表面/样例审计文件同一v1结果目录下`p0_native_surface_catalog.json`与`p0_native_sample_audit.json`，不重跑已存在且可验证的正确检查。

## 判断与边界

确认是**执行任务身份串线及错误停止**，不是用户改了科研目标，也不是已经发现光学方案无法达到0.02 nm。最直接可见分界发生在上下文压缩之后，符合旧任务恢复覆盖新任务的表现；这不是对桌面软件内部压缩算法缺陷的完整根因证明。

Research原派发已指定准确任务号并核新turn接收，但仅接收回读不足以防止后续恢复串线；此前状态页仍显示运行中，现必须纠正为实际中断。不能声称已建立全局监控或软件自动拦截。

## 本次措施

1. 保留旧B1报告、新任务v1代码和所有失败，不删除或覆盖，不重做旧B1 P0。
2. 新建任务专用恢复入口`wiki/01_Projects/Multifiber_Echelle_Zemax_EXECUTION_ANCHOR.md`，恢复后先读该入口及唯一状态/任务书；将历史项目入口与本轮执行任务区分。
3. 在任务书中加入恢复/阶段切换/最终回复前身份复核；运行入口增加配置/continuation/task-report/结果根目录硬校验及正确/错误ID的无追迹测试，要求Executor独立新版本实现。**本措施当前只是已派发要求，实现和测试证据出现前不称已生效。**
4. 仅在确认会话已停止、无现存OpticStudio计算后，向同一Executor发一次精准纠正续行请求；沿新任务v1实际断点继续，不重复启动第二会话或运行副本。
5. 新续行turn、确认消息和实际下一步回读另记本问题页/派发回执。数值结果仍由原任务书全条件验收，不把纠正交接当科研完成。

## 纠正接收

14:39单次纠正后，新turn `01a195d5-ceb4-78c3-99a9-b12922e07d3e` active/inProgress；首条明确本TASK_ID/REPORT_ID并否认旧B1是当前任务。已实际读恢复入口/精确状态/任务书/问题审计及v1配置/许可输出，不只口头收到。此时硬校验测试尚未交付，科学目标仍未验证；不能承诺串线绝不会再出现。

## 14:40入口校验实测补充

Executor已新增独立v2的`task_identity.py`、`test_task_identity_guard.py`及带校验的原生光栅入口。Research直接读回`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v2/p0_task_identity_guard_test.json`：14:40:48 +08的两例均pass，正确Echelle配置返回0，旧B1配置返回2并明确task_id mismatch，没有生成光栅科学输出；all_pass=true。两例为无追迹测试，不是Zemax光谱通过。

测试登记入口SHA=`821d1b463746d953a5708635eb3bf05bac1f381bdb215162b82e99fb6e2e5b51`、配置SHA=`5629409adff83952f66f6fdc4449ebf9c82fbb7cc3566cdf61a748d946733f3a`。错误例同时使用不同路径，故只支持该组合错误被拦截，尚非报告号/continuation/所有路径分支的完整单因素覆盖。入口校验不能自动识别助手纯文本回复串线，因此恢复/最终答复的任务身份核对仍须保留。

紧随其后的文件SHA核对发现：当前v2入口已为`a09444176a8e6125442c3c33c035611d598d4c7b87202938943ee1be45c5163e`，与14:40:48测试登记值不同；配置SHA匹配。静态行序仍显示validate_identity在connect之前，但**旧2/2测试仅适用于其登记入口版本，不直接授予变化后入口执行验证**。Research已发送针对该新差异的一条补充核验消息，要求保存原测试，在下一原生追迹前对实际冻结入口重做正/负例并另存带SHA结果；不是重复重启科学任务。
