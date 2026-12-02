from pathlib import Path
import json,importlib.util,math
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';FIG=EX/'figures';FIG.mkdir(exist_ok=True)
d=json.loads((OUT/'stageA_survivor_full_xy_v1.json').read_text(encoding='utf-8'))
r=next(x for x in d['candidates'] if x['seed_index']==30)
P0=r['parameters'];spec=importlib.util.spec_from_file_location('k',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
fig,axes=plt.subplots(1,2,figsize=(13,6),sharey=False)
for j,(ax,arm) in enumerate(zip(axes,r['full_xy_arm_results']),1):
 P=arm['reference_parameters'];band=arm['band_nm'];kind='grism';groups=[];invalid=0
 for m,lo,hi in k.science(P,band):
  for f in range(1,6):
   xy,ls=k.mapped_group(P,kind,m,lo,hi,f,(band[0]+band[1])/2,nodes=17,boundary=32)
   good=np.isfinite(xy).all(axis=-1);invalid+=int((~good).sum())
   pts=xy.reshape(-1,2)
   if good.all():
    ax.plot(pts[:,0],pts[:,1],color=f'C{f-1}',alpha=.08,lw=.35)
    # mark 400nm centroid-like point when wavelength lies in this order band.
    idx=int(np.argmin(abs(ls-400)));ax.scatter(xy[idx,:,0].mean(),xy[idx,:,1].mean(),s=3,color=f'C{f-1}',alpha=.7)
    groups.append({'m':m,'fiber':f,'xy':xy})
 ax.set_title(f"Arm {j}: {band[0]:.0f}–{band[1]:.0f} nm\nfixed CaF2 wedge 60° / 30°, surface grating 200 l/mm, q=-1")
 ax.set_xlabel('Common camera x (mm)');ax.set_ylabel('Common camera y (mm)');ax.grid(alpha=.2);ax.set_aspect('equal',adjustable='box')
 ax.text(.02,.02,f"Orders={len(k.science(P,band))}; full-core boundary traces; invalid={invalid}\nfinite nodes: 17 λ/order × 32 perimeter points/fiber",transform=ax.transAxes,fontsize=8,va='bottom',bbox={'facecolor':'white','alpha':.8,'edgecolor':'none'})
fig.suptitle('Stage A reference geometry candidate — NOT an Optiland native trace or instrument pass\nEchelle 63.4°, 120 l/mm; 5 × 200 µm fibers, 0.45 mm pitch; 2 arms, nominal camera f/2.8')
fig.tight_layout();fig.savefig(FIG/'stageA_two_arm_fixed_grism_candidate_v1.png',dpi=180);plt.close(fig)
print(str(FIG/'stageA_two_arm_fixed_grism_candidate_v1.png'))