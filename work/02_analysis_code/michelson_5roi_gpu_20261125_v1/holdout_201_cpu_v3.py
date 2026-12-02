"""Independent 201.113nm actual 50-mode node holdout from adjacent 4 nodes."""
import json,hashlib
from pathlib import Path
import numpy as np
from spectrum_core_v2 import SpectralModel
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';BASE=R/'aggregate_cpu_fullband_01';O=R/'holdout_201_local_02'; knots=[199.,200.,204.,209.]; hold=201.113
if O.exists():raise FileExistsError(O)
def folder(w):return BASE/('wave_'+('%09.3f'%w).replace('.','p'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for w in knots+[hold]:
 f=folder(w);report=json.loads((f/'report.json').read_text());assert report['node_sha256']==sha(f/'node.npz') and report['modes_polarizations']==50
model=SpectralModel(knots,[folder(x)/'node.npz' for x in knots]);pred=model.evaluate([hold]);z=np.load(folder(hold)/'node.npz');v=np.exp(1j*np.arange(13)*z['phi']);actual={'sample_arm_a':np.einsum('i,rij,j->r',v,z['gram_a'],v.conj()).real,'sample_arm_b':np.einsum('i,srij,j->sr',v,z['gram_b'],v.conj()).real,'sample_cross_slow':np.einsum('i,srij,j->sr',v,z['gram_cross_slow'],v.conj()),'reference_arm_a':z['reference_arm_a'],'reference_arm_b':z['reference_arm_b'],'reference_cross_slow':z['reference_cross_slow']};errors={}
for k,x in actual.items():
 a=pred[k][0];den=np.maximum(abs(actual['sample_arm_a' if k.startswith('sample') else 'reference_arm_a']),1e-300);e=abs(a-x)/den;errors[k]={'max_all_opd':float(np.max(e)),'per_channel':np.max(e,axis=0).tolist() if e.ndim==2 else e.tolist(),'at_zpd':e[len(e)//2].tolist() if e.ndim==2 else e.tolist()}
ratio_actual=actual['sample_arm_a']/actual['reference_arm_a'];ratio_pred=pred['sample_arm_a'][0]/pred['reference_arm_a'][0];ratioerr=abs(ratio_pred-ratio_actual);
O.mkdir();report={'arm_a_sample_to_reference_ratio_abs_error_per_channel':ratioerr.tolist(),'legacy_ratio_gate_2e-5_pass':bool(np.max(ratioerr)<2e-5),'scope':'Actual retained 201.113nm independent node excluded from four neighboring wavelength knots; Gram central-coefficient separation and fixed-layout common OPD. Local preliminary sparse UV control, not fullband interpolation validation.','knots_nm':knots,'holdout_nm':hold,'errors_abs_over_each_channel_corresponding_actual_arm_a':errors,'node_sha256':{str(w):sha(folder(w)/'node.npz') for w in knots+[hold]}};(O/'report.json').write_text(json.dumps(report,indent=2));np.savez_compressed(O/'data.npz',slow_opd_m=z['slow_opd_m'],**{f'actual_{k}':x for k,x in actual.items()},**{f'predicted_{k}':x[0] for k,x in pred.items()});print(json.dumps(report,indent=2))
