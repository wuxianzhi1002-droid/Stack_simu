from pathlib import Path
import json,hashlib,csv,gzip
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');se=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'));pu=json.loads((T/'review/seed_pupil_jacobian_audit_v1.json').read_text(encoding='utf-8'));good=[r for r in pu['rows'] if r['all_pupil_and_axis_budget_checks']]
for r in good:
 if r['arm_count']==2 and r['seed_index']==15:
  s=se['seeds'][r['seed_index']];print('seed15',json.dumps(s,ensure_ascii=False,indent=2));print('pupil',json.dumps(r,ensure_ascii=False,indent=2))