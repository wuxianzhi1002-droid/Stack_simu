from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;S=P/'stage4';fig,axs=plt.subplots(1,2,figsize=(12,4.5))
for ax,(name,path,lo,hi) in zip(axs,[('0.04 nm','comsol_window14_stepnano000031250_v3.npz',588.52,588.72),('0.10 nm','comsol_window15_stepmicro000125_v2.npz',589.02,589.28)]):
 z=np.load(S/path);x=z['lambda_nm'];mask=(x>=lo)&(x<=hi);x=x[mask];y=z['power_W_per_nm'][mask]-1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200);ix,_=find_peaks(y,prominence=.05*np.max(y));ax.plot(x,y,color='#135488',lw=1.2);ax.scatter(x[ix],y[ix],color='#d45236',s=18,zorder=4,label=f'{len(ix)} peak(s)')
 if len(ix)>=2:
  ix=sorted(ix[np.argsort(y[ix])[::-1]][:2]);k=ix[0]+np.argmin(y[ix[0]:ix[1]+1]);rat=float(y[k]/np.mean(y[ix]));ax.scatter([x[k]],[y[k]],color='#7b2cbf',s=30,label=f'Valley/mean peak = {rat:.4f}')
 else:ax.text(.04,.9,'Single peak; valley undefined',transform=ax.transAxes)
 ax.set_title(name+' doublet');ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Background-subtracted W/nm');ax.grid(alpha=.25);ax.legend(fontsize=8)
fig.suptitle('COMSOL synthetic spectrum: fine-bin peak and valley');fig.tight_layout();fig.savefig(P/'doublet_peak_valley_v1.png',dpi=240);plt.close(fig)
