from pathlib import Path
import json
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/seed_pupil_jacobian_audit_v1.json');d=json.loads(p.read_text(encoding='utf-8'))
good=[r for r in d['rows'] if r['all_pupil_and_axis_budget_checks']]
print('count',len(d['rows']),'survivors',len(good),{n:sum(r['arm_count']==n for r in good) for n in [1,2,3]})
for r in good:
 print('idx',r['seed_index'],'arms',r['arm_count'],'Fnums',[x['selected_nominal_F'] for x in r['pupil_checks']],'eff',[x['minimum_effective_F_after_selection'] for x in r['pupil_checks']],'spans',[x['axis_span_after_F_correction_mm'] for x in r['pupil_checks']])