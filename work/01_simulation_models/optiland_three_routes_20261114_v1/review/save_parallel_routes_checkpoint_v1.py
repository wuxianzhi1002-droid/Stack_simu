from pathlib import Path
import json
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';O=T/'review';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114';reg=json.loads((D/'thread_registry_v3.json').read_text(encoding='utf8'));snap=json.loads((D/'routes_live_snapshot_v2.json').read_text(encoding='utf8'));snap=json.loads(next(x['text'] for x in snap['content'] if x.get('type')=='text'));polls={p['thread']['id']:p for p in snap['polls']}
for route,tid in reg['route_threads'].items():
 p=polls[tid];reg['route_states'][route]['wait_cursor']=p['cursor'];reg['route_states'][route]['observed_status']=p['thread']['status']['type'];reg['route_states'][route]['active_turn_id']=p['latestTurn']['id'];reg['route_states'][route]['latest_observed_commentary']=p.get('latestAssistantMessage',{}).get('text','')
reg['next_action']='Continue wait_threads for the three recorded actual live route turns with saved cursors. Never fork/dispatch duplicate tasks due to timeout. Read actual files and final replies when complete; limited corrections stay in that route only. Mother synthesis after all three final deliveries; objective still active.';(D/'thread_registry_v4.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf8')
req=json.loads((O/'completion_requirements_v1.json').read_text(encoding='utf8'))
for row in req['requirements']:
 if row['id']=='ORG1':row['current_evidence_status']='PASS: 3 actual fork tool receipts from explicit original mother; no create_thread; ids and source verified'
 elif row['id']=='ORG2':row['current_evidence_status']='PASS for carried dispatch: exact full sent prompts+hash+ack; baseline/config/contracts/route notes carried; children currently reading/validating'
 elif row['id']=='ORG3':row['current_evidence_status']='Independent directories and final-only reporting contracted; execution isolation audit still pending'
 elif row['id'] in ['BASE1','BASE2','BASE3']:row['current_evidence_status']='Complete as limited negative geometric common baseline; full4099 freeze audit passed, raw population and final guard checked; optical A1/A2/A3 FAIL and other qualifications absent'
req['organization_and_baseline_evidence']='review/fork_dispatch_audit_v1.json; review/baseline_freeze_independent_audit_v1.json';req['objective_complete']=False;(O/'completion_requirements_v2.json').write_text(json.dumps(req,ensure_ascii=False,indent=2),encoding='utf8')
with (W/'TASK_STATE.md').open('a',encoding='utf8') as f:f.write('\n最新恢复快照：dispatch/thread_registry_v4.json，三个实际路线turn均active/inProgress，wait cursor各更新至revision2；A正在检查原生接口/候选搜索，B在做原生分束接口小试，C在核对全芯/全NA建源与重排边界。尚无三路线最终交付；不把命令单次failed当任务终止，不重复fork或重启。完整要求状态见review/completion_requirements_v2.json。\n')
print(json.dumps({'route_statuses':{k:v['observed_status'] for k,v in reg['route_states'].items()},'goal_complete':False}))
