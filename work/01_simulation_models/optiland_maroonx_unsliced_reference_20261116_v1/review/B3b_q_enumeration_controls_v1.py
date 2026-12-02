from pathlib import Path
import numpy as np,json,importlib.util
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('expected',T/'review/B3_independent_geometry_v1.py');E=importlib.util.module_from_spec(s);s.loader.exec_module(E)
rows=[]
for c in json.loads((T/'executor/b2/case_list_v1.json').read_text(encoding='utf-8'))['cases']:
 file=T/'executor/b2/results'/f"B2_{c['case_id']}_m{c['order']:03d}_l{c['wavelength_nm']:.9f}nm_v5.npz"
 with np.load(file) as d:alive=d['valid'][:,-1].astype(bool);p=d['positions'][alive,-1];dirs=d['directions'][alive,-1];w=d['source_weight'][alive];ctrl=d['is_geometry_control'][alive];fid=d['fiber_id'][alive]
 for arm in E.GEOM['arms']:
  if not arm['diagnostic_band_nm'][0]-1e-9<=c['wavelength_nm']<=arm['diagnostic_band_nm'][1]+1e-9:continue
  ex=E.expected(p,dirs,c['wavelength_nm'],arm);g=ex['geometry'];inside=ex['directions'][:,2];b=E.index(c['wavelength_nm'])*(inside-(inside@g['n2'])[:,None]*g['n2']);tp=-g['v2'];h=b@tp;orth=np.sum(b*b,1)-h*h;r=1-orth;a=c['wavelength_nm']*1e-6*arm['cross_density_per_mm'];lo=(-h-np.sqrt(np.maximum(r,0)))/a;hi=(-h+np.sqrt(np.maximum(r,0)))/a;ql=np.ceil(lo-1e-12).astype(int);qh=np.floor(hi+1e-12).astype(int);qs=range(int(ql.min()),int(qh.max())+1);qr=[]
  for q in qs:
   rad=1-np.sum((b+q*a*tp)**2,1);prop=rad>=-1e-12
   if not prop.any():continue
   assert np.array_equal(prop,(r>=-1e-12)&(ql<=q)&(q<=qh))
   qr.append(dict(q=q,propagating_records=int(prop.sum()),propagating_controls=int((prop&ctrl).sum()),propagating_science=int((prop&~ctrl).sum()),geometric_weight_each_fiber=[float(w[prop&(fid==k)].sum()) for k in range(1,6)],min_max_radicand=[float(rad.min()),float(rad.max())]))
  rows.append(dict(case_id=c['case_id'],order=c['order'],lambda_nm=c['wavelength_nm'],arm=arm['name'],q_union=[r['q'] for r in qr],branches=qr))
out=dict(task_id=E.GEOM['task_id'],case_arms=len(rows),case_arm_q_count=sum(len(r['q_union']) for r in rows),rows=rows,scope='Independent analytic propagation integer-q enumeration at exact B2 native incoming rays; geometric branch weights only, never sum as physical efficiency. Native status/directions require separate validation.')
(T/'review/B3b_q_expected_enumeration_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(case_arms=len(rows),case_arm_q_count=out['case_arm_q_count'],q_min=min(min(r['q_union']) for r in rows),q_max=max(max(r['q_union']) for r in rows))))
