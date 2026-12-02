---
type: issue
status: draft
created: 2026-10-21
updated: 2026-10-21
tags: [scheduling, NA, execution-not-started, cause-unresolved]
---

# 独立NA验证06:15启动未落实：本地证据与责任边界

## 一句话结论

用户明确授权一次性06:15开始独立模块；此前只完成创建预约，未形成可核验的模块执行/结果。本轮只读检查证实当前本地数据库没有06-15-na条目，也没有对应automation_runs，原目录亦不存在；条目消失原因未知，不归因于关机/网络/用户删除或COUNT规则错误。没有补建定时或擅自启动新GPU任务。

## 已确认事实

- 原创建调用exec-6365d36a-1a43-4557-a393-c392a797e76b在2026-10-20T17:41:44.658Z开始，17:41:44.744Z返回success=true，即北京时间10月21日01:41:44；不是已经存在6:15计算进程的证明。
- 日志位于`C:/Users/wuxianzhi/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/Codex/Logs/2026/10/20/codex-desktop-bb0fb676-6aef-4597-ac66-c04b60aac8d0-21784-t0-i1-022158-2.log`第12560/12563行。普通Local/Codex/Logs同名文件是0字节，实际MSIX日志在上述LocalCache路径，不据空文件声称无日志。
- 创建后原automation.toml确实读回过：heartbeat、ACTIVE、目标当前线程、FREQ=DAILY/BYHOUR6/BYMINUTE15/COUNT1。该历史读回不等于计划触发成功，也没有当时next_run_at的实际验算。
- 当前`C:/Users/wuxianzhi/.codex/automations/06-15-na/`不存在。`C:/Users/wuxianzhi/.codex/sqlite/codex-dev.db`以SQLite mode=ro查询automations该ID和automation_runs该ID均0行。计划卡view返回“Rendered”不能取代数据库/执行记录，不据此报告任务仍存在或已运行。
- 当前线程最近记录中无06:15 NA heartbeat执行turn，项目分析代码/结果目录未发现对应独立NA模块产物。另一OAP06:15任务属于别的分支，不用其产物冒认本任务已执行。
- 没有找到明确的删除动作或调度错误日志，因此只能报告“未落实，条目当前缺失且无执行记录”，不能宣称已查清软件根因。

## 只读复核方式

Python标准库sqlite3，以URI `file:C:/Users/wuxianzhi/.codex/sqlite/codex-dev.db?mode=ro`并`uri=True`连接；未修改数据库：

```sql
SELECT id,name,status,next_run_at,last_run_at,rrule,created_at,updated_at,
       kind,target_thread_id,next_run_nominal_at
FROM automations WHERE id='06-15-na' OR name LIKE '%NA%';

SELECT thread_id,automation_id,status,inbox_title,inbox_summary,
       created_at,updated_at,archived_reason
FROM automation_runs WHERE automation_id='06-15-na';
```

日志对原创建/查看callId作固定标识检索，不全量导出其他会话或认证数据。原SQL/检索无持久环境或科学模型更改。

## 结论与未验证事项

代理没有把预约持久存在、下一次触发时间、实际启动与产物串成验证闭环；“6:15开始”未落实不能以“创建预约成功”交代。当前具体软件原因仍待查，不用一般OpenAI调度条件反推用户操作。官方说明本地任务需要机器和应用可用，但这不是本次故障已证明的原因：[官方说明](https://learn.chatgpt.com/docs/automations?surface=app)。

后续补做仍须独立模块、不并入主系统、不影响已有GPU任务、单GPU/1h/原精度和门槛，不能通过重复创建未知状态的计划掩盖问题。未将本次用户批评自动解释为修改应用配置或创建新调度的授权。
