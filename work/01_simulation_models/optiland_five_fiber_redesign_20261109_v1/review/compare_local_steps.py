from pathlib import Path
import json,hashlib
import numpy as np
r=Path(__file__).resolve().parent
a=json.loads((r/'local_jacobian_budget_v1.json').read_text());b=json.loads((r/'local_jacobian_budget_v2.json').read_text())
J1=np.array([x['J_ccd_mm_per_source_mm'] for x in a['rows']]);J2=np.array([x['J_ccd_mm_per_source_mm'] for x in b['rows']]);p1=np.array([x['du_pitch_for_local_touch_mm'] for x in a['rows']]);p2=np.array([x['du_pitch_for_local_touch_mm'] for x in b['rows']])
x={'task_id':a['task_id'],'native_rays_total':a['native_rays']+b['native_rays'],'J_max_abs_change':float(abs(J1-J2).max()),'local_touch_pitch_max_abs_change_mm':float(abs(p1-p2).max()),'scope':'Step stability of local differential diagnostics only; no complete fiber/order separation or core/pupil convergence tested','source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in r.glob('audit_local_jacobian_budget_v*.py')}}
(r/'local_differential_step_check.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
