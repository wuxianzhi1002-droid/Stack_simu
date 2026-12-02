"""Five individual channel figures from raw and guard FFT engineering arrays."""
from pathlib import Path
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';O=R/'figures_channels_01'
if O.exists():raise FileExistsError(O)
a=np.load(R/'raw_spectrum_fullband_01/data.npz');z=np.load(R/'recovery_guard/data.npz');w=a['wavelength_nm'];f=z['rfft_frequency_m_inv'];wf=np.divide(1e9,f,out=np.full_like(f,np.inf),where=f>0);mask=(wf>=200)&(wf<=600);order=np.argsort(wf[mask]);wf=wf[mask][order];rr=z['ratio_phase_calibrated_4x'][:,mask][:,order];raw=a['sample_over_pec_arm_a'];O.mkdir();fig,axes=plt.subplots(5,2,figsize=(14,15))
for i in range(5):
 ax=axes[i,0]; bins=np.linspace(200,600,801);xx=[];rawlo=[];rawhi=[];fflo=[];ffhi=[]
 for left,right in zip(bins[:-1],bins[1:]):
  x=(w>=left)&(w<right);y=(wf>=left)&(wf<right)&np.isfinite(rr[i]);
  if x.any() and y.any():xx.append((left+right)/2);rawlo.append(np.nanmin(raw[x,i]));rawhi.append(np.nanmax(raw[x,i]));fflo.append(np.nanmin(rr[i,y]));ffhi.append(np.nanmax(rr[i,y]))
 ax.fill_between(xx,rawlo,rawhi,color='#3083aa',alpha=.4,label='raw arm A / PEC arm A');ax.fill_between(xx,fflo,ffhi,color='#df743a',alpha=.4,label='FTS PEC phase ratio');ax.set(ylabel=f'ROI {i}  ratio',xlim=(200,600));ax.grid(alpha=.2)
 ax=axes[i,1];sel=(w>=399)&(w<=401);q=(wf>=399)&(wf<=401);ax.plot(w[sel],raw[sel,i],color='#147cb4',lw=.8,label='raw arm A / PEC arm A');ax.plot(wf[q],rr[i,q],color='#d56329',lw=.8,label='FTS PEC phase ratio');ax.set(xlim=(399,401));ax.grid(alpha=.2)
axes[0,0].legend(fontsize=8);axes[0,1].legend(fontsize=8);axes[-1,0].set_xlabel('wavelength (nm), extrema per 0.5 nm display bin');axes[-1,1].set_xlabel('wavelength (nm)');fig.suptitle('Five channels: raw diagnostic and finite-scan recovered ratio',fontsize=14);fig.tight_layout(rect=(0,0,1,.98));fig.savefig(O/'raw_and_recovered_ratio.png',dpi=160);fig.savefig(O/'raw_and_recovered_ratio.svg');plt.close(fig)
fig,axes=plt.subplots(5,2,figsize=(14,14),sharex=True)
for i in range(5):
 for j,(key,title) in enumerate((('sample_arm_a','sample raw arm A'),('reference_arm_a','PEC raw arm A'))):
  v=a[key][:,i];axes[i,j].plot(w,v/max(np.max(v),1e-300),lw=.7,color=('#147cb4' if j==0 else '#d56329'));axes[i,j].set_ylabel(f'ROI {i} / own peak');axes[i,j].grid(alpha=.2)
  if i==0:axes[i,j].set_title(title)
for ax in axes[-1]:ax.set_xlabel('wavelength (nm)')
fig.suptitle('Unconvolved raw arm A powers (each trace independently normalized)',fontsize=14);fig.tight_layout(rect=(0,0,1,.98));fig.savefig(O/'raw_sample_pec.png',dpi=160);fig.savefig(O/'raw_sample_pec.svg');plt.close(fig)
r={'scope':'Actual engineered raw and finite-scan recovery; full-band filled regions are min/max per 0.5nm DISPLAY bins, not smoothing or FFT interpolation. Raw ratio is arm-A-only; recovered ratio is PEC phase projected, so differences are physical/model/finite-scan as well as numerical. No absolute flux claim.','raw_data_sha256':hashlib.sha256((R/'raw_spectrum_fullband_01/data.npz').read_bytes()).hexdigest(),'recovered_data_sha256':hashlib.sha256((R/'recovery_guard/data.npz').read_bytes()).hexdigest()};(O/'report.json').write_text(json.dumps(r,indent=2))
