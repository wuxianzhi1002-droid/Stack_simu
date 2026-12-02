from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd();R=Path(__file__).resolve().parent;E=R.parent/'executor';O=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw';b=json.loads((R.parent/'dispatch/baseline_M1_fixed_v1.json').read_text());colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00'];fig,axs=plt.subplots(2,2,figsize=(14,12));axes=axs.ravel()
for ax,mode,title in zip(axes[:3],['old','formal','virtual'],['M=0.1: accepted sparse hits','M=1: accepted sparse hits','M=1: uncut geometry vs fixed CCD']):
 clouds=[[] for _ in range(5)]
 for m in range(44,132):
  z=np.load(O/f'native_kernel_m{m:03d}_v2.npz') if mode=='old' else np.load(E/'raw'/f'M1_m{m:03d}_{mode}_v1.npz');uv=z['ccd_uv_mm'] if mode=='old' else z['ccd_uv'];wt=z['weight_by_surface'] if mode=='old' else z['weight'];fid=z['fiber_id'] if mode=='old' else z['fiber']
  for f in range(1,6):
   ids=np.flatnonzero(fid==f)[np.linspace(0,1535,32).astype(int)];q=uv[:,ids];mask=wt[:,ids,-1]>0;clouds[f-1].append(q[mask])
  z.close()
 for f,x in enumerate(clouds):
  q=np.concatenate(x);ax.scatter(q[:,0],q[:,1],s=.35,alpha=.4,color=colors[f],label=f'Fiber {f+1}',rasterized=True)
 ax.add_patch(plt.Rectangle((-12.096,-24.192),24.192,48.384,fill=False,color='black',lw=1.3));ax.set(xlim=(-14,14),ylim=(-25,25),xlabel='Detector u (mm)',ylabel='Detector v (mm)',title=title);ax.grid(alpha=.18)
axes[0].legend(markerscale=8,fontsize=8,loc='center left')
z=np.load(E/'raw/M1_local96_m45_handoff_virtual_v1.npz');pos=z['joint_boundary_position_design_mm'][:,4];fid=z['joint_boundary_fiber_id'];c=b['camera'];Q=np.column_stack([c['ex'],c['ey'],c['axis']]);q=((pos-c['vertex_design_mm'])@Q)[:,:2]-[c['offset_mm'],0];ax=axes[3]
for f in range(1,6):
 ids=np.flatnonzero(fid==f)[::32];ax.scatter(q[ids,0],q[ids,1],s=2,alpha=.5,color=colors[f-1])
idx=int(np.argmax(np.linalg.norm(q,axis=1)));ax.scatter(*q[idx],marker='x',s=65,color='black',label='Largest sampled radius');ax.add_patch(plt.Circle((0,0),34,fill=False,color='black',lw=1.5,label='Fixed clear diameter 68 mm'));ax.set(xlim=(-41,41),ylim=(-41,41),xlabel='OAP aperture-local x (mm)',ylabel='OAP aperture-local y (mm)',title='M=1 OAP joint-edge footprint: m45 handoff');ax.set_aspect('equal');ax.grid(alpha=.18);ax.legend(fontsize=8,loc='upper left');z.close()
fig.suptitle('Geometry only; all real apertures/poses fixed. 88 orders x 17 wavelength anchors.\nCCD plots decimate rays for display; statistics use full arrays. Not a continuous spectrum or PSF.',fontsize=11);fig.tight_layout(rect=[0,0,1,.95]);fig.savefig(R/'M1_fixed_optics_geometry_review_v1.png',dpi=170);plt.close(fig);print(R/'M1_fixed_optics_geometry_review_v1.png')
