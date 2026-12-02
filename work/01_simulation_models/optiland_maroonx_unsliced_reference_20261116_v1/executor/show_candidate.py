from pathlib import Path
import json
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');se=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'))['seeds'];v=json.loads((T/'executor/results/stageA_survivor_full_xy_v1.json').read_text(encoding='utf-8'))
for r in v['candidates']:
 if r['seed_index']==30:
  s=se[30];print(json.dumps({'seed':s,'full':r},ensure_ascii=False,indent=2))