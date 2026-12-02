from pathlib import Path
import numpy as np,json,hashlib
T=Path(__file__).resolve().parents[1];p=T/'executor/results/stageB_upstream_lambda402.696_v3.npz';D=np.load(p);M=json.loads(p.with_suffix('.json').read_text());C=np.array(M['fold']['center_mm']);B=np.array(M['fold']['frame_global']);p0=(D['positions'][:,0]-C)@B;p1=(D['positions'][:,1]-C)@B;delta=p1-p0;w=D['source_weight'];accepted=D['accepted_branch'];rows=[]
for halfv in [15.,10.,8.]:
 for thickness in [5.,10.,20.,30.]:
  lo=np.array([-200.,-halfv,0]);hi=np.array([200.,halfv,thickness]);entry=np.zeros(len(w));leave=np.ones(len(w));ok=np.ones(len(w),dtype=bool)
  for ax in range(3):
   parallel=np.abs(delta[:,ax])<1e-14;ok &= (~parallel)|((p0[:,ax]>=lo[ax])&(p0[:,ax]<=hi[ax]));den=np.where(parallel,1,delta[:,ax]);a=(lo[ax]-p0[:,ax])/den;b=(hi[ax]-p0[:,ax])/den;entry=np.maximum(entry,np.where(parallel,-np.inf,np.minimum(a,b)));leave=np.minimum(leave,np.where(parallel,np.inf,np.maximum(a,b)))
  hit=ok&(leave-entry>1e-9)&(leave>1e-9)&(entry<1-1e-9)&accepted
  rows.append(dict(fold_half_cross_mm=halfv,backing_thickness_mm=thickness,blocked_accepted_records=int(hit.sum()),blocked_full_source_fraction_each_fiber=[float(w[hit&(D['fiber_id']==k)].sum()) for k in range(1,6)]))
out=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',raw_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),rows=rows,scope='Conditional opaque rectangular fold backing placed along +native fold normal, using actual source-to-first-primary segments only. Backing thickness not yet declared by executor; this is an engineering risk screen, not actual model failure or complete global-body audit. Narrower clear mirror options require retaining all intended fold footprints across band, not clipping them.')
(T/'review/fold_backing_conditional_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
