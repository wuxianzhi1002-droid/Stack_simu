from pathlib import Path
import numpy as np,json,math,hashlib
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1]
MAT=json.loads((T/'executor/caf2_source_reference.json').read_text(encoding='utf-8-sig'))
GEOM=json.loads((T/'dispatch/stage_B3_fixed_routing_candidate_v1.json').read_text(encoding='utf-8'))
def index(lam):
 w=(np.asarray(lam)/1000)**2;return np.sqrt(1+sum(a*w/(w-b) for a,b in zip(MAT['A'],MAT['B_um2'])))
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def geometry(arm):
 c1=np.array(arm['entry_center_mm']);n1=np.array(arm['entry_normal_global']);n2=np.array(arm['exit_normal_global']);u=np.array(arm['u_global']);a=np.array(arm['axis_global']);temp=(a-(a@n1)*n1)/index(arm['exit_center_reference_lambda_nm']);ri=temp+math.sqrt(1-float(temp@temp))*n1;c2=c1+350*ri;v1=np.cross(n1,u);v2=np.cross(n2,u);h=180;vtx1=np.array([c1+x*h*u+y*h*v1 for x in [-1,1] for y in [-1,1]]);vtx2=np.array([c2+x*h*u+y*h*v2 for x in [-1,1] for y in [-1,1]]);vertices=np.vstack([vtx1,vtx2]);eq=ConvexHull(vertices).equations
 return dict(c1=c1,c2=c2,n1=n1,n2=n2,u=u,v1=v1,v2=v2,vertices=vertices,eq=eq,cap_valid=bool(((vtx1-c2)@n2<0).all() and ((vtx2-c1)@n1>0).all()))
def interval(p,d,eq):
 vv=p@eq[:,:3].T+eq[:,3];dd=d@eq[:,:3].T;lo=np.full(len(p),-np.inf);hi=np.full(len(p),np.inf);ok=np.ones(len(p),bool)
 for j in range(len(eq)):
  par=np.abs(dd[:,j])<1e-13;ok&=(~par)|(vv[:,j]<=1e-8);bound=-vv[:,j]/np.where(par,1,dd[:,j]);lo=np.maximum(lo,np.where(dd[:,j]<-1e-13,bound,-np.inf));hi=np.minimum(hi,np.where(dd[:,j]>1e-13,bound,np.inf))
 return lo,hi,ok&(hi>=lo-1e-8)
def expected(p,d,lam,arm,q=-1):
 g=geometry(arm);J=np.array(GEOM['splitter']['center_mm']);nb=np.array(GEOM['splitter']['normal_global']);tb=((J-p)@nb)/(d@nb);pb=p+tb[:,None]*d
 db=d-2*(d@nb)[:,None]*nb if arm['name']=='blue' else d.copy();te=((g['c1']-pb)@g['n1'])/(db@g['n1']);pe=pb+te[:,None]*db;tan=(db-(db@g['n1'])[:,None]*g['n1'])/index(lam);rad1=1-np.sum(tan*tan,1);dg=tan+np.sqrt(np.maximum(rad1,0))[:,None]*g['n1'];tx=((g['c2']-pe)@g['n2'])/(dg@g['n2']);px=pe+tx[:,None]*dg;tan2=index(lam)*(dg-(dg@g['n2'])[:,None]*g['n2'])+q*lam*1e-6*arm['cross_density_per_mm']*(-g['v2']);rad2=1-np.sum(tan2*tan2,1);dx=tan2+np.sqrt(np.maximum(rad2,0))[:,None]*g['n2'];return dict(positions=np.stack([p,pb,pe,px],axis=1),directions=np.stack([d,db,dg,dx],axis=1),forward=np.column_stack([tb,te,tx]),radicands=np.column_stack([rad1,rad2]),geometry=g)
def main():
 cases=json.loads((T/'executor/b2/case_list_v1.json').read_text(encoding='utf-8'))['cases'];rows=[]
 for c in cases:
  path=T/'executor/b2/results'/f"B2_{c['case_id']}_m{c['order']:03d}_l{c['wavelength_nm']:.9f}nm_v5.npz"
  with np.load(path) as d:
   alive=d['valid'][:,-1].astype(bool);p=d['positions'][alive,-1];di=d['directions'][alive,-1]
  for arm in GEOM['arms']:
   if not arm['diagnostic_band_nm'][0]-1e-9<=c['wavelength_nm']<=arm['diagnostic_band_nm'][1]+1e-9:continue
   e=expected(p,di,c['wavelength_nm'],arm);g=e['geometry'];ps=e['positions'];uv1=np.column_stack([(ps[:,2]-g['c1'])@g['u'],(ps[:,2]-g['c1'])@g['v1']]);uv2=np.column_stack([(ps[:,3]-g['c2'])@g['u'],(ps[:,3]-g['c2'])@g['v2']]);lo,hi,ok=interval(ps[:,1],e['directions'][:,1],g['eq']);lo1,hi1,ok1=interval(ps[:,2],e['directions'][:,2],g['eq']);r0=np.max(np.abs(lo-e['forward'][:,1]));r1=np.max(np.abs(hi1-e['forward'][:,2]));tests=dict(caps=g['cap_valid'],positive=bool((e['forward']>0).all()),propagating=bool((e['radicands']>=0).all()),entry_aperture=bool((np.abs(uv1)<=180).all()),exit_aperture=bool((np.abs(uv2)<=180).all()),entry_first=bool(ok.all() and r0<1e-7),exit_first=bool(ok1.all() and r1<1e-7));rows.append(dict(case=c,arm=arm['name'],tests=tests,entry_absmax_uv_mm=np.max(np.abs(uv1),0).tolist(),exit_absmax_uv_mm=np.max(np.abs(uv2),0).tolist(),min_radicand=float(e['radicands'].min()),min_forward_mm=float(e['forward'].min()),first_entry_exit_residual_mm=[float(r0),float(r1)]))
 out=dict(task_id=GEOM['task_id'],rows=rows,analytic_finite_grism_pass=bool(rows and all(all(r['tests'].values()) for r in rows)),scope='Independent analytic expected data for B3 fixed candidate. Not native execution, not all-body or CCD/physical efficiency qualification.')
 (T/'review/B3_analytic_expected_summary_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),analytic_pass=out['analytic_finite_grism_pass'],failed=[r for r in rows if not all(r['tests'].values())]),ensure_ascii=False))
if __name__=='__main__':main()
