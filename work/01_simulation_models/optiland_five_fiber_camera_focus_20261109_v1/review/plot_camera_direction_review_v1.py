from pathlib import Path
import numpy as np,json
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
fig,axs=plt.subplots(1,2,figsize=(13,5),dpi=170)
for tag,label,col in [('control','Control: f299 / offset35','#64748b'),('f450_off50_d350','Candidate: f450 / offset50','#2563eb')]:
 z=np.load(R/f'family_{tag}_point_raw.npz');uv=z['diagnostic_plane_uv_mm'].reshape(-1,24,2);wl=z['wavelength_nm'].reshape(-1,24)[:,0];d=uv-uv.mean(1,keepdims=True);rms=np.sqrt(np.mean(np.sum(d*d,axis=2),axis=1))*1000;axs[0].scatter(wl,rms,s=3,alpha=.35,color=col,label=label)
axs[0].set(xlabel='Wavelength (nm)',ylabel='Geometric RMS radius (um)',title='Same source-center / 24-pupil grid\nUn-tilted camera family; diagnostic plane only');axs[0].legend(fontsize=8);axs[0].grid(alpha=.2)
# Show the old collision pair before/after the actual camera pose change.
old=json.loads((R/'full_core_camera_local_check.json').read_text())['reports'][0]['witness'];new=json.loads((R/'selected_tilted_camera_independent_audit_v1.json').read_text())['fresh_native_witnesses'];ax=axs[1]
for i,(a,b,col) in enumerate(zip(old['rays'],new,['#2563eb','#dc2626'])):
 ax.scatter(a['ccd_uv_mm'][0]*1000,a['ccd_uv_mm'][1]*1000,marker='x',s=70,color=col,label=f"un-tilted: m{a['order']} fiber{a['fiber_id']}")
 ax.scatter(b['ccd_uv_mm'][0]*1000,b['ccd_uv_mm'][1]*1000,marker='o',s=35,facecolors='none',edgecolors=col,label=f"-1 deg: m{a['order']} fiber{a['fiber_id']}")
ax.set(xlabel='CCD main (um)',ylabel='CCD cross (um)',title='Exact same two source/pupil rays\nCCD coordinates are in each design frame');ax.legend(fontsize=7);ax.grid(alpha=.2)
fig.suptitle('Stage 2B screening evidence: no PSF or full-band separation qualification',fontsize=11);fig.tight_layout();fig.savefig(R/'camera_direction_review_v1.png');plt.close(fig)
