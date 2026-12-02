from pathlib import Path
import sys,importlib.util,json,hashlib,time
import numpy as np
sys.dont_write_bytecode=True
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');EX=B/'route_C/executor';p=EX/'route_c_engine_v15.py';spec=importlib.util.spec_from_file_location('Cfold_audit_geometry',p);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E);ctx=E.context(200.,camera_fold=True);fold=ctx['camera_fold'];n=E.unit(fold['normal_design']);ref=np.array([1.,0.,0.]) if abs(n[0])<.8 else np.array([0.,1.,0.]);u0=E.unit(np.cross(ref,n));v0=E.unit(np.cross(n,u0));a=np.deg2rad(fold['aperture_rotation_deg']);fu=np.cos(a)*u0+np.sin(a)*v0;fv=-np.sin(a)*u0+np.cos(a)*v0;basis=np.column_stack([fu,fv,n]);fc=np.asarray(fold['center_design_mm']);D=ctx['detector'];cc=np.asarray(D['center_design_mm']);dn=E.unit(D['normal_design']);cu=E.unit(D['main_axis_design']);cv=E.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.
def box_hit(a,b):
 x=(a-fc)@basis;dx=(b-a)@basis;lo=np.array([-75.,-75.,0.]);hi=np.array([75.,75.,8.]);t0=np.zeros(len(a));t1=np.ones(len(a));ok=np.isfinite(x).all(axis=1)&np.isfinite(dx).all(axis=1)
 for k in range(3):
  par=np.abs(dx[:,k])<1e-14;ok&=~(par&((x[:,k]<lo[k]-1e-7)|(x[:,k]>hi[k]+1e-7)))
  l=np.divide(lo[k]-x[:,k],dx[:,k],out=np.full(len(a),-np.inf),where=~par);h=np.divide(hi[k]-x[:,k],dx[:,k],out=np.full(len(a),np.inf),where=~par);tl=np.minimum(l,h);th=np.maximum(l,h);tl[par]=-np.inf;th[par]=np.inf;t0=np.maximum(t0,tl);t1=np.minimum(t1,th)
 return ok&(t0<t1-1e-10)&(t0<1-1e-8)&(t1>1e-8),t0
out={'task_id':E.TASK_ID,'scope':'Independent finite150x150x8mm fold-body/early-CCD intersection audit of all saved C conditions. Body backing extends+normal from coating; housings/uncertain edges not modeled. No native retrace.','engine_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'fold_body_backing_normal_convention':'din dot normal>0, body normal-depth0..8mm; reflected din dot normal<0','conditions':[],'totals':{'unexpected_fold_body_segment_hits':0,'early_CCD_plane_segment_hits':0,'final_CCD_ray_conditions_affected':0},'witnesses':[]};t=time.time()
for j,ck in enumerate(sorted((EX/'checkpoints/fullband_camera_fold_v2').glob('m*_node*.json')),1):
 c=json.loads(ck.read_text(encoding='utf-8'));p=Path(c['raw_file']);z=np.load(p);pos=z['position_design_mm'];w=z['weight_by_surface'];affected=np.zeros(len(w),bool);fb=0;dc=0
 for s in range(pos.shape[1]-1):
  a=pos[:,s];b=pos[:,s+1];live=(w[:,s]>0)&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1)
  if s!=4:
   hh,tf=box_hit(a,b);hh&=live;fb+=int(hh.sum());affected|=hh
   if np.any(hh) and len(out['witnesses'])<8:
    k=int(np.flatnonzero(hh)[0]);out['witnesses'].append({'file':str(p),'blocker':'unexpected_fold_body','segment_after_surface_index':s,'ray_index':k,'fraction':float(tf[k]),'original_final_CCD_weight':float(w[k,-1])})
  if s<5:
   seg=b-a;den=seg@dn;tt=np.divide((cc-a)@dn,den,out=np.full(len(w),np.nan),where=np.abs(den)>1e-14);hit=a+tt[:,None]*seg;du=(hit-cc)@cu;dv=(hit-cc)@cv;hh=live&np.isfinite(tt)&(tt>1e-8)&(tt<1-1e-8)&(np.abs(du)<=half[0])&(np.abs(dv)<=half[1]);dc+=int(hh.sum());affected|=hh
   if np.any(hh) and len(out['witnesses'])<8:
    k=int(np.flatnonzero(hh)[0]);out['witnesses'].append({'file':str(p),'blocker':'early_CCD_plane','segment_after_surface_index':s,'ray_index':k,'fraction':float(tt[k]),'original_final_CCD_weight':float(w[k,-1])})
 impact=int((affected&(w[:,-1]>0)).sum());out['totals']['unexpected_fold_body_segment_hits']+=fb;out['totals']['early_CCD_plane_segment_hits']+=dc;out['totals']['final_CCD_ray_conditions_affected']+=impact
 out['conditions'].append({'file':str(p),'raw_sha256':c['raw_sha256'],'fold_body_hits':fb,'early_CCD_hits':dc,'final_CCD_rays_affected':impact})
 if j%300==0:print(json.dumps({'C_occlusion_checked':j,'elapsed_s':time.time()-t,'totals':out['totals']}),flush=True)
out['elapsed_s']=time.time()-t;(B/'review/route_C_fold_occlusion_independent_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'conditions':len(out['conditions']),'totals':out['totals'],'witnesses':out['witnesses'],'elapsed_s':out['elapsed_s']},ensure_ascii=False,indent=2),flush=True)
