from pathlib import Path
import json,importlib.util,hashlib
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');s=importlib.util.spec_from_file_location('N',T/'review/frozen_native_case_audit_v2.py');N=importlib.util.module_from_spec(s);s.loader.exec_module(N);d=json.loads((T/'executor/c1a/checkpoints/C1a_smoke_checkpoint_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_C1A_all_orders_coarse_v1.json').read_text(encoding='utf-8'));targets={r['target_case_id']:r for r in cfg['targets']};out=[]
for r in d['cases']:
 t=targets[r['target_case_id']];assert t['order']==r['order'] and abs(t['lambda_nm']-r['lambda_nm'])<1e-10;v=N.audit_case(Path(r['B2_raw']),Path(r['B3_native_raw']),r['arm'],r['order'],r['lambda_nm']);out.append(dict(target_case_id=r['target_case_id'],**v))
res=dict(task_id=cfg['task_id'],cases=out,passed=len(out)==4 and all(r['passed'] for r in out),scope='Root raw reread and shared native-equation audit of4 new smoke targets; same auditor disclosed, not two independent implementations.')
(T/'review/C1a_first4_native_smoke_audit_v1.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('smoke native',len(out),res['passed'])
