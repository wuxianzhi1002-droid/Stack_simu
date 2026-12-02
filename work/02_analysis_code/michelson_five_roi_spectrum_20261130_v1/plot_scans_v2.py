from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];O=R/"work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1"
x=np.load(O/"opd_mm.npy")/2;s=np.load(O/"intensity_scans_v2.npy",mmap_mode="r")
fig,ax=plt.subplots(2,2,figsize=(13,7));colors=[f"C{i}" for i in range(5)]
for j in range(5):
 ax[0,0].plot(x,s[0,j],lw=.45,color=colors[j],label=f"ROI {j}");ax[1,0].plot(x,s[1,j],lw=.45,color=colors[j])
 for row,center in enumerate((.0295,.1297)):
  m=abs(x-center)<.005;ax[row,1].plot(x[m],s[0,j,m],lw=.6,color=colors[j])
ax[0,0].set_title("Sample, complete scan");ax[1,0].set_title("Calibration mirror, complete scan");ax[0,1].set_title("Sample: prompt packet");ax[1,1].set_title("Sample: back-reflection packet");ax[0,0].legend(ncol=5,fontsize=8)
for a in ax.flat:a.set_xlabel("Mirror displacement (mm)");a.set_ylabel("Normalized intensity")
fig.tight_layout();fig.savefig(O/"intensity_scans_v2_overview.png",dpi=180)
