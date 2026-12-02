"""Five individual sample and PEC interferograms, full scan and ZPD detail."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';O=R/'figures_interferograms_01'
if O.exists():raise FileExistsError(O)
z=np.load(R/'recovery_guard/data.npz');opd=z['opd_m'];assert len(opd)==200001;bins=np.array_split(np.arange(len(opd)),400);xx=np.array([opd[x].mean()*1e3 for x in bins]);near=abs(opd)<=2e-6;fig,axes=plt.subplots(5,4,figsize=(17,13))
for i in range(5):
 for t,kind in enumerate(('sample','reference')):
  y=z[f'{kind}_ac_4x'][i];y=y/max(np.max(abs(y)),1e-300);lo=[y[b].min() for b in bins];hi=[y[b].max() for b in bins];ax=axes[i,2*t];ax.fill_between(xx,lo,hi,color='#377ca9',alpha=.7,lw=0);ax.set(ylabel=f'ROI {i} AC / peak',ylim=(-1.05,1.05));ax.grid(alpha=.2);ax=axes[i,2*t+1];ax.plot(opd[near]*1e6,y[near],'-o',lw=.7,ms=1.4,color='#377ca9');ax.set(ylim=(-1.05,1.05));ax.grid(alpha=.2)
  if i==0:axes[i,2*t].set_title(('sample' if t==0 else 'PEC')+' full OPD');axes[i,2*t+1].set_title(('sample' if t==0 else 'PEC')+' ZPD detail')
for j,ax in enumerate(axes[-1]):ax.set_xlabel('OPD (mm)' if j%2==0 else 'OPD (µm)')
fig.suptitle('Five channels: saved sample and PEC interferograms, 80nm OPD sampling',fontsize=14);fig.tight_layout(rect=(0,0,1,.98));O.mkdir();fig.savefig(O/'five_channel_interferograms.png',dpi=160);fig.savefig(O/'five_channel_interferograms.pdf');plt.close(fig);(O/'report.json').write_text(json.dumps({'input_sha256':hashlib.sha256((R/'recovery_guard/data.npz').read_bytes()).hexdigest(),'scope':'DC removed, each of the 10 sample/PEC traces separately normalized by its full-scan maximum absolute AC; 400 full-scan display bins use raw sample minima/maxima; ZPD shows every 80nm OPD point. No analytic replacement.'},indent=2))
