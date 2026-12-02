from pathlib import Path
import json
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/results/stageA_survivor_full_xy_v1.json');d=json.loads(p.read_text(encoding='utf-8'))
print('count',len(d['candidates']))
for x in d['candidates']:
 print('seed',x['seed_index'],'arms',x['arm_count'],'ok',x['full_core_same_order_ge_2px_every_arm'],'F',[a['pupil_audit']['minimum_effective_F_after_selection'] for a in x['full_xy_arm_results']],'gaps',[a['full_xy_reference']['minimum_common_x_edge_gap_pixels'] for a in x['full_xy_arm_results']],'invalid',[a['full_xy_reference']['invalid'] for a in x['full_xy_arm_results']])