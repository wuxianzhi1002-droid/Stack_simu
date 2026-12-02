from pathlib import Path
import numpy as np,json,hashlib
T=Path(__file__).resolve().parents[1];P=T/'executor/b2';cases=json.loads((P/'case_list_v1.json').read_text(encoding='utf-8'))['cases'];rows=[]
for c in cases:
 path=P/'results'/f"B2_{c['case_id']}_m{c['order']:03d}_l{c['wavelength_nm']:.9f}nm_v5.npz"
 with np.load(path) as d:
  ctrl=d['is_geometry_control'];w=d['source_weight'];v=d['valid'];fid=d['fiber_id'];acc=d['accepted_branch'];tests=dict(count=len(w)==23445,science_count=int((~ctrl).sum())==15360,control_count=int(ctrl.sum())==8085,unique_ids=len(np.unique(d['ray_id']))==23445,lambda_labels=bool(np.max(np.abs(d['source_lambda_nm']-c['wavelength_nm']))<1e-10),order_labels=bool((d['echelle_order']==c['order']).all()),control_zero_weight=bool((w[ctrl]==0).all()),no_rejected_revival=bool(not v[~acc].any()),per_fiber_account=True)
  for k in range(1,6):
   mask=fid==k;tests['per_fiber_account'] &= bool(abs(w[mask].sum()-1)<1e-12 and abs(w[mask&acc].sum()-.4)<1e-12 and abs(w[mask&v[:,-1]].sum()-.4)<1e-12 and int((mask&ctrl).sum())==1617)
  rows.append(dict(case=c,raw_file=str(path.relative_to(T)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),tests=tests,passed=all(tests.values())))
out=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',cases=rows,pass_catalog=bool(len(rows)==33 and all(r['passed'] for r in rows)),scope='Labels, count, ID, full denominator and finite native survival; not sampling convergence or physical throughput.')
(T/'review/B2_case_catalog_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),pass_catalog=out['pass_catalog'])))
