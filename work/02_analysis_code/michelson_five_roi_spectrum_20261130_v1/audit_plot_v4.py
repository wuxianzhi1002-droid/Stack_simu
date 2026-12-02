from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
R=Path(__file__).resolve().parents[3]
O=R/"work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1"
d=np.load(O/"audit_physical_reflectance.npz");w=d["wavelength_nm"];truth=d["truth_effective"];rec=d["recovered"];m=(w>=395)&(w<=405);order=np.argsort(w[m]);x=w[m][order]
fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True)
for j in range(5):
 a=truth[j,m][order];b=rec[j,m][order];color=f"C{j}"
 axes[0].plot(x,abs(a),color=color,lw=1);axes[0].plot(x,abs(b),color=color,lw=.7,ls="--")
 pa=np.unwrap(np.angle(a));pb=pa+np.angle(b*np.conj(a));axes[1].plot(x,pa,color=color,lw=1);axes[1].plot(x,pb,color=color,lw=.7,ls="--")
 axes[2].plot(x,1000*np.angle(b*np.conj(a)),color=color,lw=.8)
axes[0].legend(handles=[*[Line2D([0],[0],color=f"C{j}",label=f"ROI {j}") for j in range(5)],Line2D([0],[0],color="black",label="Truth"),Line2D([0],[0],color="black",ls="--",label="Recovered")],ncol=4)
axes[0].set_ylabel("Amplitude");axes[1].set_ylabel("Local unwrapped phase (rad)");axes[2].set_ylabel("Phase error (mrad)");axes[2].set_xlabel("Wavelength (nm)");axes[2].set_xlim(395,405)
fig.tight_layout();fig.savefig(O/"audit_recovery_local_v4.png",dpi=180)
