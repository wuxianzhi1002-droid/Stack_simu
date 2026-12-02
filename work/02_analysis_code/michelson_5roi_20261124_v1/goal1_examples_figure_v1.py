"""Representative 600nm fixed-layout single/double-line numeric controls."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_examples_figure_01'
if O.exists():raise FileExistsError(O)
with np.load(R/'goal1_line_00600p000_01/data.npz') as z:opd=z['opd_m'].copy();fr=z['fringe'].copy();mod=z['visibility'].copy();w=z['wavelength_nm'].copy();y=z['spectrum'].copy()
with np.load(R/'goal1_two_line_physical_inside_600_01/data.npz') as z:wp=z['wavelength_nm'].copy();yp=z['spectrum'].copy()
O.mkdir();fig,axes=plt.subplots(2,2,figsize=(11,7.5));sel=abs(opd)<4e-6
for ch in range(5):
 axes[0,0].plot(opd[sel]*1e6,fr[sel,ch]/np.max(abs(fr[sel,ch])),label=f'ROI {ch}');axes[0,1].plot(opd*1e3,mod[:,ch]);axes[1,0].plot(w,y[:,ch]/np.max(y[:,ch]));axes[1,1].plot(wp,yp[:,ch]/np.max(yp[:,ch]))
axes[0,0].set(xlabel='OPD (µm)',ylabel='normalized fringe',title='Single-line interferogram near ZPD');axes[0,0].legend(ncol=2,fontsize=7);axes[0,1].set(xlabel='OPD (mm)',ylabel='modulation',title='Slow visibility across scan');axes[1,0].set(xlabel='wavelength (nm)',ylabel='normalized amplitude',title='600nm single-line FFT');axes[1,1].set(xlabel='wavelength (nm)',ylabel='normalized amplitude',title='Independent 599.94 / 600.00nm lines');
for ax in axes.ravel():ax.grid(alpha=.25)
fig.tight_layout();fig.savefig(O/'line_examples.png',dpi=180);plt.close(fig);r={'scope':'Representative numerical controls only: ordinary 2.5mrad 600nm single line and independent 5.5mrad 599.94/600nm pair, both normalized per channel, not a real spectrum.','figure':'line_examples.png','inputs':['goal1_line_00600p000_01','goal1_two_line_physical_inside_600_01']};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
