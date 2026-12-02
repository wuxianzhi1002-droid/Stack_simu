"""Assess sealed factorized approximation, including synthetic same-model control."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
source=Path(__file__).with_name('blind_fit_v2.py').read_text(encoding='utf8').split('# Data-driven bounded period scan')[0]
exec(compile(source,'blind_model_prefix','exec'))
fit=Path(sys.argv[2]);assert hashlib.sha256(fit.read_bytes()).hexdigest()=='18c43aa289164e0073b003dddcf2f6a2dd2e0c5b8e0f38fd605ac3aa1ec5edc7'
rec=json.loads(fit.read_text());best=min(rec['runs'],key=lambda v:v['rmse']);p=np.array(best['result']);x=p/scale;prediction=pred(p);res=prediction-y
steps=np.array([1e-4,1e-4,1e-4,1e-4,1e-4,1e-4,1e-4]);jac=np.column_stack([(residual(x+np.eye(7)[j]*steps[j])-residual(x-np.eye(7)[j]*steps[j]))/(2*steps[j]) for j in range(7)])
_,sing,V=np.linalg.svd(jac,full_matrices=False);cov=np.linalg.pinv(jac.T@jac,rcond=1e-14);corr=cov/np.sqrt(np.outer(np.diag(cov),np.diag(cov)))
# Independent deliberately nonnominal same-model synthetic; noiseless, local start offset, no truth from production.
synthetic=np.array([97.83,-.0023,.0031,26.4,14.2,45.2,34.8]);target=pred(synthetic);start=synthetic+np.array([.006,.001,-.001,2,-2,2,-2]);fit_syn=least_squares(lambda z:(pred(z*scale)-target).ravel(),start/scale,bounds=(lo/scale,hi/scale),max_nfev=80,xtol=1e-11,ftol=1e-11,gtol=1e-11)
# Leave one ROI out, initialized at sealed best; local stability only.
abl=[]
for channel in range(5):
 keep=np.arange(5)!=channel;r=least_squares(lambda z:(pred(z*scale)[keep]-y[keep]).ravel(),x,bounds=(lo/scale,hi/scale),max_nfev=35)
 abl.append({'omitted_roi':channel,'parameters':(r.x*scale).tolist(),'status':int(r.status),'nfev':r.nfev,'heldout_rmse':float(np.sqrt(np.mean((pred(r.x*scale)[channel]-y[channel])**2)))})
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(12,8),constrained_layout=True)
for i in range(5):ax[0].plot(w,y[i],lw=.5,label=f'ROI {i} observed');ax[0].plot(w,prediction[i],lw=.5,alpha=.7,ls='--');ax[1].plot(w,res[i],lw=.6,label=f'ROI {i}')
ax[0].legend(ncol=3,fontsize=7);ax[0].set_ylabel('Ratio');ax[1].set_ylabel('model - observed');ax[1].set_xlabel('Wavelength (nm)');ax[1].legend(ncol=5);fig.savefig(out/'fit_residual.png',dpi=180)
results={'scope':'Pointwise factorized real TMM approximation, no finite OPD response. Synthetic is same-model inverse crime, not validation against independent spatial forward.','best':best,'per_roi_rmse':np.sqrt(np.mean(res*res,axis=1)).tolist(),'jacobian_scaled_singular_values':sing.tolist(),'jacobian_scale':scale.tolist(),'correlation':corr.tolist(),'weakest_scaled_right_singular_vector':V[-1].tolist(),'synthetic':{'truth':synthetic.tolist(),'start':start.tolist(),'estimate':(fit_syn.x*scale).tolist(),'max_abs_residual':float(np.max(abs(fit_syn.fun))),'nfev':fit_syn.nfev,'status':int(fit_syn.status)},'roi_ablation':abl}
(out/'assessment.json').write_text(json.dumps(results,indent=2),encoding='utf8');np.savez_compressed(out/'assessment_arrays.npz',wavelength_nm=w,observed=y,prediction=prediction,residual=res,jacobian_scaled=jac)
print(json.dumps(results,indent=2))
