"""Independent CPU direct mode sums versus saved GPU node; no upstream recalculation."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';w=199.;src=R/'wave_00199p000';node=R/'aggregate_199_control_01';O=R/'aggregate_cpu_audit_199_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_199.000000.json').read_text(encoding='utf-8'));result=json.loads((node/'report.json').read_text()); z=np.load(node/'node.npz');slow=z['slow_opd_m'];v0=np.exp(1j*np.arange(13)*z['phi']);gpu=[np.einsum('i,rij,j->r',v0,z['gram_a'],v0.conj()).real,np.einsum('i,srij,j->sr',v0,z['gram_b'],v0.conj()).real,np.einsum('i,srij,j->sr',v0,z['gram_cross_slow'],v0.conj()),z['reference_arm_a'],z['reference_arm_b'],z['reference_cross_slow']];cpu=[np.zeros_like(x) for x in gpu];rows=[]
for point in meta['source_tables']['5']:
 for pol in (0,1):
  q=src/point['id']; rec=json.loads((q/f'pol{pol}.json').read_text()); f=q/f'pol{pol}.npz'; assert hashlib.sha256(f.read_bytes()).hexdigest()==rec['checkpoint_sha256'];d=np.load(f);phase=np.exp(1j*np.arange(13)*d['phi']);weight=rec['source_weight_including_polarization'];old=d['slow_opd_m'];interp=lambda x:CubicSpline(old,x,axis=0)(slow)
  cpu[0]+=weight*np.einsum('i,rij,j->r',phase,d['gram_a'],phase.conj()).real;cpu[1]+=weight*np.einsum('i,srij,j->sr',phase,interp(d['gram_b']),phase.conj()).real;cpu[2]+=weight*np.einsum('i,srij,j->sr',phase,interp(d['gram_cross_slow']),phase.conj());cpu[3]+=weight*d['reference_arm_a'];cpu[4]+=weight*interp(d['reference_arm_b']);cpu[5]+=weight*interp(d['reference_cross_slow']);rows.append({'mode':point['id'],'pol':pol,'nodes':len(old),'sha256':rec['checkpoint_sha256']})
metrics={};names=['sample_arm_a','sample_arm_b','sample_cross','reference_arm_a','reference_arm_b','reference_cross']
for i,name in enumerate(names):
 den=np.maximum(abs(cpu[0 if i<3 else 3]),1e-300); metrics[name]=float(np.max(abs(gpu[i]-cpu[i])/den))
O.mkdir();r={'scope':'Independent numpy/scipy direct per-mode weighted observable sums at 33 common OPD points, versus GPU aggregated Gram; checks summation, scan interpolation and phase only, not spectral interpolation or upstream convergence.','wavelength_nm':w,'n_mode_pol':len(rows),'max_abs_error_over_each_channel_arm_a':metrics,'inputs':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='inputs'},indent=2))
