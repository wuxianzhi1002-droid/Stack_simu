"""Ideal incoherent Airy imaging and fiber area integration control.
Not a coherent finite-source or actual OAP relay simulation.
"""
import json
from pathlib import Path
import numpy as np
from scipy.special import j1
from scipy.signal import fftconvolve
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/fiber_incoherent_control_02';O.mkdir(parents=True,exist_ok=False)
centers=np.array([[0,0],[-250,0],[250,0],[0,-250],[0,250]],float)*1e-6;rows=[]
for w in (200.,400.,600.):
 for step in (2.5e-6,1.25e-6):
  N=2*round(1.28e-3/step)+1;x=(np.arange(N)-N//2)*step;X,Y=np.meshgrid(x,x);rad=np.hypot(X,Y);u=2*np.pi*.0125*rad/(w*1e-9);a=np.ones_like(u);sel=u!=0;a[sel]=2*j1(u[sel])/u[sel];psf=a*a;psf/=psf.sum()
  source=(rad<=100e-6).astype(float);source/=source.sum();img=fftconvolve(source,psf,mode='same');matrix=np.empty((5,5))
  for dest in range(5):
   for src in range(5):
    delta=centers[dest]-centers[src];mask=(X-delta[0])**2+(Y-delta[1])**2<=(100e-6)**2;matrix[dest,src]=img[mask].sum()
  rows.append({'wavelength_nm':w,'pixel_um':step*1e6,'matrix':matrix.tolist(),'normalization':'fraction of power emitted by a uniform incoherent 200um disk, with PSF renormalized within finite 2.56mm square','captured_square_fraction':float(img.sum()),'min_matrix':float(matrix.min()),'diagonal_min_max':[float(np.min(np.diag(matrix))),float(np.max(np.diag(matrix)))],'max_offdiagonal':float(np.max(matrix-np.diag(np.diag(matrix))))})
report={'scope':'Hypothetical aberration-free 1:1 scalar incoherent Airy imaging, pupil NA 0.0125 and 200um fiber cores. Neither actual RF complex field nor physical reflective relay, and source may not satisfy incoherent object assumption. This is a geometry/implementation control only.','centers_um':(centers*1e6).tolist(),'domain_mm':2.56,'rows':rows,'fiber_reference':'Thorlabs UM22-200 historical datasheet: 200 ±4 um core, 220 ±4 um cladding, 239 ±5 um coating, NA 0.22 ±0.02; 3mm jacket cannot be packed at 250um pitch. Confirm current availability and actual ferrule.','reference_url':'https://www.thorlabs.com/catalogpages/Obsolete/2015/M22L02.PDF'}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps([{'wavelength_nm':r['wavelength_nm'],'pixel_um':r['pixel_um'],'diagonal':r['diagonal_min_max'],'max_offdiagonal':r['max_offdiagonal']} for r in rows],indent=2))
