"""Produce figures and numerical 2x/4x comparisons from saved arrays."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
with np.load(root/'native_refine/trim_8x.npz') as z:w=z['wavelength_nm'];obs=z['observed'];point=z['predicted'];mask=z['fit_mask']
with np.load(root/'finite_scan_v2/finite_scan_arrays.npz') as z:fin=z['updated'];initial=z['initial']
with np.load(root/'finite_scan_4x/comparison_arrays.npz') as z:fin4=z['updated_4x']
assert obs.shape==(5,53334);d=fin4-fin
result={'finite_2x_vs_4x_full_rms':np.sqrt(np.mean(d*d,axis=1)).tolist(),'finite_2x_vs_4x_full_max_abs':np.max(abs(d),axis=1).tolist(),'finite_2x_vs_4x_trim_rms':np.sqrt(np.mean(d[:,mask]**2,axis=1)).tolist(),'finite_2x_vs_4x_trim_max_abs':np.max(abs(d[:,mask]),axis=1).tolist(),'finite_2x_trim_residual_rms':np.sqrt(np.mean((fin[:,mask]-obs[:,mask])**2,axis=1)).tolist(),'finite_4x_trim_residual_rms':np.sqrt(np.mean((fin4[:,mask]-obs[:,mask])**2,axis=1)).tolist()}
(out/'numerical_comparison.json').write_text(json.dumps(result,indent=2),encoding='utf8')
fig,axes=plt.subplots(5,2,figsize=(13,12),sharex='col',constrained_layout=True)
for i in range(5):
 sel=(w>399)&(w<401);order=np.argsort(w[sel]);axes[i,0].plot(w[sel][order],obs[i,sel][order],label='observed 8x',lw=.8);axes[i,0].plot(w[sel][order],fin[i,sel][order],label='2x FTS',lw=.7);axes[i,0].set_ylabel(f'ROI {i}');
 ids=np.arange(0,len(w),8);axes[i,1].plot(w[ids],(point-obs)[i,ids],lw=.55,label='point model');axes[i,1].plot(w[ids],(fin-obs)[i,ids],lw=.55,label='2x FTS');axes[i,1].axhline(0,color='black',lw=.3)
axes[0,0].legend(fontsize=8);axes[0,1].legend(fontsize=8);axes[-1,0].set_xlabel('Wavelength (nm)');axes[-1,1].set_xlabel('Wavelength (nm)');axes[0,0].set_title('Full-grid data: local 399–401 nm');axes[0,1].set_title('Residuals: prediction − observed');fig.savefig(out/'native_fts_residuals.png',dpi=180);plt.close(fig);print(json.dumps(result,indent=2))
