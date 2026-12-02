from pathlib import Path
import json,hashlib
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent;OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a'

def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def plane(x,D):
 n0=np.array(D['normal_design']);u0=np.array(D['main_axis_design']);v0=np.array(D['cross_axis_design']);n=unit(n0+np.tan(np.radians(x[1]))*u0+np.tan(np.radians(x[2]))*v0);u=unit(u0-np.dot(u0,n)*n);v=unit(v0-np.dot(v0,n)*n-np.dot(v0,u)*u);c=np.array(D['center_design_mm'])+x[0]*n0;return c,n,u,v

def spots(x,D,P,L):
 c,n,u,v=plane(x,D);den=L@n;t=((c-P)@n)/den;hit=P+t[...,None]*L;uv=np.stack([(hit-c)@u,(hit-c)@v],axis=-1);return uv,t

def stats(uv,idx):
 a=uv[idx];cent=a.mean(1,keepdims=True);r=a-cent;rms=np.sqrt(np.mean(np.sum(r*r,axis=2),axis=1));width=np.ptp(a,axis=1);return {'groups':len(a),'mean_point_RMS_um':float(np.mean(rms)*1000),'max_point_RMS_um':float(np.max(rms)*1000),'max_u_width_um':float(np.max(width[:,0])*1000),'max_v_width_um':float(np.max(width[:,1])*1000),'median_u_width_um':float(np.median(width[:,0])*1000),'median_v_width_um':float(np.median(width[:,1])*1000)}

def main():
 cfg=json.loads((OLD/'effective_config_v2.json').read_text());D=cfg['actual_native_geometry']['single60']['camera_detector']['D'];P=[];L=[];meta=[];hashes={}
 for m in [44,45,46,66,90,131]:
  path=OLD/'raw'/f'single60_m{m:03d}_native.npz';hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest();z=np.load(path)
  for li in range(9):
   for fi in range(5):
    rid=li*5*112*40+fi*112*40+np.arange(24);assert np.all(z['stage_alive'][rid,-2]);P.append(z['stage_position_design_mm'][rid,-2]);L.append(z['stage_direction_design_lmn'][rid,-2]);meta.append({'order':m,'lambda_index':li,'lambda_nm':float(z['wavelengths_nm'][li]),'fiber_id':fi+1,'core_unique_index':0,'source_scaled_duv_mm':z['source_field_scaled_duv_mm'][rid[0]].tolist()})
 P=np.array(P);L=np.array(L);train=np.array([q['lambda_index']%2==0 for q in meta]);test=~train
 def fun(x):
  uv,t=spots(x,D,P[train],L[train]);r=uv-uv.mean(1,keepdims=True);return r.ravel()
 fit=least_squares(fun,[0,0,0],bounds=([-10,-8,-8],[10,8,8]),xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=160)
 x=fit.x;uv0,t0=spots(np.zeros(3),D,P,L);uv,t=spots(x,D,P,L);assert np.all(t>0);c,n,u,v=plane(x,D)
 n0=np.array(D['normal_design']);u0=np.array(D['main_axis_design']);v0=np.array(D['cross_axis_design']);slope=np.stack([(L@u0)/(L@n0),(L@v0)/(L@n0)],axis=-1);dc=uv0-uv0.mean(1,keepdims=True);sc=slope-slope.mean(1,keepdims=True);A=np.sum(sc*sc,axis=1);B=np.sum(dc*sc,axis=1);local=-B/A;rows=[]
 for i,q in enumerate(meta):rows.append({**q,'local_optimum_shift_u_mm':float(local[i,0]),'local_optimum_shift_v_mm':float(local[i,1]),'baseline_point_width_uv_um':(np.ptp(uv0[i],axis=0)*1000).tolist(),'fit_point_width_uv_um':(np.ptp(uv[i],axis=0)*1000).tolist()})
 out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','scope':'Independent common flat-focus-plane fit using saved native post-OAP rays; optical surfaces unchanged, no new native trace. One actual core sample per fiber, 24 interior pupil points, six orders x9 lambdas x5 fibers. Local image-quality diagnostic only; no core/pupil convergence or 5-spectrum separation pass.','raw_hashes':hashes,'old_effective_config_sha256':hashlib.sha256((OLD/'effective_config_v2.json').read_bytes()).hexdigest(),'native_rays_reused':len(meta)*24,'new_native_rays':0,'optimization':{'fit_lambda_indices':[0,2,4,6,8],'heldout_lambda_indices':[1,3,5,7],'parameter_names':['normal_shift_mm','tilt_toward_main_deg','tilt_toward_cross_deg'],'bounds':[[-10,-8,-8],[10,8,8]],'x':x.tolist(),'success':bool(fit.success),'nfev':fit.nfev,'cost':float(fit.cost)},'baseline_train':stats(uv0,train),'baseline_heldout':stats(uv0,test),'fit_train':stats(uv,train),'fit_heldout':stats(uv,test),'new_plane':{'center_design_mm':c.tolist(),'normal_design':n.tolist(),'main_axis_design':u.tolist(),'cross_axis_design':v.tolist()},'local_u_best_shift_range_mm':[float(local[:,0].min()),float(local[:,0].max())],'local_v_best_shift_range_mm':[float(local[:,1].min()),float(local[:,1].max())],'rows':rows}
 (OUT/'common_focus_plane_fit_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8');np.savez_compressed(OUT/'common_focus_plane_fit_samples.npz',post_OAP_position_mm=P,post_OAP_direction=L,train=train,baseline_uv_mm=uv0,fit_uv_mm=uv)
 print(json.dumps({k:v for k,v in out.items() if k not in ['rows','raw_hashes','new_plane']},indent=2))
if __name__=='__main__':main()
