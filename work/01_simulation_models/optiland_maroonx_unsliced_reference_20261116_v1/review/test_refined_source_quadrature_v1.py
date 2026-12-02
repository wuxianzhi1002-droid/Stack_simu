"""Source-only regression and refined-grid identity/physical-denominator controls. No tracing."""
from pathlib import Path
import json,hashlib,importlib.util,numpy as np,gc
T=Path(__file__).resolve().parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
Q=load('quad',T/'review/refined_source_quadrature_v1.py');OLD=load('old_b2',T/'executor/b2/run_b2_upstream_pilot_v5.py');_,old=OLD.sample_case(400.)
def order(d):return np.lexsort((d['angle_id'],d['core_id'],d['accepted_branch'],d['is_geometry_control'],d['fiber_id']))
levels=[]
for nc,na in [(32,48),(64,48),(128,48),(32,96),(32,192),(128,192)]:
 rays,d=Q.sample(400.,nc,na);n=len(d['ray_id']);ct=d['is_geometry_control'];br=d['accepted_branch'];w=d['source_weight'];fid=d['fiber_id'];tests=dict(count=n==Q.count(nc,na),unique_ids=len(np.unique(d['ray_id']))==n,control_count=int(ct.sum())==5*(nc+1)*(na+1),science_count=int((~ct).sum())==10*nc*na,unit_directions=float(np.max(np.abs(np.linalg.norm(d['source_direction'],axis=1)-1)))<1e-12,zero_control_weight=bool((w[ct]==0).all()),one_sampling_id=len(np.unique(d['sampling_config_id']))==1)
 for fi in range(1,6):
  sel=fid==fi;tests[f'fiber{fi}_weights']=bool(abs(w[sel].sum()-1)<1e-12 and abs(w[sel&br].sum()-.4)<1e-12 and abs(w[sel&~br].sum()-.6)<1e-12)
 residuals={}
 if (nc,na)==(32,48):
  i,j=order(d),order(old)
  for k in ['fiber_id','core_id','angle_id','accepted_branch','is_geometry_control','source_weight','source_position','source_direction','source_core_input_xy_mm','source_angle_input_sine_xy','source_angle_output_sine_xy']:
   a,b=d[k][i],old[k][j];residuals[k]=float(np.max(np.abs(a.astype(float)-b.astype(float))));tests['baseline_'+k]=residuals[k]<1e-12
 levels.append(dict(ncore=nc,nangle=na,rows=n,tests=tests,baseline_residuals=residuals));print(nc,na,n,all(tests.values()),flush=True);del rays,d;gc.collect()
out=dict(task_id='TASK_OPTILAND_MAROONX_UNSLICED_20261116_01',sampler_sha256=hashlib.sha256((T/'review/refined_source_quadrature_v1.py').read_bytes()).hexdigest(),levels=levels,passed=all(all(r['tests'].values()) for r in levels),scope='Source generation controls only. Logical sort aligns old and new row order; IDs intentionally redesigned and sampling_config_id scopes labels. No optical native trace or converged linewidth claim.')
(T/'review/refined_source_quadrature_controls_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');assert out['passed']
