import csv,math
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];D=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';data=list(csv.DictReader((D/'uv_206_207_interpolated_local.csv').open()));fig,ax=plt.subplots(1,2,figsize=(10,4),sharey=True)
for k,w in enumerate(['206','207']):
 for c,color in [('wedge','#bc6320'),('parallel_aligned','#176a9e')]:
  z=[x for x in data if x['case']==c and x['wavelength_nm']==w];a=[math.hypot(float(x['standard_C_real']),float(x['standard_C_imag'])) for x in z];ax[k].plot(range(5),a,'o-',label=c,color=color)
 ax[k].set_yscale('log');ax[k].set_title(w+' nm: source interpolated');ax[k].set_xlabel('ROI');ax[k].set_xticks(range(5));ax[k].grid(alpha=.25)
ax[0].set_ylabel('standard |C| / common source');ax[0].legend();fig.tight_layout();fig.savefig(D/'uv_206_207_local_interpolated.png',dpi=160)
