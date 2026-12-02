"""P0 ZoomFFT equivalence and Cauchy bound for 400 nm ghost leakage.
Five circles are coordinates on P0, not demonstrated RF/relay/fiber conjugates.
"""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'zoom_and_ghost_bounds_01';O.mkdir(parents=True,exist_ok=False)
def load(name,file):
 with np.load(R/name/file) as z:return z['fields'].copy(),z['x_m'].copy()
main,x=load('p0_wave_sparse_pad16_01','p0_main_400.npz');mainz,_=load('p0_main_zoom2_pad16_01','p0_main_400.npz');g,_=load('p0_ghost_main_band_sparse_pad16_01','p0_ghost_400.npz');gz,_=load('p0_ghost_zoom_pad16_01','p0_ghost_400.npz');g8,_=load('p0_ghost_main_band_sparse_pad8_01','p0_ghost_400.npz');dx=x[1]-x[0];X,Y=np.meshgrid(x,x)
def err(a,b):return [float(np.linalg.norm(a[i]-b[i])/np.linalg.norm(b[i])) for i in range(2)]
def norm(a,mask):return np.sqrt(np.sum(abs(a[mask])**2)*dx**2)
def flux(a,mask):return float(.5*np.sum(np.real(a[0]*a[3].conj()-a[1]*a[2].conj())[mask])*dx**2)
def crossbound(a,b,mask):return .5*(norm(a[0],mask)*norm(b[3],mask)+norm(a[1],mask)*norm(b[2],mask)+norm(b[0],mask)*norm(a[3],mask)+norm(b[1],mask)*norm(a[2],mask))
rows=[]
for i,(cx,cy) in enumerate([(0,0),(-250,0),(250,0),(0,-250),(0,250)]):
 mask=(X-cx*1e-6)**2+(Y-cy*1e-6)**2 <=(100e-6)**2
 for pol in range(2):
  m=flux(main[pol],mask);ghost=flux(g[pol],mask);bound=crossbound(main[pol],g[pol],mask);change=crossbound(main[pol],g[pol]-g8[pol],mask)
  rows.append({'p0_circle':i,'polarization':pol,'main_W':m,'ghost_W':ghost,'ghost_over_main':ghost/m,'cross_absolute_bound_over_main':bound/m,'cross_change_pad8_16_bound_over_main':change/m})
whole=np.ones_like(X,dtype=bool)
r={'scope':'400 nm central GH5 mode, 2 polarizations, saved main and first-ghost fields at common 1m P0. Finite Nyquist-limited numerical angular bands, no real aperture/relay/fiber; circles on P0 ONLY. No convergence or physical ghost-leak upper bound claimed.','main_zoom_relative_l2':err(mainz,main),'ghost_zoom_relative_l2':err(gz,g),'whole_main_W':[flux(main[i],whole) for i in range(2)],'whole_ghost_W':[flux(g[i],whole) for i in range(2)],'whole_cross_bound_over_main':[crossbound(main[i],g[i],whole)/flux(main[i],whole) for i in range(2)],'circles':rows,'bound':'Cauchy-Schwarz on symmetrized vector Poynting cross flux; relative to main-only region flux. This bounds these numerical fields, not omitted angular components or actual optics.'}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
