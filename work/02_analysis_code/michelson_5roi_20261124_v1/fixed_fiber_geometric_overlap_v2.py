"""Fixed fibre array geometric overlap for saved unified ray Jacobians.
Uniform incoherent RF disks; no field propagation, diffraction or pupil clipping.
"""
import json
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'fixed_fiber_geometric_overlap_02';O.mkdir(parents=True,exist_ok=False)
a=json.loads((R/'fixed_plate_mapping_01/mapping.json').read_text(encoding='utf8'));cent=np.array(a['fixed_fiber_centers_mm']);rows=a['summary'];r,w=leggauss(64);r=np.sqrt((r+1)/2)*.1;w=w/2;theta=2*np.pi*(np.arange(256)+.5)/256;X=(r[:,None]*np.cos(theta)).ravel();Y=(r[:,None]*np.sin(theta)).ravel();weights=np.repeat(w/256,256);assert abs(weights.sum()-1)<1e-12
results=[]
for row in rows:
 wv=row['wavelength_nm'];J=np.array(row['jacobian']);err=np.array(row['fixed_fiber_offsets_um'])/1000.;mapped=np.column_stack((X,Y))@J.T
 for name,shift in [('fixed_plate_calibrated_400',0.)]:
  fiber=cent+np.array([shift,0]);mat=np.zeros((5,5))
  for src in range(5):
   image=cent[src]+err[src]+mapped
   for dest in range(5):mat[dest,src]=weights[np.sum((image-fiber[dest])**2,axis=1)<=.1**2].sum()
  results.append({'wavelength_nm':wv,'arm':row['arm'],'calibration':name,'matrix':mat.tolist(),'diagonal':np.diag(mat).tolist(),'maximum_offdiagonal':float(np.max(mat-np.diag(np.diag(mat))))})
report={'scope':'Geometrical overlap only: each uniform 200um RF disk is mapped by saved local affine ray Jacobian to image plane, then integrated in fixed 200um fiber circles. No diffraction, wavefront, ghost, fiber modal acceptance or true sample intensity. Columns normalize to power of each uniform source disk; row=detector.','fixed_plate_normal_thickness_mm':a['plate']['normal_thickness_mm'], 'quadrature_radial':64,'quadrature_azimuthal':256,'results':results}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
for wv in (200.,400.,600.):
 for c in ('fixed_plate_calibrated_400',):
  q=next(x for x in results if x['wavelength_nm']==wv and x['arm']=='reflected' and x['calibration']==c);print(wv,c,'diag',q['diagonal'],'max offdiag',q['maximum_offdiagonal'])
