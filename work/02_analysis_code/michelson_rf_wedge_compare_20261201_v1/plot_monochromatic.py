from pathlib import Path
import json,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';waves=[200,204,209,224,400,600];fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True)
for k,c in enumerate(['wedge','parallel_aligned']):
 for j in range(5):
  v=[json.loads((B/c/'full13_scan'/f'gh5_{w}_polar_fast.json').read_text())['visibility'][j] for w in waves];axes[k].plot(waves,v,'o-',label=f'ROI {j}')
 axes[k].set_title(c);axes[k].set_ylim(0,1);axes[k].set_ylabel('visibility');axes[k].grid(alpha=.25)
axes[0].legend(ncol=5);axes[1].set_xlabel('Wavelength (nm), native nodes only');fig.tight_layout();fig.savefig(B/'monochromatic_visibility_comparison.png',dpi=170)
