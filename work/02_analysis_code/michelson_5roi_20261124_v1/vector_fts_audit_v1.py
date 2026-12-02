"""Independent normal-chief amplitude bookkeeping for FTS Jones chain."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'vector_fts_audit_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'vector_fts_transfer_01/transfer.npz') as z:A=z['J_reflected'][0,0];B=z['J_transmitted'][0,0]
n=1.470127387399971;ci=1/np.sqrt(2);ct=np.sqrt(1-(1-ci*ci)/n**2);m=.7+7j;M=abs((1-m)/(1+m))**2
out=[]
for i,pol in [(0,'p'),(1,'s')]:
 R0=((n*ci-ct)/(n*ci+ct))**2 if pol=='p' else ((ci-n*ct)/(ci+n*ct))**2;T=1-R0
 predA=R0*T**6*M;predB=R0*T**4*M;measA=abs(A[i,i])**2;measB=abs(B[i,i])**2
 out.append({'polarization':pol,'surface_R':R0,'metal_reflectance':M,'measured_A':measA,'predicted_A':predA,'measured_B':measB,'predicted_B':predB,'relative_error_A':float(measA/predA-1),'relative_error_B':float(measB/predB-1),'transmission_count_A':6,'transmission_count_B':4})
report={'scope':'Chief ray single-interface Jones power check only, no coating measurement or full vector-wave qualification.','results':out,'correction':'Earlier uncoated_bs_control_01 assumed six transmission interfaces in both arms. Internal beamsplitter reflection makes B use four transmissions; that old result is incorrect and must not be reused.'}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
