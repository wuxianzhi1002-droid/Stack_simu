"""Full native grid: pointwise model, three masks/data sets; sealed blind fit as local start."""
import sys,json,hashlib,time
from pathlib import Path
import numpy as np
src=Path(__file__).with_name('blind_fit_v2.py').read_text(encoding='utf8').split('# Data-driven bounded period scan')[0].replace('(wave>=220) & (wave<=598)','(wave>=200) & (wave<=600)').replace('[::32]','')
exec(compile(src,'blind_model','exec'))
fit=Path(sys.argv[2]); expected='18c43aa289164e0073b003dddcf2f6a2dd2e0c5b8e0f38fd605ac3aa1ec5edc7'; assert hashlib.sha256(fit.read_bytes()).hexdigest()==expected
best=min(json.loads(fit.read_text())['runs'],key=lambda r:r['rmse']);x=np.array(best['result'])/scale
with np.load(root/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/recovery_guard/data.npz') as a: old=a['ratio_phase_calibrated_4x'][:,ix].copy()
rows=[];t=time.time()
for name,target,mask in [('full_8x',y,np.ones(len(w),bool)),('trim_8x',y,(w>=220)&(w<=598)),('trim_archive_4x',old,(w>=220)&(w<=598))]:
 hist=[]
 def fun(z):
  v=(pred(z*scale)[:,mask]-target[:,mask]).ravel();hist.append({'parameters':(z*scale).tolist(),'rmse':float(np.sqrt(np.mean(v*v)))});return v
 r=least_squares(fun,x,bounds=(lo/scale,hi/scale),max_nfev=20,ftol=1e-9,xtol=1e-9,gtol=1e-9)
 predicted=pred(r.x*scale);res=predicted-target
 rows.append({'name':name,'parameters':(r.x*scale).tolist(),'rmse':float(np.sqrt(np.mean(r.fun**2))),'per_roi_rmse':np.sqrt(np.mean(res[:,mask]**2,axis=1)).tolist(),'status':int(r.status),'message':r.message,'nfev':int(r.nfev),'njev':int(r.njev),'n_per_roi':int(mask.sum()),'evaluations':hist})
 np.savez_compressed(out/(name+'.npz'),wavelength_nm=w,frequency_m_inv=freq[ix],observed=target,predicted=predicted,residual=res,fit_mask=mask)
 (out/'results.json').write_text(json.dumps({'sealed_initial_sha256':expected,'results':rows,'elapsed_s':time.time()-t},indent=2),encoding='utf8');print(name,json.dumps({k:v for k,v in rows[-1].items() if k!='evaluations'}),flush=True)
