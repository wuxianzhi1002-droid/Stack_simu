"""Saved 400nm P0 and five-fiber-plane arm-A fields; relative E² visual only."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_beam_planes_01'
if O.exists():raise FileExistsError(O)
with np.load(R/'p0_400_mode22_16mm_01/p0_main_field.npz') as z:E=z['fields'][:,:2].copy();x=z['x_m'].copy()
I=np.mean(np.sum(abs(E)**2,axis=1),axis=0)
with np.load(R/'fiber_400_folded_02/fiber_data.npz') as z:a=z['image_arm_a_pol0'].copy();b=z['image_arm_a_pol1'].copy();xx=z['image_x_m'].copy();yy=z['image_y_m'].copy()
J=.5*(np.sum(abs(a)**2,axis=0)+np.sum(abs(b)**2,axis=0));cent=np.array(json.loads((R/'folded_plate_mapping_02/mapping.json').read_text())['fixed_fiber_centers_mm']);O.mkdir();fig,axs=plt.subplots(1,2,figsize=(10,4.5));im=axs[0].imshow(I/I.max(),origin='lower',extent=[x[0]*1e3,x[-1]*1e3,x[0]*1e3,x[-1]*1e3],cmap='viridis');axs[0].set(xlabel='P0 x (mm)',ylabel='P0 y (mm)',title='P0, 16mm numerical window');fig.colorbar(im,ax=axs[0],label='relative transverse E²');im=axs[1].imshow(J/J.max(),origin='lower',extent=[xx[0]*1e3,xx[-1]*1e3,yy[0]*1e3,yy[-1]*1e3],cmap='viridis');
for c in cent:axs[1].add_patch(Circle(c,.1,fill=False,edgecolor='white',lw=.9))
axs[1].set(xlabel='fiber-plane x (mm)',ylabel='fiber-plane y (mm)',title='Arm A, fixed five fiber cores');fig.colorbar(im,ax=axs[1],label='relative transverse E²');fig.suptitle('400nm central frozen source mode, polarization average');fig.tight_layout();fig.savefig(O/'beam_planes.png',dpi=180);plt.close(fig);r={'scope':'Actual saved 400nm central GH5 mode, polarization-average transverse E² visual, not absolute irradiance; P0 uses 16mm and fiber-plane full propagation used earlier 8mm P0, hence images are related but not from identical input window. Five fixed circles diameter 200um.','figure':'beam_planes.png','inputs':['p0_400_mode22_16mm_01','fiber_400_folded_02','folded_plate_mapping_02']};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
