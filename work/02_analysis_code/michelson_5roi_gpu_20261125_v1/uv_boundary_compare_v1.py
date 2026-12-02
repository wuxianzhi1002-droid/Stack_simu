"""Compare two local spectral support choices without changing inputs."""
from pathlib import Path
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';O=R/'uv_boundary_compare_01';folders=[R/'uv_local_fts_recovery_04',R/'uv_local_fts_recovery_05']
if O.exists():raise FileExistsError(O)
z=[np.load(q/'data.npz') for q in folders];rep=[json.loads((q/'report.json').read_text()) for q in folders];f=z[0]['rfft_frequency_m_inv'];assert np.array_equal(f,z[1]['rfft_frequency_m_inv']);wl=np.divide(1e9,f,out=np.full_like(f,np.inf),where=f>0);sel=(wl>=200)&(wl<=200.25);idx=np.flatnonzero(sel);idx=idx[np.argsort(wl[idx])];fig,axes=plt.subplots(2,2,figsize=(12,7),sharex=True)
for row,kind in enumerate(('sample','reference')):
 for col,j in enumerate((0,1)):
  a=abs(z[j][f'{kind}_spectrum_2x'][0]);b=abs(z[j][f'{kind}_spectrum_4x'][0]);scale=max(np.max(b[idx]),1e-300);axes[row,col].plot(wl[idx],a[idx]/scale,label='2x frequency grid',lw=.8);axes[row,col].plot(wl[idx],b[idx]/scale,label='4x frequency grid',lw=.8);axes[row,col].set(title=('200 nm hard cutoff' if j==0 else '199.854 nm guard support'),ylabel=kind+' / local peak');axes[row,col].grid(alpha=.2)
for a in axes[-1]:a.set_xlabel('wavelength (nm)')
axes[0,0].legend(fontsize=8);fig.suptitle('Nominal weighted local UV control, ROI 0; no absolute SNR');fig.tight_layout();O.mkdir();fig.savefig(O/'uv_boundary_grid_comparison.png',dpi=160);fig.savefig(O/'uv_boundary_grid_comparison.svg');plt.close(fig)
summary={'scope':'Same local physical knots and nominal instrument weight; only short-wavelength support boundary changes. Both cases still have an artificial hard upper boundary at 209nm outside the displayed 200–204nm band. 2x/4x frequency integration, 80nm OPD sampling.','results':[]}
for q,r in zip(folders,rep):
 m=r['integration_checks'];summary['results'].append({'input':str(q.relative_to(ROOT)).replace(chr(92),'/'),'support_nm':r['band_nm'],'source_hash':r['instrument_sha256'],'sample_target_error_max':max(m['sample_target_band_spectrum_grid_difference_normalized']),'reference_target_error_max':max(m['reference_target_band_spectrum_grid_difference_normalized']),'ratio_error_max':max(m['ratio_max_abs_per_channel'])})
(O/'report.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
