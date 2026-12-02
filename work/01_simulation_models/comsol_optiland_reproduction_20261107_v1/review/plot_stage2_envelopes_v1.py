"""Plot the saved selected-range conservative envelope result; no new propagation."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
from matplotlib.lines import Line2D
from audit_stage2_envelopes_v1 import cache,envelope
p=Path(__file__).resolve().parent;r=json.loads((p/'stage2_local_envelopes044_072_audit_v1.json').read_text());worst=min(r['pairs'],key=lambda x:x['conservative_minimum_cross_gap_mm']);m=worst['order'];u=worst['worst']['u_mm'];polys={};globalpoly={}
for order in [m,m+1]:
 with np.load(cache(order)) as z:
  w=z['wavelength_nm'];xy=z['coords_mm'];hold=z['holdout_coords_mm'];lh=float(z['holdout_lambda_nm']);pc=PchipInterpolator(w,xy,axis=0);c=pc.c;group=[]
  globalpoints=np.r_[xy.reshape(-1,2),hold];globalpoly[order]=globalpoints[ConvexHull(globalpoints).vertices]
  for k,h in enumerate(np.diff(w)):
   B0=c[3,k];B3=xy[k+1];B1=B0+h*c[2,k]/3;B2=B3-h*(3*c[0,k]*h*h+2*c[1,k]*h+c[2,k])/3
   pts=np.concatenate([B0,B1,B2,B3]+([hold] if w[k]<lh<w[k+1] else []),axis=0);group.append(pts[ConvexHull(pts).vertices])
  polys[order]=group
colors={m:'#0072B2',m+1:'#D55E00'};fig,axes=plt.subplots(2,1,figsize=(10,7))
for ax in axes:
 for order in [m,m+1]:
  ax.add_collection(PatchCollection([Polygon(q,closed=True) for q in polys[order]],facecolor=colors[order],edgecolor=colors[order],linewidth=.3,alpha=.55))
  g=globalpoly[order];ax.plot(np.r_[g[:,0],g[0,0]],np.r_[g[:,1],g[0,1]],ls='--',lw=1,color=colors[order])
 ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.grid(alpha=.2)
allp=np.concatenate(list(globalpoly.values()));axes[0].set_xlim(allp[:,0].min()-.2,allp[:,0].max()+.2);axes[0].set_ylim(allp[:,1].min()-.07,allp[:,1].max()+.07)
handles=[Line2D([0],[0],color=colors[k],lw=5,alpha=.6,label=f'Order {k}: local Bezier enclosures') for k in [m,m+1]]+[Line2D([0],[0],color='grey',ls='--',label='Whole-order convex hull')];axes[0].legend(handles=handles,fontsize=8,loc='best');axes[0].set_title('Full source-ray ribbon: whole-order hull fills the spectral curvature')
A=polys[m][worst['worst']['first_interval']];B=polys[m+1][worst['worst']['next_interval']];al,ah=envelope(A,[u]);bl,bh=envelope(B,[u]);low,high=(float(ah[0]),float(bl[0])) if worst['first_below_second'] else (float(bh[0]),float(al[0]));gap=high-low
axes[1].set_xlim(u-.3,u+.3);mid=(high+low)/2;axes[1].set_ylim(mid-.12,mid+.12);axes[1].annotate('',xy=(u,high),xytext=(u,low),arrowprops={'arrowstyle':'<->','color':'black','lw':1.2});axes[1].text(u+.025,mid,f'{gap*1000:.2f} um\n{gap/.0135:.2f} pixels',va='center',fontsize=9);axes[1].set_title('Closest conservative local gap in completed orders44-72')
fig.suptitle('Geometric PCHIP envelopes, all4704 rays per wavelength; no diffraction PSF',fontsize=11);fig.tight_layout()
for ext in ['png','svg']:
 f=p/('stage2_envelope_method044_072_v1.'+ext)
 if f.exists():raise FileExistsError(f)
 fig.savefig(f,dpi=220)
plt.close(fig);print(json.dumps({'orders':[m,m+1],'u_mm':u,'plotted_gap_mm':gap,'report_gap_mm':worst['conservative_minimum_cross_gap_mm']},indent=2))
