from pathlib import Path
import json,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
from matplotlib.patches import Polygon,Rectangle
from matplotlib.lines import Line2D
T=Path(__file__).resolve().parents[1];G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));S=json.loads((T/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'));colors=['#1465a0','#2e8c70','#e5a635','#b75630','#935d9a'];fig,axes=plt.subplots(2,2,figsize=(12,11),gridspec_kw={'height_ratios':[3,1]})
for col,name in enumerate(['blue','red']):
 ax=axes[0,col];arm=next(a for a in G['arms'] if a['name']==name);W,H=np.array(arm['nominal_detector_pixels'])*G['pixel_um']/1000;files=sorted((T/'executor/b4a/raw').glob(f'B4a_main_{name}_*_v2.npz'))
 for file in files:
  with np.load(file) as d:
   ok=d['lens_inside_fixed_aperture'].astype(bool);uv=d['ccd_uv_mm']
   for k,color in enumerate(colors,1):
    points=uv[ok&(d['fiber_id']==k)];h=points[ConvexHull(points).vertices];ax.add_patch(Polygon(h,closed=True,facecolor=color,edgecolor=color,alpha=.55,lw=.3))
 ax.add_patch(Rectangle((-W/2,-H/2),W,H,fill=False,color='#151515',lw=1.3));ax.set_xlim(-W/2-2,W/2+2);ax.set_ylim(-H/2-2,H/2+2);ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.set_title(f'{name.capitalize()} arm: {len(files)} native pilot conditions')
 case='fsr_m123_mid' if name=='blue' else 'fsr_m41_mid';zoom=next(p for p in files if case in p.name);az=axes[1,col]
 with np.load(zoom) as d:
  ok=d['lens_inside_fixed_aperture'].astype(bool);uv=d['ccd_uv_mm'];center=uv[ok].mean(0);allp=[]
  for k,color in enumerate(colors,1):
   pp=uv[ok&(d['fiber_id']==k)]-center;allp.append(pp);az.add_patch(Polygon(pp[ConvexHull(pp).vertices],closed=True,facecolor=color,edgecolor=color,alpha=.6,lw=.8))
  allp=np.vstack(allp);lo=allp.min(0);hi=allp.max(0);pad=np.maximum((hi-lo)*.1,.03);az.set_xlim(lo[0]-pad[0],hi[0]+pad[0]);az.set_ylim(lo[1]-pad[1],hi[1]+pad[1]);L=float(d['source_lambda_nm'][0]);az.set_title(f'Single-wavelength footprint detail: {L:.4f} nm',fontsize=10)
 az.set_aspect('equal',adjustable='datalim');az.set_xlabel('Relative u (mm)');az.set_ylabel('Relative v (mm)');az.grid(alpha=.15)
fig.legend(handles=[Line2D([0],[0],color=c,lw=3,label=f'Fiber {k}') for k,c in enumerate(colors,1)],loc='lower center',ncol=5,bbox_to_anchor=(.5,.04));fig.suptitle('Fixed nominal reference camera: complete sampled source footprints',fontsize=14);fig.text(.05,.015,'Hull boundaries include core/NA edge controls. Discrete wavelength samples, ideal camera; no continuous-spectrum, PSF or physical-power claim.',fontsize=8);fig.tight_layout(rect=[0,.08,1,.95]);fig.savefig(T/'review/B4a_detector_pilot_footprints_v1.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));diam=[a['maximum_point_source_pupil_diameter_mm'] for a in S['arms']];ax.bar(['Blue','Red'],diam,color=['#2476b9','#ce4f4f']);ax.axhline(G['f_mm']/2,color='black',ls='--',label='Largest diameter allowed for F/2 at nominal focal length')
for i,a in enumerate(S['arms']):ax.text(i,diam[i]+.5,f"{diam[i]:.2f} mm\nF/{a['working_F_min']:.3f}",ha='center')
ax.set_ylim(0,150);ax.set_ylabel('Worst sampled point-source pupil diameter (mm)');ax.set_title(f"Nominal focal length {G['f_mm']:.2f} mm: F/2 gate not met");ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(T/'review/B4a_F2_budget_v1.png',dpi=170);plt.close(fig);print('Saved B4a pilot footprint and F2 diagnostics')
