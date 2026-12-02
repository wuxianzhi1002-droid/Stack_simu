from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R=Path(__file__).resolve().parent
j=json.loads((R/'critical_relay_native_v2.json').read_text());fig,axs=plt.subplots(1,2,figsize=(12,5),dpi=180);colors=['#4477aa','#ee6677','#228833','#ccbb44','#aa3377']
for ax,x in zip(axs,j['reports']):
 w=x['witness'];wl=w['rays'][0]['lambda_nm'];m=w['rays'][0]['order'];z=np.load(R/f"{x['label']}_order_{m:03d}_raw.npz");uv=z['ccd_uv_mm'];lam=z['wavelengths_nm'][z['lambda_index']];mask=np.isclose(lam,wl,atol=1e-10,rtol=0)&z['inside']&z['stage_alive'][:,-1];pts=uv[mask];fs=z['fiber_id'][mask]
 for f,c in enumerate(colors,1):
  a=pts[fs==f];ax.scatter(a[:,0],a[:,1],s=.8,alpha=.3,color=c,label=f'Fiber {f}',rasterized=True)
 ix,iy=w['ix'],w['iy'];u0=(ix-1024)*.0135;v0=(iy-1024)*.0135;ax.add_patch(Rectangle((u0,v0),.0135,.0135,fill=False,color='black',lw=1.2,label='shared CCD pixel'))
 ww=np.array([q['ccd_uv_mm'] for q in w['rays']]);ax.plot(ww[:,0],ww[:,1],'kx',ms=6,mew=1.1);ax.set_aspect('equal',adjustable='datalim');ax.grid(alpha=.2);ax.set(xlabel='CCD u (mm)',ylabel='CCD v (mm)',title=f"Mdu={x['Mdu']}, Mdv={x['Mdv']}, p={x['physical_pitch_mm']} mm\nm={m}, wavelength={wl:.6f} nm")
axs[1].legend(fontsize=7,loc='upper left');fig.suptitle('Independent native geometric rays: entrance scaling alone retains inter-fiber pixel overlap',fontsize=10);fig.tight_layout();p=R/'critical_relay_native_overlap.png';fig.savefig(p);print(p)
