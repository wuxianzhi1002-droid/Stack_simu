from __future__ import annotations
import csv,hashlib,importlib.util,json,os,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
ROOT=Path.cwd().resolve();BASE=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor';ENGINE=BASE/'route_c_engine_v15.py';CK=BASE/'checkpoints/fullband_camera_fold_v2';RAW=BASE/'raw/fullband_camera_fold_v2';OUT=BASE/'results/fold_occlusion_overlay_v1';OUT.mkdir(parents=True,exist_ok=True);OVOUT=BASE/'raw/fold_occlusion_overlay_v1';OVOUT.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('route_c_engine_v15',ENGINE);E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E);ctx=E.context(200.,camera_fold=True);fold=ctx['camera_fold'];n=E.unit(fold['normal_design']);ref=np.array([1.,0.,0.]) if abs(n[0])<.8 else np.array([0.,1.,0.]);u0=E.unit(np.cross(ref,n));v0=E.unit(np.cross(n,u0));ang=np.deg2rad(fold['aperture_rotation_deg']);fu=np.cos(ang)*u0+np.sin(ang)*v0;fv=-np.sin(ang)*u0+np.cos(ang)*v0;B=np.column_stack([fu,fv,n]);center=np.asarray(fold['center_design_mm']);D=ctx['detector'];cc=np.asarray(D['center_design_mm']);dn=E.unit(D['normal_design']);cu=E.unit(D['main_axis_design']);cv=E.unit(D['cross_axis_design']);half=np.asarray(D['pixels'])*D['pixel_um']/2000.
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def box_hit(a,b):
 x=(a-center)@B;dx=(b-a)@B;lo=np.array([-75.,-75.,0.]);hi=np.array([75.,75.,8.]);t0=np.zeros(len(a));t1=np.ones(len(a));ok=np.isfinite(x).all(axis=1)&np.isfinite(dx).all(axis=1)
 for k in range(3):
  par=np.abs(dx[:,k])<1e-14;ok &= ~(par&((x[:,k]<lo[k]-1e-7)|(x[:,k]>hi[k]+1e-7)));l=np.divide(lo[k]-x[:,k],dx[:,k],out=np.full(len(a),-np.inf),where=~par);h=np.divide(hi[k]-x[:,k],dx[:,k],out=np.full(len(a),np.inf),where=~par);tl=np.minimum(l,h);th=np.maximum(l,h);tl[par]=-np.inf;th[par]=np.inf;t0=np.maximum(t0,tl);t1=np.minimum(t1,th)
 return ok&(t0<t1-1e-10)&(t0<1-1e-8)&(t1>1e-8),t0
def plane_hit(a,b):
 x=(a-center)@B;dx=(b-a)@B;t=np.divide(-x[:,2],dx[:,2],out=np.full(len(a),np.nan),where=np.abs(dx[:,2])>1e-14);p=x+t[:,None]*dx;hit=np.isfinite(t)&(t>1e-8)&(t<1-1e-8)&(np.abs(p[:,0])<=75+1e-8)&(np.abs(p[:,1])<=75+1e-8);return hit,t,p[:,:2]
cks=sorted(CK.glob('m*_node*.json'))
if len(cks)!=1496: raise RuntimeError(f'checkpoint count {len(cks)}')
rows=[];segs=[];per_f={f:{'input_full_source_band_fraction':0.,'formal_CCD_band_fraction':0.,'preempted_CCD_band_fraction':0.,'remaining_intended_CCD_band_fraction':0.} for f in range(1,6)};tot={'histories':0,'body_intersections':0,'plane_intersections':0,'early_ccd_intersections':0,'formal_ccd_positive':0,'formal_ccd_rays_preempted':0,'formal_ccd_weight_band_fraction':0.,'preempted_weight_band_fraction':0.,'remaining_intended_weight_band_fraction':0.};witnesses=[];tic=time.time()
with threadpool_limits(limits=1):
 for ci,ck in enumerate(cks,1):
  c=json.loads(ck.read_text(encoding='utf-8'));raw=ROOT/c['raw_file']
  if not raw.is_file() or raw.stat().st_size!=c['raw_bytes'] or sha(raw)!=c['raw_sha256']: raise RuntimeError(f'raw hash mismatch {raw}')
  with np.load(raw,allow_pickle=False) as z:
   pos=z['position_design_mm'];W=z['weight_by_surface'];fid=z['fiber_id'];rid=z['ray_id'];full=z['full_NA_input_weight'];N=len(fid);final=W[:,-1]>0;body=np.zeros((N,7),bool);plane=np.zeros((N,7),bool);pt=np.full((N,7),np.nan);pu=np.full((N,7,2),np.nan);early=np.zeros((N,7),bool)
   for s in range(pos.shape[1]-1):
    a=pos[:,s];b=pos[:,s+1];live=(W[:,s]>0)&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1)
    if s!=4:
     bh,_=box_hit(a,b);body[:,s]=bh&live;ph,t,u=plane_hit(a,b);plane[:,s]=ph&live;pt[:,s]=np.where(plane[:,s],t,np.nan);pu[:,s]=np.where(plane[:,s,None],u,np.nan)
    if s<5:
     seg=b-a;den=seg@dn;tc=np.divide((cc-a)@dn,den,out=np.full(N,np.nan),where=np.abs(den)>1e-14);pccd=a+tc[:,None]*seg;du=(pccd-cc)@cu;dv=(pccd-cc)@cv;early[:,s]=live&np.isfinite(tc)&(tc>1e-8)&(tc<1-1e-8)&(np.abs(du)<=half[0])&(np.abs(dv)<=half[1])
   obstruct=np.any(body|plane,axis=1);earlyany=np.any(early,axis=1);preempt=final&(obstruct|earlyany);corr=W.copy();first=np.full(N,-1,np.int8);anyhit=body|plane
   if anyhit.any(): first[anyhit]=np.argmax(anyhit[anyhit],axis=1).astype(np.int8)
   for s in range(7):
    mm=first==s
    if mm.any(): corr[mm,s+1:]=0.
   for s in range(5):
    mm=early[:,s]&~obstruct
    if mm.any(): corr[mm,s+1:]=0.
   removed=np.where(preempt,W[:,-1],0.);remaining=np.where(~(obstruct|earlyany),W[:,-1],0.)
   m=int(c['order']);node=int(ck.stem.split('_node')[1]);lam=float(c['wavelength_nm']);iv=next(q for q in ctx['intervals'] if int(q['m'])==m);dw=(iv['hi']-iv['lo'])/17.
   row={'order':m,'node':node,'wavelength_nm':lam,'raw_sha256':c['raw_sha256'],'histories':N,'original_CCD_positive_rays':int(final.sum()),'body_segment_intersections':int(body.sum()),'thin_plane_intersections':int(plane.sum()),'early_CCD_intersections':int(early.sum()),'formal_CCD_rays_preempted':int(preempt.sum()),'formal_CCD_weight':float(W[:,-1].sum()),'preempted_CCD_weight':float(removed.sum()),'remaining_intended_CCD_weight':float(remaining.sum()),'delta_lambda_nm':dw}
   rows.append(row);tot['histories']+=N;tot['body_intersections']+=int(body.sum());tot['plane_intersections']+=int(plane.sum());tot['early_ccd_intersections']+=int(early.sum());tot['formal_ccd_positive']+=int(final.sum());tot['formal_ccd_rays_preempted']+=int(preempt.sum());tot['formal_ccd_weight_band_fraction']+=float(W[:,-1].sum())*dw/400.;tot['preempted_weight_band_fraction']+=float(removed.sum())*dw/400.;tot['remaining_intended_weight_band_fraction']+=float(remaining.sum())*dw/400.
   for f in range(1,6):
    ss=fid==f;per_f[f]['input_full_source_band_fraction']+=float(full[ss].sum())*dw/400.;per_f[f]['formal_CCD_band_fraction']+=float(W[ss,-1].sum())*dw/400.;per_f[f]['preempted_CCD_band_fraction']+=float(removed[ss].sum())*dw/400.;per_f[f]['remaining_intended_CCD_band_fraction']+=float(remaining[ss].sum())*dw/400.
   segrow={'order':m,'node':node,'wavelength_nm':lam}
   for s in range(7): segrow[f'segment_{s}_body']=int(body[:,s].sum());segrow[f'segment_{s}_plane']=int(plane[:,s].sum());segrow[f'segment_{s}_earlyCCD']=int(early[:,s].sum())
   segs.append(segrow)
   ov=OVOUT/f'fold_overlay_m{m:03d}_node{node:02d}_v1.npz';np.savez_compressed(ov,order=np.int16(m),node=np.int8(node),wavelength_nm=np.float64(lam),ray_id=rid,first_unexpected_segment=first,body_hit_by_segment=body,thin_surface_hit_by_segment=plane,thin_surface_t_by_segment=pt,thin_surface_uv_by_segment=pu,early_CCD_hit_by_segment=early,formal_CCD_positive=final,preempted_CCD_positive=preempt,corrected_weight_by_surface=corr,corrected_CCD_inside=z['ccd_inside']&~(obstruct|earlyany))
   if len(witnesses)<12:
    for s in range(7):
     jj=np.flatnonzero(preempt&(first==s))
     if jj.size:
      k=int(jj[0]);witnesses.append({'order':m,'node':node,'wavelength_nm':lam,'ray_index':k,'ray_id':int(rid[k]),'fiber_id':int(fid[k]),'segment_index':s,'body_intersection':bool(body[k,s]),'thin_surface_intersection':bool(plane[k,s]),'body_entry_parameter':None,'thin_surface_t':float(pt[k,s]) if plane[k,s] else None,'thin_surface_uv_mm':pu[k,s].tolist() if plane[k,s] else None,'formal_CCD_weight':float(W[k,-1])});break
  if ci%250==0: print(json.dumps({'conditions':ci,'elapsed_s':time.time()-tic,'preempted':tot['formal_ccd_rays_preempted']}),flush=True)
with (OUT/'route_c_fold_occlusion_per_condition_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (OUT/'route_c_fold_occlusion_segment_counts_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(segs[0]));w.writeheader();w.writerows(segs)
s={'task_id':E.TASK_ID,'scope':'post-trace global overlay: finite 150x150x8 mm OBB backing and thin reflective plane; intended OAP-to-fold segment excluded; no retrace. Formal raw preserved unchanged.','engine_sha256':sha(ENGINE),'condition_count':len(rows),'total_histories':tot['histories'],'fold_geometry':{'clear_aperture_mm':[150,150],'thickness_mm':8,'body_normal_depth_mm':[0,8],'plane_center_design_mm':center.tolist(),'normal_design':n.tolist(),'basis_u_design':fu.tolist(),'basis_v_design':fv.tolist()},'totals':tot,'per_fiber_band_integral':per_f,'witnesses':witnesses,'overlay_raw_dir':str(OVOUT.relative_to(ROOT)),'elapsed_s':time.time()-tic}
(OUT/'route_c_fold_occlusion_summary_v1.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(s,indent=2,ensure_ascii=False),flush=True)
