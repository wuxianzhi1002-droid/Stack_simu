from pathlib import Path
import json
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');d=json.loads((b/'dispatch/thread_registry_v5.json').read_text(encoding='utf-8'));s=json.loads((b/'dispatch/live_route_snapshot_20261116_v1.json').read_text(encoding='utf-8'));rev={v:k for k,v in d['route_threads'].items()}
for x in s['snapshot']['polls']:
 r=rev[x['thread']['id']];d['route_states'][r].update({'observed_status':x['thread']['status']['type'],'wait_cursor':x['cursor'],'active_turn_id':x['latestTurn']['id'],'state':'resumed_after_verified_usage_limit_20261116','latest_observed_commentary':(x.get('latestAssistantMessage') or {}).get('text')})
d.update({'observed_utc':s['observed_utc'],'latest_live_snapshot':'live_route_snapshot_20261116_v1.json','resume_dispatch':'RESUME_20261116_v1.json','current_stage':'A density75/100 and native alias sensitivity pilot; B true-layout obstruction corrections/search; C v9 UV layout search/full-band delivery pending','latest_independent_review':'review/resume_saved_output_audit_20261116_v1.json; review/route_A_d50_adjacent_order_alias_audit_v1.json'})
(b/'dispatch/thread_registry_v6.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114/TASK_STATE.md')
with w.open('a',encoding='utf-8') as f:f.write('\n当前实时恢复快照：dispatch/thread_registry_v6.json、live_route_snapshot_20261116_v1.json。A正在做75/100线mm有界试点与已有反例密度敏感性，B/C当前turn均实际active/inProgress。完整目标未完成；勿根据旧额度错误再次重启已活跃turn。\n')
print('registry v6 updated')
