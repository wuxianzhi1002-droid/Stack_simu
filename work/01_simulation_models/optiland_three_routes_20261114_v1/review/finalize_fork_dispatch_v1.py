from pathlib import Path
import json,hashlib
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';O=T/'review';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114';reg=json.loads((D/'thread_registry_v3.json').read_text(encoding='utf8'));snap=json.loads((D/'routes_initial_live_snapshot_v1.json').read_text(encoding='utf8'));snap=json.loads(next(x['text'] for x in snap['content'] if x.get('type')=='text'));polls={p['thread']['id']:p for p in snap['polls']};checks=[]
for route in 'ABC':
 tid=reg['route_threads'][route];rec=json.loads((D/f'fork_{route}_tool_receipt_v1.json').read_text());res=json.loads(next(x['text'] for x in rec['content'] if x.get('type')=='text'));msg=json.loads((D/f'route_{route}_dispatch_receipt_v1.json').read_text());assert res['sourceThreadId']==reg['mother_thread_id'] and res['threadId']==tid and msg['tool_acknowledgement']['threadId']==tid;assert 'COMMON_CONTRACT' in msg['prompt'] and f'ROUTE_{route}' in msg['prompt'] and 'BASELINE_HANDOFF_REVIEW' in msg['prompt'];p=polls[tid];assert p['thread']['status']['type']=='active' and p['latestTurn']['status']=='inProgress'
 reg['route_states'][route].update({'state':'active_prompt_acknowledged','wait_cursor':p['cursor'],'active_turn_id':p['latestTurn']['id'],'actual_sent_prompt_sha256':hashlib.sha256(msg['prompt'].encode('utf8')).hexdigest(),'dispatch_receipt':f'route_{route}_dispatch_receipt_v1.json'})
 checks.append({'route':route,'thread_id':tid,'forked_from_correct_mother':True,'prompt_acknowledged':True,'observed_active_turn':p['latestTurn']['id']})
reg['next_action']='wait_threads for recorded A/B/C ids using per-route saved cursors; keep siblings independent. Inspect each final actual source/code/raw/metrics; send bounded corrections only for that route when needed. Mother synthesis after all3 final deliveries. Never substitute phase0 or parsed ideal models for actual route execution. Keep goal active until all deliverables and final independent audit completed.';(D/'thread_registry_v3.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf8')
(O/'fork_dispatch_audit_v1.json').write_text(json.dumps({'task_id':reg['task_id'],'checks':checks,'organization_stage':'PASS','routes_scientific_results':'pending','objective_complete':False},ensure_ascii=False,indent=2),encoding='utf8')
p=W/'TASK_STATE.md';backup=W/'TASK_STATE_stage0_history_v1.md'
if not backup.exists():backup.write_text(p.read_text(encoding='utf8'),encoding='utf8')
s='''# 三路线Optiland对比审查 — 当前状态

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01。完整目标仍active，尚未完成三路线设计/仿真/最终横向审查。

## 当前阶段

共同基线已冻结并独立核验，三条路线已从既有Optiland母线程真实fork，均成功收到任务且已观察到active/inProgress。没有新建空白线程；三个sourceThreadId均是原母线程。各子线程继承母线程历史、代码/模型及同一冻结参数，分别独立工作，不读兄弟目录，只向母线程回传最终结果。

| 路线 | 线程 | 当前证据 |
|---|---|---|
'''
for x in checks:s+=f"| {x['route']} | {x['thread_id']} | fork工具回执、完整prompt确认、实际active turn已核实；仿真交付尚待 |\n"
s+='''
母线程：01a1a760-57c7-7fd3-9af7-a5c64904f62b，阶段0已completed。保留最终横向汇总职责；只写新mother/synthesis/，冻结mother/executor只读。
协调线程：01a1dab9-87b3-7c73-a882-d7d59311c9d6。结构化恢复：work任务dispatch/thread_registry_v3.json（含三个active turn/cursor和prompt hash）。

## 固定目标与基线证据

五根200µm全芯/NA.22、200–600nm、全场；A2完整像包络净空≥2像元（基线27µm）；A4全带Δλ≤0.04nm；每元件实体≤150mm。实际路线必须给A1–A7、原生全带/全纤追迹、代码/布局/落点、尺寸/效率/制造风险与复现。不可缩源/降NA/删后归一。

本次f75/D25/off25真实入口+60°CaF2+f450 OAP+固定CCD的正式88×17×7680=11489280条件完整落盘，1496raw已独立全人口审查。4099文件归档SHA/bytes独立核验0误差，manifest SHA256 ae7f4abdb19ea5b6699a4ca4699f6a0a4cb05afa948a117b9b5a56a24222182a。
原基线A1/A2/A3失败；A4–A7未验证。493/7480纤维×波长CCD零接收，存在具体正权重同像元跨级/跨纤反例，不能称整机通过。最终guard保持物理芯半径.1mm，瞳守卫12.4999999mm、物理瞳12.5mm不变；三处ε比较仅3.2e−6像元量级。

阶段0审查：BASELINE_FREEZE_REVIEW_v1.md；真实READY在work任务mother/executor/COMMON_BASELINE_READY.md。母文件标签澄清随dispatch/BASELINE_HANDOFF_REVIEW_v1.md携带（100mm是OAP→光栅参考段、45mm是棱镜内几何段、守卫小数）。冻结模型未改。

## 下一步

按三route各自cursor调用wait_threads；有最终回合才读取实际代码/模型/raw/图/指标独立审查，不凭自报PASS。修正仅限定对应路线，兄弟互不共享中间状态。三路最终全部交付后母线程形成A1–A7+复杂度/成本对照、推荐/混合与风险；若全失败给量化瓶颈/需放宽量。协调再按COMPLETION_AUDIT_v1.md全25项核验，全部显式交付有证据后才可完成goal。

历史阶段0调查和纠偏保存在TASK_STATE_stage0_history_v1.md，不能据旧历史恢复旧M1任务或重复运行已有无变化仿真。
'''
p.write_text(s,encoding='utf8')
with (W/'log.md').open('a',encoding='utf8') as f:f.write('\n2026-11-15：阶段0母线程完成；4099文件冻结审查通过（仅共同负结果基准）。审查器v1完成归档哈希环节后因新版guard字段名变化停止，v2按实际zero_statistical_guard_weight修复并完成；没有重算正式原生扫描。发现并随交接澄清三处标签，未改mother冻结。随后显式fork原母线程三次，重命名A/B/C并发送完整v4 prompt；三线程均active已核实。保存工具回执、实际发送prompt与hash、live snapshot、registry v3和组织阶段审查。母线程已收到三个ID和最终synthesis分工，禁止改冻基线。全目标仍未完成。\n')
with (O/'REPRODUCE.md').open('a',encoding='utf8') as f:f.write('\n冻结审查：audit_freeze_handoff_v1.py首轮对4099归档文件完成哈希后，在新版guard统计权重字段读取处KeyError；保留v1。repair_handoff_auditor_v1.py生成v2，audit_freeze_handoff_v2.py按真实zero_statistical_guard_weight字段完成4099项校验、guard坐标抽查及交接标签说明；未启动新原生整机。输出baseline_freeze_independent_audit_v1.json和baseline_archive_hash_checkpoint_v2.json。finalize_fork_dispatch_v1.py保存fork/派发/活跃turn的独立审核及当前恢复信息，不是路线科学结果。\n')
print(json.dumps({'routes':checks,'active_goal':'all routes pending final simulation delivery'},ensure_ascii=False))
