"""Compare interpolant choices on eight untouched holdout fields, no new physics."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.interpolate import CubicSpline,BarycentricInterpolator
from spectrum_core_v2 import SpectralModel,ROOT,D,B
R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';F=R/'postproduction_final_01';N=R/'collected_production_01/nodes';O=R/'uv_interp_method_audit_01'
if O.exists():raise FileExistsError(O)
cfg=json.loads((B/'code/config.json').read_text());waves=sorted(float(x.stem.split('_')[1]) for x in D.glob('field_*.json'));holds=cfg['native_holdout_nm'];knots=[w for w in waves if w not in holds];model=SpectralModel(knots,[N/('wave_'+('%09.3f'%w).replace('.','p'))/'node.npz' for w in knots]);K=np.array(knots);n=len(K)
def weights(method,w):
 if method=='notaknot':return CubicSpline(K,np.eye(n),axis=0)(w)
 if method=='natural':return CubicSpline(K,np.eye(n),axis=0,bc_type='natural')(w)
 if method=='wavenumber':
  x=1/K;order=np.argsort(x);return CubicSpline(x[order],np.eye(n)[order],axis=0)(1/w)
 order=int(method.split('_')[1]);selected=np.sort(np.argsort(abs(K-w))[:order]);return BarycentricInterpolator(K[selected],np.eye(n)[selected],axis=0)(w)
rows=[]
for method in ('notaknot','natural','wavenumber','local_4','local_5','local_6','local_8'):
 model.spline=lambda x,method=method:np.stack([weights(method,float(w)) for w in np.atleast_1d(x)])
 for w in holds:
  p=N/('wave_'+('%09.3f'%w).replace('.','p'));z=np.load(p/'node.npz');pred=model.evaluate([w]);v=np.exp(1j*np.arange(13)*z['phi']);sa=np.einsum('i,rij,j->r',v,z['gram_a'],v.conj()).real;ra=z['reference_arm_a'];true=sa/ra;estimate=pred['sample_arm_a'][0]/pred['reference_arm_a'][0];e=abs(estimate-true);rows.append({'method':method,'holdout_nm':w,'per_channel_abs_error':e.tolist(),'max_abs':float(np.max(e)),'pass_2e-5':bool(np.max(e)<2e-5),'nearest_support_nm':K[np.argsort(abs(K-w))[:8]].tolist()})
O.mkdir();report={'scope':'All 8 original source-field holdouts excluded from support. Different interpolants use same frozen nodes, physics, phase factor and target. Selecting a method on holdouts risks tuning bias; untested wavelengths are not independently validated.','rows':rows};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps([x for x in rows if x['holdout_nm']==201.113],indent=2))
