from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';cases=['wedge','parallel_aligned'];peaks=[.02948,.12968];fig,axs=plt.subplots(2,2,figsize=(13,7),sharex=True)
for a,c in enumerate(cases):
 D=B/c/'full13_scan/eq_band';x=np.load(D/'opd_mm.npy')/2;s=np.load(D/'scan_13_2_mirror_path0_path1.npy',mmap_mode='r');
 for b,center in enumerate(peaks):
  i=np.argmin(abs(x-center));sel=slice(i-125,i+125);xx=1000*(x[sel]-center)
  for j in range(5):
   v=np.asarray(s[0,j,sel]);y=v-np.mean(v);axs[a,b].plot(xx,y+j*1.1e-5,lw=.75,label=f'ROI {j}')
  axs[a,b].set_title(c+' '+('cavity' if b==0 else 'first backplate'));axs[a,b].set_ylabel('AC + display offset / source');axs[a,b].grid(alpha=.2)
for a in axs[-1]:a.set_xlabel('Mirror displacement from window center (µm); 40 nm steps')
axs[0,0].legend(ncol=5,fontsize=8);fig.tight_layout();fig.savefig(B/'local_fringes_40nm.png',dpi=170)
