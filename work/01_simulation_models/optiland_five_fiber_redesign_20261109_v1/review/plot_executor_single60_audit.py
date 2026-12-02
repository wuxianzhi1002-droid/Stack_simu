from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R=Path(__file__).resolve().parent;E=R.parent/'stage2a';a=json.loads((R/'executor_single60_raw_audit_v1.json').read_text());w=a['witness'];colors=['#4477aa','#ee6677','#228833','#ccbb44','#aa3377'];fig,axs=plt.subplots(1,2,figsize=(12,5),dpi=170)
for m in [44,45,46,66,90,131]:
 z=np.load(E/'raw'/f'single60_m{m:03d}_native.npz');ok=(z['conditional_ray_weight']>0)&z['stage_alive'][:,-1]&z['ccd_inside4096']&~z['unexpected_ccd_intersection4096'];ix=np.flatnonzero(ok)[::10];uv=z['ccd_uv_mm'];axs[0].scatter(uv[ix,0],uv[ix,1],s=.15,rasterized=True,alpha=.3,label=f'm={m}')
axs[0].add_patch(Rectangle((-13.824,-13.824),27.648,27.648,fill=False,color='black',lw=1,label='2048 physical footprint'));axs[0].set(xlabel='CCD u (mm)',ylabel='CCD v (mm)',title='Single60: six sampled orders only\nsurviving positive-weight rays');axs[0].set_aspect('equal');axs[0].legend(fontsize=7,loc='lower left');axs[0].grid(alpha=.2)
m=w['rays'][0]['order'];wl=w['rays'][0]['lambda_nm'];z=np.load(E/'raw'/f'single60_m{m:03d}_native.npz');uv=z['ccd_uv_mm'];ok=(z['conditional_ray_weight']>0)&z['stage_alive'][:,-1]&~z['unexpected_ccd_intersection4096']&np.isclose(z['ray_wavelength_nm'],wl,atol=1e-10,rtol=0)
for f,c in enumerate(colors,1):
 q=uv[ok&(z['fiber_id']==f)];axs[1].scatter(q[:,0],q[:,1],s=1,color=c,alpha=.3,label=f'Fiber{f}',rasterized=True)
u0=(w['ix4096']-2048)*.0135;v0=(w['iy4096']-2048)*.0135;axs[1].add_patch(Rectangle((u0,v0),.0135,.0135,fill=False,color='black',lw=1.2,label='shared pixel'));wp=np.array([q['ccd_uv_mm'] for q in w['rays']]);axs[1].plot(wp[:,0],wp[:,1],'kx',ms=5);axs[1].set(xlabel='CCD u (mm)',ylabel='CCD v (mm)',title=f'Actual executor native same-pixel witness\nm={m}, wavelength={wl:.6f} nm');axs[1].set_aspect('equal',adjustable='datalim');axs[1].grid(alpha=.2);axs[1].legend(fontsize=7);fig.tight_layout();p=R/'executor_single60_independent_audit.png';fig.savefig(p);print(p)
