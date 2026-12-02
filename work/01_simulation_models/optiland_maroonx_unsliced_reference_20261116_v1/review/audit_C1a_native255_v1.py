from pathlib import Path
import json,hashlib,importlib.util,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];s=importlib.util.spec_from_file_location('native_audit',T/'review/frozen_native_case_audit_v2.py');A=importlib.util.module_from_spec(s);s.loader.exec_module(A)
idx=json.loads((T/'executor/c1a/results/C1a_case_index_v1.json').read_text(encoding='utf-8'));cfg=json.loads((T/'dispatch/stage_C1A_all_orders_coarse_v1.json').read_text(encoding='utf-8'));targets={r['target_case_id']:r for r in cfg['targets']};old=json.loads((T/'review/B4b_camera109_independent_audit_v1.json').read_text(encoding='utf-8'))['cases'];prior={r['native_sha']:r for r in old};out=[]
assert len(idx['cases'])==255 and len({r['target_case_id'] for r in idx['cases']})==255 and set(targets)=={r['target_case_id'] for r in idx['cases']}
for r in idx['cases']:
 t=targets[r['target_case_id']];L=r.get('actual_lambda_nm',r.get('lambda_nm'));tests=dict(target=r['order']==t['order'] and r['arm']==t['arm'] and abs(L-t['lambda_nm'])<1e-9,node=r['node_index_17']==t['node_index_17']);p3=ROOT/r['native_B3_raw'];tests['B3_hash']=hashlib.sha256(p3.read_bytes()).hexdigest()==r['native_B3_sha256'];phy=None
 if r['status']=='new_native':
  p2=ROOT/r['native_B2_raw'];tests['B2_hash']=hashlib.sha256(p2.read_bytes()).hexdigest()==r['native_B2_sha256'];phy=A.audit_case(p2,p3,r['arm'],r['order'],L);tests['native_physics_source_body']=phy['passed']
 else:
  p=prior.get(r['native_B3_sha256']);tests['previous_review_binding']=bool(p and p['arm']==r['arm'] and p['order']==r['order'] and abs(p['lambda_nm']-L)<1e-9)
 with np.load(p3) as q:
  tests['labels']=bool((q['echelle_order']==r['order']).all() and np.max(np.abs(q['source_lambda_nm']-L))<1e-9);tests['records_full_source']=len(q['ray_id'])==23445 and np.array_equal(q['ray_id'],A.BASE['ray_id']) and np.array_equal(q['source_weight'],A.BASE['source_weight']);tests['full_acceptance_no_revival']=np.array_equal(q['valid'][:,-1].astype(bool),q['accepted_branch'].astype(bool))
 out.append(dict(target_case_id=r['target_case_id'],arm=r['arm'],order=r['order'],lambda_nm=L,status=r['status'],B3_raw=r['native_B3_raw'],B3_sha256=r['native_B3_sha256'],tests={k:bool(v) for k,v in tests.items()},physics=phy))
 if len(out)%50==0:print('native audit',len(out),flush=True)
res=dict(task_id=cfg['task_id'],cases=out,passed=len(out)==255 and all(all(r['tests'].values()) for r in out),scope='Root raw reread/hash/source/catalog of all255 targets,227 new frozen native-equation/body evaluations and28 prior reviewed native sources inherited by exact hash. Shared numerical auditor disclosed; finite source/angular and3-node wavelength only. Camera/pupil/full-band resolution separate.')
(T/'review/C1a_native255_independent_audit_v1.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(out),passed=res['passed'],bad=[r['target_case_id'] for r in out if not all(r['tests'].values())]),ensure_ascii=False))
