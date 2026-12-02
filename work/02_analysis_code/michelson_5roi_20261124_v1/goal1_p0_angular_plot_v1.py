"""Actual saved P0 mode angular distributions, normalized within FTS pupil."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_p0_angular_plot_01'
if O.exists():raise FileExistsError(O)
cases=[(200,'p0_200_mode00_16mm_01'),(400,'p0_400_mode22_16mm_01'),(600,'p0_600_mode22_16mm_01'),(600,'p0_600_mode00_16mm_01')];bins=np.linspace(0,.006,121);H=[];labels=[]
for wl,name in cases:
 with np.load(R/name/'p0_main_field.npz') as z:E=z['fields'][:,:2].copy();x=z['x_m'].copy()
 q=np.fft.fftfreq(len(x),x[1]-x[0])*wl*1e-9;qx,qy=np.meshgrid(q,q);qr=np.hypot(qx,qy);W=np.mean([np.sum(abs(np.fft.fft2(e,axes=(-2,-1)))**2,axis=0) for e in E],axis=0);h,_=np.histogram(qr,bins=bins,weights=W);H.append(h/h.sum());labels.append(name)
O.mkdir();fig,ax=plt.subplots(figsize=(8,4.8))
for h,label in zip(H,labels):ax.plot((bins[:-1]+bins[1:])*.5*1000,h,label=label.replace('p0_','').replace('_16mm_01',''))
ax.axvline(5.5,color='black',ls='--',label='controlled edge 5.5 mrad');ax.set(xlabel='Transverse direction-cosine radius (mrad)',ylabel='Fraction per radial bin',title='P0 transverse E², normalized within q ≤ 0.006');ax.legend(fontsize=8);ax.grid(alpha=.3);fig.tight_layout();fig.savefig(O/'angular_distributions.png',dpi=180);plt.close(fig)
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,bin_edges_q=bins,normalized_histograms=np.array(H),labels=np.array(labels))
r={'scope':'Four saved actual engineering P0 modes, transverse E² rather than exact flux, dual polarization averaged; normalized individually inside modeled FTS pupil. Not full source ensemble or a spectral acceptance calibration.','inputs':labels,'figure':'angular_distributions.png','data':'data.npz'};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
