"""13-path complex field SVD by a small Hermitian Gram at 400nm."""
import json,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'rf_svd_400_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'rf_path_basis_400_01/rf_path_basis.npz') as z:paths=z['paths'].copy();phi=z['phi'].copy()
Us=[];ranks=[];rows=[];t0=time.perf_counter();tol=1e-6
for pol in range(2):
 P=paths[pol].reshape(13,-1);scale=np.linalg.norm(P);Q=P/scale;G=Q@Q.conj().T;vals,U=np.linalg.eigh(G);order=np.argsort(vals)[::-1];vals=np.maximum(vals[order],0);U=U[:,order];basis=U.conj().T@P;v=np.exp(1j*np.arange(13)*phi[pol]);target=v@P;trials=[]
 for rank in range(1,14):
  sample=(v@U[:,:rank])@basis[:rank];err=float(np.linalg.norm(sample-target)/np.linalg.norm(target));energy=float(np.sqrt(max(0,float(np.sum(vals[rank:]))/float(np.sum(vals)))));trials.append({'rank':rank,'frobenius_residual_estimate':energy,'sample_total_relative_l2':err})
 rank=next(q['rank'] for q in trials if q['frobenius_residual_estimate']<=tol and q['sample_total_relative_l2']<=tol)
 residual=P-U[:,:rank]@basis[:rank];perpath=(np.linalg.norm(residual,axis=1)/np.maximum(np.linalg.norm(P,axis=1),1e-300)).tolist();actual=float(np.linalg.norm(residual)/scale)
 rows.append({'polarization':pol,'selected_rank':rank,'target_relative_field_tolerance':tol,'actual_frobenius_relative':actual,'per_path_relative_errors':perpath,'eigenvalues':vals.tolist(),'trials':trials});Us.append(U);ranks.append(rank)
np.savez_compressed(O/'basis_coefficients.npz',U=np.array(Us),ranks=np.array(ranks),phi=phi)
r={'scope':'400nm one GH5 mode, two polarizations, 13 RF path fields. Exact linear decomposition and truncation diagnostics at RF, not an output Gram or fullband qualification. Selection requires both total-field and Frobenius residual <=1e-6. Weak individual paths may have much larger relative errors; full output Gram must be checked.','seconds':time.perf_counter()-t0,'rows':rows}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
