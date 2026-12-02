import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd();B=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor';F=B/'figures';F.mkdir(exist_ok=True)
tracks={}
for ck in sorted((B/'checkpoints/fullband_camera_fold_v2').glob('m*_node*.json')):
 c=json.loads(ck.read_text(encoding='utf-8'));p=ROOT/c['raw_file']
 with np.load(p,allow_pickle=False) as z:
  m=int(z['order']);node=int(ck.stem.split('_node')[1]);uv=z['ccd_uv_mm'];fid=z['fiber_id'];W=z['weight_by_surface'];inside=z['ccd_inside']
  for f in range(1,6):
   s=(fid==f)&inside&(W[:,-1]>0)
   if s.any():
    xy=np.average(uv[s],axis=0,weights=W[s,-1]);tracks.setdefault((m,f),[]).append((node,xy))
colors=['#d62728','#1f77b4','#2ca02c','#9467bd','#ff7f0e']
fig,ax=plt.subplots(1,2,figsize=(15,7),constrained_layout=True)
for (m,f),rr in sorted(tracks.items()):
 xy=np.asarray([v for _,v in sorted(rr)]);ax[0].plot(xy[:,0],xy[:,1],'-o',ms=2,lw=.5,alpha=.45,color=colors[f-1])
ax[0].set(xlim=(-12.096,12.096),ylim=(-40.0005,40.0005),xlabel='CCD local u (mm)',ylabel='CCD local v (mm)',title='Counterfactual: CCD centroids\n17 native nodes/order before body overlay')
ax[0].set_aspect('equal');ax[0].grid(alpha=.2)
for f,c in enumerate(colors,1):ax[0].plot([],[],color=c,label=f'Fiber {f}')
ax[0].legend(loc='upper right',ncol=2,fontsize=8)
ax[1].set(xlim=(-12.096,12.096),ylim=(-40.0005,40.0005),xlabel='CCD local u (mm)',ylabel='CCD local v (mm)',title='After global mirror-body overlay');ax[1].set_aspect('equal');ax[1].grid(alpha=.2)
ax[1].text(.5,.5,'NO DIRECT CCD RAYS\n11,026,692 CCD-positive\nhistories intercepted\nupstream',transform=ax[1].transAxes,ha='center',va='center',color='#9b1c1c',weight='bold',fontsize=8.5,wrap=True,bbox=dict(boxstyle='round,pad=.45',facecolor='white',edgecolor='#9b1c1c',alpha=.9))
fig.suptitle('Route C fixed camera-fold candidate — geometric ray-centroid view, not measured data',fontsize=14)
fig.savefig(F/'route_c_fullband_ccd_counterfactual_vs_overlay_v2.png',dpi=180);plt.close(fig)
print('saved',len(tracks),'order/fiber track groups')
