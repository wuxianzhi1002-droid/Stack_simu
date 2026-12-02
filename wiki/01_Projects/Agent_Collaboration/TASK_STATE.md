---
type: project
status: reviewed
created: 2026-10-24
updated: 2026-10-24
tags: [dual-agent, task-state]
---

# 双持久 Agent 协作系统实施状态

## 当前目标、范围与完成条件

按用户上传的实施任务，建立两个继承同一主对话已完成节点的持久会话 `STACK | Research` 和 `STACK | Executor`，提供本地 Python App Server 调度器，完成模拟测试、真实只读任务—执行报告—独立审查闭环及桌面项目可见性检查。

授权范围：只新增 `work/06_environment/codex_dual_agent/` 下系统代码、配置、测试与对应 wiki 记录；不修改 TMM、ML、光谱网页或原始研究数据。用户明确云服务器已关闭，本轮不连接、不启动远程主机，不做科研仿真。

## 当前阶段与状态

- 核心已交付（2026-10-24 06:10核对）；完整无人值守桌面集成暂停待用户选择。30项模拟测试通过；真实TASK_0001只读闭环和Research独立审查accepted；20项最终回读通过。不能把核心验收说成所有部署要求通过。本文是恢复线索，不是实时进程证明。
- 主线程：`01a09581-825a-7742-bd5a-4677c820d920`，环境变量身份与桌面 list_threads 同时确认，标题 `Astra-整体系统设计`。
- 共同 fork 节点：`01a1697a-817d-7601-acfa-5b56b2b071cd`，App Server 确认 completed；两次均从原主线程直接 fork，完整父历史前缀核对通过，不继承本轮未完成 turn。
- Research：`01a169a0-33d7-76f2-92bc-8b0b8b22c591`，`gpt-6.1-sol/high`。
- Executor：`01a169a0-5a23-78b1-8f42-4a0560789ec4`，`gpt-6-luna/medium`。
- 两者经官方 project/list、thread/metadata/update 关联，再经原生 navigate_to_codex_page 登记；原生 list_threads 已确认都位于同一个 STACK_simu 桌面项目，证据 `work/06_environment/codex_dual_agent/evidence/desktop_visibility.json`。
- 06:00检查已于约06:05触发并继续收尾，自动化 `06-00-agent` 已设PAUSED，不再周期运行。

## 已检查事实与技术决定

- 本机 Windows，Python 3.12.4；PATH 的 Codex 0.153.4 模型目录较旧，保留 probe_01 证据。
- 桌面附带 Codex `0.163.0-alpha.10.2` 的 model/list 列出 gpt-6.1-sol / gpt-6-astra / gpt-6-luna，high/medium 均支持；Sol已实际生成任务及审查尝试，Luna已实际执行只读核对并返回报告。Astra未进行本轮推理测试。
- 使用官方 stdio JSON-RPC 与 lastTurnId，不编辑内部数据库或会话文件；两个分支必须都来自同一父 ID/完成节点。
- Research 默认只读。调度器写正式 Markdown 交接记录。Executor 首轮同为只读；未来代码修改需新任务明确授权路径。
- 不自动批准权限；请求审批则暂停。独立 App Server 无法声称拥有桌面跨进程原子锁，须独占人工交接与历史指纹检测；如果发现人工消息或 busy 则停止派发。

## 科研主线继承

权威入口：`wiki/01_Projects/TASK_STATE_TEMPLATE.md`，以本地实际文件再核对，不重做大仿真。

- 目标：EQ99X→真实 OAP 反射→RF/样品腔→接收/光谱仪→Python 全谱及腔长、倾角、四膜厚解算。
- 正式网页基线：`work/02_analysis_code/optical_spectrum_web_cloud_oap_20261021_v3/`，1.6mm/512²、GH5 主谱。
- 最新准直诊断：`work/04_results_and_datasets/oap_incident_collimation_20261023_v4/`，已保存 delivery_manifest.json 和 readback_01；不是新的全谱或反演，未合入网页。
- `wiki/04_Experiments/OAP_Incident_Collimation_20261023.md` 明示：窗口、远翼、原生采样及有限源资格仍有未通过项；不能把工程近似当作实测精度或唯一性认证。
- 云主机当前关机来自用户本轮声明，本轮不远程刷新 GPU/PID；已有历史退出和完整回收记录不等于当前运行状态。
- 需后续另行授权并量化的工作：窗口/原生采样/离轴源与全谱误差、近似反演失配及实验误差预算。本系统实施不自动执行这些科研任务。

## 关键路径、输入、输出与日志

- 用户任务来源：`C:/Users/wuxianzhi/.codex/attachments/a3e724b8-38aa-494f-9831-dac7e5690796/已粘贴的文本.txt`。
- 系统代码与配置：`work/06_environment/codex_dual_agent/`，config.json。
- 环境证据：同目录 `evidence/probe_01/` 和 `evidence/probe_desktop_01/`。
- 协议：同目录 `protocol_0_153_4/` 与 `protocol_0_163_0/`，由对应官方 CLI 生成，不是手工协议猜测。
- 正式任务、执行报告、审查：本目录后续新增，不覆盖旧编号。
- 已交付：本目录TASK_0001.md、REPORT_0001.md、REVIEW_0001.md、DELIVERY_20261024.md；代码同目录REPRODUCTION.md、evidence/acceptance.json、evidence/desktop_visibility.json、runtime/state.json、versions/及delivery_manifest.json。

## 阻塞、失败经验与禁止重复操作

- 不使用旧 CLI 模型目录替换用户指定模型；先验证桌面二进制。
- 不将跨进程 thread/read 的 notLoaded 当作桌面空闲证明；独占交接后仍检查历史变化。
- 实测桌面激活分支后持有 active writer，独立 App Server resume 返回拒绝；不可绕过或强抢，不可宣称支持桌面与独立调度器同时接管。`native_handoff.py` 用已授权的原生 send_message_to_thread 作为受支持替代，并用真实委托标识和官方历史回读收取结果；该替代需要运行中的 Codex 工具会话，不是无人值守系统服务。
- 独立 reader 曾把尚未结束的跨进程 turn 显示为 interrupted；桌面后续历史显示原只读 turn completed。恢复时以实际 completed 回执核对，不凭一次跨进程状态判断重启。
- 初次原生审查（turn `01a169ad-e420-7390-b29d-aac358a94c2e`）虽 completed，但返回的是旧任务对象而非 REVIEW 字段，已拒收；06:06启动一次格式修正请求，marker与回执保存在 `runtime/review_native_request_R1.json`，不重复发同一请求。
- 格式修正turn `01a16acd-758c-7cf2-97d6-38ac812363b5`已completed，返回REVIEW并accepted；无新增文件读取或命令。最后由调度器核验四输入未变、只消费缓存回执生成正式报告，无新模型派发。报告日志字段仅作明确路径格式转换，原始回复和转换记录保留。
- 初次累计token预算误计及Windows短时文件占用已修复，失败、日志、实际用过的源码版本保留；日志轮询改为最新turn/5秒，历史大日志保留不清理。
- RPC 写操作结果未知时先核对已存 turn/marker/回执，不自动重发。
- 不批量删除、不清理研究目录、不热改运行中代码、不恢复或覆盖已有用户改动。

## 验证等级与未完成

已完成环境/接口检查、同节点双fork、独立持久继续、模型实际请求、桌面项目可见性、30项模拟测试、真实TASK/REPORT/REVIEW及20项最终回读。原父完成turn与名称、四输入、旧交付清单覆盖的科研源码/结果和原光学模型哈希保护核对通过。只支持基础设施L1/L2，未新增科学L3/L4。完全无人值守与桌面同时控制仍受writer锁限制；真实写入科研代码、远程计算与原生接力统一预算遥测尚未验收。

## 下一项具体操作

现有两个会话可直接打开使用。继续新的科研任务前由用户明确目标和授权；从Research最新完成的人类目标显式导入新task_id。若要继续完全无人值守集成，先由用户选择独立App Server独占或原生Codex工具会话驱动，不能重启桌面、启用远控或抢占writer。不得重发已完成TASK_0001、重建分支、启动原科研任务或连接关机云主机。


## 2026-11-02 contextCompaction 串线修复状态

- 状态：协作系统最小修复完成；Echelle科研续跑尚未由本轮派发。
- 用户确认事实沿用既有审查：Research新任务已进入正确Executor并执行v43；contextCompaction后回答了旧P1问题。本轮不重查该路由事实。
- v43只读结果：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/continuation.json` 指明P2下一步为完整纤芯原生Huygens与9 μm像元面积积分；result记录脚本结束、15条审计和色散、200/400/600nm，但资格未通过。退出码未持久化，故OS退出状态未知；当前匹配计算进程未发现。
- 新Executor `01a19a64-0bd6-7472-a729-713d98ce8b5d` 由官方新建线程接口产生，不fork；原Research与旧Executor保持不变。任务专用绑定及v43回执见`work/06_environment/codex_dual_agent/runtime/bindings/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.json`。该绑定校验的Echelle状态SHA需与文件当前内容一致；更新该状态时应同步重绑。
- 协调器与原生接力现共用任务操作状态和身份信封；完整项目任务ID接受严格格式校验；拒绝答复保留为invalid_output。App Server支持的contextCompaction事件在本地协调器turn中监听，并在恢复/读回边界复核身份、任务状态及逐文件任务包哈希。直接从桌面应用私自发送的消息无法由本地协调器拦截，须走prepare-task→指定Executor发送→精确request_id collect。
- 验证：`python work/06_environment/codex_dual_agent/task_identity_acceptance.py`，39/39离线模拟通过；不构成实时模型语义或科学验证。
- 下一操作：协作修复交付Research后，另行恢复Echelle P2接力；不得在本系统修复回合暗中启动科研作业。

- Research交付回执：官方 send_message_to_thread 返回原Research thread `01a169a0-33d7-76f2-92bc-8b0b8b22c591`；read_thread回读新turn `01a19a6c-4fdb-7531-9a80-ccb965660abc` 当时inProgress且包含发送工具输出。绑定记录了回执；表示消息已交付，不表示Research审查已完成。
