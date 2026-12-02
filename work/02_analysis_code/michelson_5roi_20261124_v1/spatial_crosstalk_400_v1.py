"""Virtual disjoint RF-region to five-fiber power matrix, one saved source mode."""
import json,time
from pathlib import Path
import numpy as np
from p0_operator_v1 import P0Operator
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'spatial_crosstalk_400_mode22_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_400.000000.json').read_text());p=P0Operator(meta);relay=FastRelay(meta,R/'vector_fts_400_16mm_01/transfer.npz')
with np.load(R/'rf_control_01/rf_return_central_400nm.npz') as z:field=z['field'].copy();x=z['x_m'].copy()
X,Y=np.meshgrid(x,x);centers=np.array([[0,0],[-250,0],[250,0],[0,-250],[0,250]])*1e-6;opd=np.array([-.008,0.,.008]);A=np.zeros((2,5,5));B=np.zeros((2,3,5,5));C=np.zeros((2,3,5,5),complex);times=[]
for pol in range(2):
 for j,(cx,cy) in enumerate(centers):
  t=time.perf_counter();mask=(X-cx)**2+(Y-cy)**2<=(100e-6)**2;E=p.apply(field[pol]*mask);fa,fb=relay.spectral(E);aa=relay.apply(fa);A[pol,:,j]=relay.powers(aa)
  for i,s in enumerate(opd):
   bb=relay.apply(fb*np.exp(1j*relay.k*relay.qz*s));B[pol,i,:,j]=relay.powers(bb);C[pol,i,:,j]=relay.crosses(aa,bb)*np.exp(1j*relay.k*s)
  times.append(time.perf_counter()-t);print('pol region',pol,j,'seconds',round(times[-1],2),flush=True)
avgA=A.mean(axis=0);matrix=avgA/np.maximum(avgA.sum(axis=0,keepdims=True),1e-300);O.mkdir()
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,arm_a=A,arm_b=B,cross_slow=C,opd_m=opd,conditional_matrix=matrix)
r={'scope':'Virtual binary RF-plane circle decomposition of one actual 400nm GH5 source mode, two polarizations propagated incoherently; no physical RF mask in proposed device. Each column independently launches only that region. Other RF regions omitted; original regions can interfere and their powers are not additive. Input truncation introduces boundary diffraction. No ghost, full source, all wavelengths or hardware claim.','denominator':'For each isolated RF input circle, sum of five output arm-A fiber powers; conditional redistribution only, excludes light outside five cores and does not quantify absolute throughput.','rows_output_fibers_columns_rf_regions':matrix.tolist(),'max_off_diagonal':float(np.max(matrix-np.diag(np.diag(matrix)))),'seconds_per_region':times,'centers_rf_um':(centers*1e6).tolist()};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
