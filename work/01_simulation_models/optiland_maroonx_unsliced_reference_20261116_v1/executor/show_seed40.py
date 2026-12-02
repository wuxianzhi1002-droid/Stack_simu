from pathlib import Path
import json
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1')
d=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'));p=json.loads((T/'review/seed_pupil_jacobian_audit_v1.json').read_text(encoding='utf-8'));f=json.loads((T/'review/seed_full_span_v1.json').read_text(encoding='utf-8'))
for r in f['rows']:
 if r['seed_index']==40:
  s=d['seeds'][40];print(json.dumps({'seed':s,'pupil':p['rows'][40],'span':r},ensure_ascii=False,indent=2))