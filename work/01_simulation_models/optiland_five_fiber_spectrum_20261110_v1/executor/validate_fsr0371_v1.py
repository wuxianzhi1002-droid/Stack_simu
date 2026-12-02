from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('native_kernel_v2',OUT/'run_native_kernel_v2.py');k=importlib.util.module_from_spec(spec);sys.modules[spec.name]=k;spec.loader.exec_module(k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 base,inputs,ac=k.load_frozen();ctx=k.model_inputs(base,ac);P,Dp,mat,F,intervals,faces,cam,D=ctx
 core=k.disk(4,8,.01);pupil=k.disk(2,24,12.5);w0=1/(len(core)*len(pupil));rows=[];save=[];t0=time.time()
 for oi,it in enumerate(intervals,1):
  m=int(it['m']);lo=float(it['lo']);hi=float(it['hi']);lam=lo+.371*(hi-lo)
  path=OUT/'raw'/f'native_kernel_m{m:03d}_v2.npz'
  z=np.load(path);nodes=z['wavelength_nm'].astype(float);uv=z['ccd_uv_mm'];weights=z['weight_by_surface'];
  pred_uv=PchipInterpolator(nodes,uv,axis=0)(lam)
  pred_w=PchipInterpolator(nodes,weights,axis=0)(lam)
  exact=k.trace_one(P,Dp,mat,F,intervals,faces,cam,D,m,lam,core,pupil,w0)
  exact_uv=exact['ccd_uv_mm'];duv=pred_uv-exact_uv;err=np.linalg.norm(duv,axis=1)/(float(D['pixel_um'])/1000)
  alive_exact=exact['weight_by_surface'][:,-1]>0;alive_pred=pred_w[:,-1]>(w0*.5);same=alive_exact==alive_pred
  ppix=np.floor(pred_uv[:,0]/(float(D['pixel_um'])/1000)+D['pixels'][0]/2).astype(int);ppiy=np.floor(pred_uv[:,1]/(float(D['pixel_um'])/1000)+D['pixels'][1]/2).astype(int);epix=exact['pixel_index'][:,0];epiy=exact['pixel_index'][:,1]
  valid=alive_exact&exact['ccd_inside'];pixmis=(ppix!=epix)|(ppiy!=epiy)
  rows.append({'order':m,'fsr_nm':[lo,hi],'test_fraction':.371,'test_wavelength_nm':lam,'native_rays':len(err),'uv_error_median_pixel':float(np.median(err)),'uv_error_p95_pixel':float(np.quantile(err,.95)),'uv_error_max_pixel':float(err.max()),'valid_ray_pixel_mismatch_fraction':float(pixmis[valid].mean()) if valid.any() else None,'alive_state_mismatch_count':int((~same).sum()),'alive_test_weighted_fraction':float(exact['weight_by_surface'][:,-1].sum()/5),'exact_preccd_obstruction_count':int(exact['preccd_obstruction'].sum()),'exact_prism_return_count':int(exact['return_prism'].sum())})
  save.append({'order':np.full(len(err),m,np.int16),'lambda_nm':np.full(len(err),lam,np.float64),'fiber_id':np.repeat(np.arange(1,6,dtype=np.int8),len(core)*len(pupil)),'ray_id':np.arange(len(err),dtype=np.int32),'exact_uv_mm':exact_uv.astype(np.float32),'predicted_uv_mm':pred_uv.astype(np.float32),'exact_weight_by_surface':exact['weight_by_surface'].astype(np.float32),'predicted_weight_by_surface':pred_w.astype(np.float32),'exact_inside':exact['ccd_inside'],'exact_preccd_obstruction':exact['preccd_obstruction'],'exact_prism_return':exact['return_prism']})
  if oi%8==0:print(json.dumps({'completed_orders':oi,'total':len(intervals),'last_order':m,'max_p95_px':max(x['uv_error_p95_pixel'] for x in rows)}),flush=True)
 arrays={name:np.concatenate([q[name] for q in save],axis=0) for name in save[0]}
 raw=OUT/'raw'/'fsr0371_native_holdout_v1.npz';np.savez_compressed(raw,**arrays)
 worst=max(rows,key=lambda x:x['uv_error_p95_pixel']);summary={'task_id':base['task_id'],'stage':'independent_fsr0371_native_holdout','status':'PASS_COORDINATE_INTERPOLATION_SCREEN' if worst['uv_error_p95_pixel']<=.1 and all(x['alive_state_mismatch_count']==0 for x in rows) else 'NEEDS_LOCAL_REFINEMENT','orders':len(rows),'native_ray_histories':sum(x['native_rays'] for x in rows),'test_fraction':.371,'per_order':rows,'worst_p95_order':worst['order'],'worst_p95_pixel':worst['uv_error_p95_pixel'],'criteria_predeclared':{'p95_position_error_px_max':.1,'alive_state_mismatches':0},'raw_path':str(raw.relative_to(ROOT)).replace('\\','/'),'raw_sha256':sha(raw),'elapsed_seconds':time.time()-t0,'scope':'Native test rays at one non-anchor FSR position/order; not dense wavelength convergence or scientific resolution.'}
 (OUT/'checkpoints'/'fsr0371_native_holdout_v1.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps({'status':summary['status'],'native_ray_histories':summary['native_ray_histories'],'worst':worst,'elapsed':summary['elapsed_seconds'],'raw_sha':summary['raw_sha256']},indent=2),flush=True)
if __name__=='__main__':main()
