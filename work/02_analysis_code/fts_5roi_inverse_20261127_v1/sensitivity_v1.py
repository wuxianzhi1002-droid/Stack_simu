"""Full-band and archived-grid local sensitivity initialized from sealed blind result."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
src=Path(__file__).with_name('blind_fit_v2.py').read_text(encoding='utf8').split('# Data-driven bounded period scan')[0].replace('(wave>=220) & (wave<=598)','(wave>=200) & (wave<=600)')
exec(compile(src,'model','exec'))
fit=Path(sys.argv[2]);assert hashlib.sha256(fit.read_bytes()).hexdigest()=='18c43aa289164e0073b003dddcf2f6a2dd2e0c5b8e0f38fd605ac3aa1ec5edc7'
best=min(json.loads(fit.read_text())['runs'],key=lambda r:r['rmse']); x=np.array(best['result'])/scale
with np.load(root/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01/recovery_guard/data.npz') as a: old=a['ratio_phase_calibrated_4x'][:,ix]
rows=[]
for name,target,mask in [('full_8x',y,np.ones(len(w),bool)),('trim_8x',y,(w>=220)&(w<=598)),('trim_archive_4x',old,(w>=220)&(w<=598))]:
 r=least_squares(lambda z:(pred(z*scale)[:,mask]-target[:,mask]).ravel(),x,bounds=(lo/scale,hi/scale),max_nfev=40)
 rows.append({'name':name,'parameters':(r.x*scale).tolist(),'rmse':float(np.sqrt(np.mean(r.fun**2))),'per_roi_rmse':np.sqrt(np.mean(r.fun.reshape(5,-1)**2,axis=1)).tolist(),'status':int(r.status),'nfev':int(r.nfev)})
(out/'sensitivity.json').write_text(json.dumps(rows,indent=2),encoding='utf8');print(json.dumps(rows,indent=2))
