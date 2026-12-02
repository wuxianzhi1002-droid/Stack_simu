import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
root=Path(__file__).resolve().parents[3]
r=root/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
fig,axs=plt.subplots(1,3,figsize=(12,4),constrained_layout=True)
for ax,n in zip(axs[:2],[16384,32768]):
 d=json.loads((r/f"direct_rs_vs_ellipse_airy_control_{n}.json").read_text())
 a=np.array(d["arrays"]["direct_RS_pixel_yx"]); im=ax.imshow(np.maximum(a/a.max(),1e-8),origin="lower",cmap="magma",norm=LogNorm(vmin=1e-6,vmax=1)); ax.set_title(f"RS ellipse {n:,} cells");ax.set_xlabel("detector pixel");ax.set_ylabel("detector pixel")
d=json.loads((r/"direct_rs_vs_ellipse_airy_control_32768.json").read_text());a=np.array(d["arrays"]["direct_RS_pixel_yx"]);b=np.array(d["arrays"]["analytic_Airy_pixel_yx"]);axs[2].imshow(a/a.max()-b/b.max(),origin="lower",cmap="coolwarm",vmin=-.0007,vmax=.0007);axs[2].set_title("normalized RS − Airy")
fig.colorbar(im,ax=axs[:2],label="normalized intensity (log)",shrink=.8);fig.savefig(r/"ellipse_rs_16384_32768_convergence.png",dpi=180)
