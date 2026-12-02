"""Incremental read-only C1b raw/native audit; bounded new work per invocation.
Reuses prior verified results only by exact source hashes. No native solver execution.
"""
from pathlib import Path
import json,hashlib,importlib.util,argparse,numpy as np
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('N',T/'review/frozen_native_case_audit_v2.py');N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=25);args=ap.parse_args();cfg=read(T/'dispatch/stage_C1B_full17_native_v1.json');idxpath=T/'executor/c1b_full17/results/C1b_case_index_v1.json';report=T/'review/C1b_native_stream_audit_v1.json'
if not idxpath.exists():print('native index not yet created');raise SystemExit(0)
idx=read(idxpath);targets={r['target_case_id']:r for r in cfg['targets']};previous=read(report) if report.exists() else {'cases':[]};done={r['target_case_id']:r for r in previous['cases']};newchecked=0
for r in idx['cases']:
 tid=r['target_case_id'];t=targets[tid];L=r.get('actual_lambda_nm',r.get('lambda_nm'))
 if tid in done:
  assert done[tid]['native_B3_sha256']==r['native_B3_sha256'];continue
 if r['status']=='new_native' and newchecked>=args.limit:continue
 p3=ROOT/r['native_B3_raw'];tests=dict(target=bool(r['arm']==t['arm'] and r['order']==t['order'] and r['node_index_17']==t['node_index_17'] and abs(L-t['lambda_nm'])<1e-9),B3_hash=sha(p3)==r['native_B3_sha256']);physics=None
 if r['status']=='new_native':
  p2=ROOT/r['native_B2_raw'];tests['B2_hash']=sha(p2)==r['native_B2_sha256'];physics=N.audit_case(p2,p3,r['arm'],r['order'],L);tests['native_physics_full_source_body']=physics['passed'];newchecked+=1
 else:
  v=t['validated_source'];tests['prior_exact_source']=r['native_B3_sha256']==v['native_B3_sha256'];tests['prior_fixed_CCD_binding']=r['mapped_sha256']==v['mapped_sha256'] and sha(ROOT/r['mapped_raw'])==v['mapped_sha256']
 with np.load(p3) as d:
  tests['lambda_m_labels']=bool((d['echelle_order']==r['order']).all() and np.max(np.abs(d['source_lambda_nm']-L))<1e-9);tests['source_population']=len(d['ray_id'])==23445 and np.array_equal(d['ray_id'],N.BASE['ray_id']) and np.array_equal(d['source_weight'],N.BASE['source_weight']);tests['complete_acceptance_no_revival']=np.array_equal(d['valid'][:,-1].astype(bool),d['accepted_branch'].astype(bool))
 done[tid]=dict(target_case_id=tid,arm=r['arm'],order=r['order'],lambda_nm=L,status=r['status'],native_B3_raw=r['native_B3_raw'],native_B3_sha256=r['native_B3_sha256'],tests={k:bool(v) for k,v in tests.items()},physics=physics)
rows=[done[t['target_case_id']] for t in cfg['targets'] if t['target_case_id'] in done];subset=all(all(r['tests'].values()) for r in rows);out=dict(task_id=cfg['task_id'],source_index_observed_targets=len(idx['cases']),audited_targets=len(rows),new_native_audited=sum(r['status']=='new_native' for r in rows),validated_prior_reused=sum(r['status']=='reuse_validated' for r in rows),complete=len(rows)==1445,subset_passed=subset,passed=len(rows)==1445 and subset,cases=rows,scope='Streaming root raw decode/hash/catalog and independent-to-Optiland analytic reflection/Snell/phase/body/source equations; same numerical auditor shared with producer is disclosed. Old339 inherited by exact validated350 source. Native kernel only; no fixed CCD or convergence/linewidth qualification.')
report.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k not in ['cases','scope']}));print('bad',[r['target_case_id'] for r in rows if not all(r['tests'].values())])
