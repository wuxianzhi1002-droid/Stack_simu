from pathlib import Path
import json
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');p=b/'dispatch/thread_registry_v4.json';d=json.loads(p.read_text(encoding='utf-8'));s=json.loads((b/'dispatch/live_route_snapshot_v3.json').read_text(encoding='utf-8-sig'));rev={v:k for k,v in d['route_threads'].items()}
for x in s['snapshot']['polls']:
 r=rev[x['thread']['id']];z=d['route_states'][r];z.update({'observed_status':x['thread']['status']['type'],'wait_cursor':x['cursor'],'active_turn_id':x['latestTurn']['id'],'state':'active_current_route_scope_reconfirmed_after_old_M1_drift','latest_observed_commentary':(x.get('latestAssistantMessage') or {}).get('text')})
d['current_stage']='Current A1 failure witness, B obstruction correction, C real reformatter correction; route final deliveries pending';d['latest_live_snapshot']='live_route_snapshot_v3.json';d['latest_independent_review']='review/interim_routes_native_review_v1.json and review/route_A_adjacent_order_alias_audit_v2.json';d['observed_utc']=s['observed_utc'];d['scope_correction']='All3 fork routes drifted to oldM1 replies after generating new files. Rejected substituted finals and explicitly re-dispatched new A/B/C scope to same threads; all3 subsequently acknowledged current IDs. B corrected state must use actual f75, oldf300 metadata not current entrance.'
(b/'dispatch/thread_registry_v5.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114/TASK_STATE.md')
with w.open('a',encoding='utf-8') as f:f.write('\n最新恢复位置：dispatch/thread_registry_v5.json及live_route_snapshot_v3.json，记录A/B/C当前inProgress turn/cursor。三个同fork线程均已明确确认新三路线ID，实际TASK_STATE分别在route_A/TASK_STATE.md、route_B/TASK_STATE.md、route_C/executor/TASK_STATE.md。A1当前25线/mm候选已存在1.90496µm同像元正权重跨级/跨纤反例；A2四条件无反例不代表全带通过。B遮挡后处理和C端口/正向几何修正仍进行。root未将目标标完成。\n')
print('registry v5 persisted')
