from pathlib import Path
import json,importlib.util,math
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';FIG=EX/'figures';FIG.mkdir(exist_ok=True)
d=json.loads((OUT/'stageA_seed40_clearance_refinement_v1.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('k',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
fig,axes=plt.subplots(1,2,figsize=(13,6))
for ax,arm in zip(axes,d['arm_results']):
 P=arm['parameters'];band=arm['band_nm'];groups=[]
 for m,lo,hi in k.science(P,band):
  for f in range(1,6):
   xy,ls=k.mapped_group(P,'grism',m,lo,hi,f,sum(band)/2,nodes=33,boundary=64)
   pts=xy.reshape(-1,2);good=np.isfinite(pts).all(1)
   if good.any():
    pts=pts[good];ax.plot(pts[:,0],pts[:,1],color=f'C{f-1}',alpha=.045,lw=.3)
    # center wavelength marker for each order and fiber.
    idx=int(np.argmin(abs(ls-400)));c=xy[idx].mean(0);ax.scatter(c[0],c[1],s=3,color=f'C{f-1}',alpha=.65)
 ax.set_title(f"Arm {arm['arm']}: {band[0]}–{band[1]} nm\nCaF₂ wedge 60°/30°; exit surface grating {arm['fixed_cross_disperser']['g']} lines/mm")
 ax.set_xlabel('Reference camera x (mm)');ax.set_ylabel('Reference camera y (mm)');ax.grid(alpha=.18);ax.set_aspect('equal',adjustable='box')
 ax.text(.02,.02,f"{len(k.science(P,band))} science orders; 5 fibers; 200 µm core\nfinite-boundary 33λ/order × 64 points/fiber",transform=ax.transAxes,fontsize=8,va='bottom',bbox={'facecolor':'white','alpha':.85,'edgecolor':'none'})
fig.suptitle('Seed 40 Stage A geometry — non-native reference only; blue arm has order overlap\nEchelle 76° / 79 lines mm⁻¹; Fcol=1082.5 mm, pupil=90.21 mm; two f/2.8 reference cameras')
fig.tight_layout();fig.savefig(FIG/'stageA_seed40_two_arm_geometry_v1.png',dpi=180);plt.close(fig)
print(str(FIG/'stageA_seed40_two_arm_geometry_v1.png'))