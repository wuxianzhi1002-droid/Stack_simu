"""Reusable independent frozen native physics/source/body auditor. No trace or top-level batch run."""
from pathlib import Path
import json,hashlib,numpy as np,importlib.util
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2]
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=load('bodies',T/'review/B3_global_body_controls_v1.py');E=B.E
S=load('refined_source_equations',T/'review/refined_source_equations_v1.py')
P=json.loads((T/'executor/b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))
basefile=T/'executor/b2/results/B2_anchor_350_m070_l350.000000000nm_v5.npz';BASE=np.load(basefile);f=P['fcol_mm']
def refl(d,n):return d-2*np.sum(d*n,axis=1)[:,None]*n
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
bodies=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]
def audit_case(p2,p3,arm,order,lambda_nm,ncore,nangle):
 p2=Path(p2).resolve();p3=Path(p3).resolve();r=dict(arm=arm,order=int(order),lambda_nm=float(lambda_nm));tests={}
 with np.load(p2) as d,np.load(p3) as a:
  p=d['positions'];dr=d['directions'];v=d['valid'].astype(bool);control=d['is_geometry_control'].astype(bool);wanted=d['accepted_branch'].astype(bool);w=d['source_weight'];fid=d['fiber_id'];res={};tests['population']=len(w)==10*ncore*nangle+5*(ncore+1)*(nangle+1) and int(control.sum())==5*(ncore+1)*(nangle+1);source=S.check_source(d,P,ncore,nangle);tests['source_identity']=source['passed'];tests['labels']=bool((d['echelle_order']==r['order']).all() and np.max(np.abs(d['source_lambda_nm']-r['lambda_nm']))<1e-10);tests['full_acceptance']=bool(v[wanted].all() and not v[~wanted].any());tests['full_denominator']=all(abs(w[fid==k].sum()-1)<1e-12 and abs(w[(fid==k)&v[:,-1]].sum()-.4)<1e-12 for k in range(1,6))
  for j,name in [(1,'primary'),(3,'primary_return')]:
   q=p[wanted,j];n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]));res[name+'_sag']=float(np.max(np.abs(q[:,2]-(q[:,:2]**2).sum(1)/(4*f))));res[name+'_reflection']=float(np.max(np.abs(dr[wanted,j]-refl(dr[wanted,j-1],n))))
  dd=dr[wanted,2]-dr[wanted,1];shift=r['order']*r['lambda_nm']*P['echelle_density_per_mm']*1e-6*B.tg;res['echelle_plane']=float(np.max(np.abs((p[wanted,2]-B.G)@B.ng)));res['echelle_tangent']=float(np.max(np.abs(dd-(dd@B.ng)[:,None]*B.ng-shift)));res['fold_plane']=float(np.max(np.abs((p[wanted,4]-B.C)@B.nn)));res['fold_reflection']=float(np.max(np.abs(dr[wanted,4]-refl(dr[wanted,3],np.broadcast_to(B.nn,(wanted.sum(),3))))));q=(p[wanted,5]-B.RV)@B.RB;n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]))@B.RB.T;res['relay_sag']=float(np.max(np.abs(q[:,2]-(q[:,:2]**2).sum(1)/(4*f))));res['relay_reflection']=float(np.max(np.abs(dr[wanted,5]-refl(dr[wanted,4],n))));forward=True
  for j in range(1,6):
   delta=p[wanted,j]-p[wanted,j-1];tt=np.sum(delta*dr[wanted,j-1],axis=1);res[f'line_{j}']=float(np.max(np.linalg.norm(delta-tt[:,None]*dr[wanted,j-1],axis=1)));forward &= bool((tt>0).all())
  tests['upstream_physics']=all(x<1e-8 for x in res.values()) and forward;hits=[]
  for j in range(1,6):
   for name,fn in bodies:
    hit=fn(p[wanted,j-1],p[wanted,j])
    if hit.any():hits.append(dict(segment=j,body=name,records=int(hit.sum())))
  arm=next(t for t in E.GEOM['arms'] if t['name']==r['arm']);expected=E.expected(p[wanted,-1],dr[wanted,-1],r['lambda_nm'],arm,-1);ap=a['positions'];ad=a['directions'];av=a['valid'].astype(bool);tests['grism_source']=bool(np.array_equal(a['ray_id'],d['ray_id']) and np.array_equal(a['source_weight'],w));res['grism_positions']=float(np.max(np.abs(ap[wanted]-expected['positions'])));res['grism_directions']=float(np.max(np.abs(ad[wanted]-expected['directions'])));tests['grism_physics']=res['grism_positions']<1e-8 and res['grism_directions']<1e-10;tests['grism_population']=bool(av[wanted].all() and not av[~wanted].any());hits+=B.findings(ap[wanted],r['arm']);tests['declared_bodies']=not hits
  return dict(arm=r['arm'],order=r['order'],lambda_nm=r['lambda_nm'],B2_raw=str(p2.relative_to(T)),B2_sha256=hashlib.sha256(p2.read_bytes()).hexdigest(),B3_raw=str(p3.relative_to(T)),B3_sha256=hashlib.sha256(p3.read_bytes()).hexdigest(),tests={k:bool(t) for k,t in tests.items()},passed=all(tests.values()),max_residuals=res,source_audit=source,body_hits=hits)
