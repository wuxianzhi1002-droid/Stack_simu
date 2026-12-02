"""200nm off-axis saved CPU P0 and relay vector/flux/cross equivalence."""
import json,time,hashlib
from pathlib import Path
import numpy as np,cupy as cp,cufinufft
from p0_operator_gpu_v1 import P0OperatorGPU
from fast_relay_operator_gpu_v1 import FastRelayGPU
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';I=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_inputs_200_01/controls.npz';O=ROOT/'output/operator_200_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_200.000000.json').read_text());start=time.perf_counter()
with np.load(I) as z:cpu={k:z[k].copy() for k in z.files}
t0=time.perf_counter();p0=P0OperatorGPU(meta);relay=FastRelayGPU(meta,R/'vector_fts_200_16mm_01/transfer.npz');cp.cuda.Stream.null.synchronize();init=time.perf_counter()-t0;rows=[];peak=0
for pol in (0,1):
 t0=time.perf_counter();rf=cp.asarray(cpu['rf'][pol]);P=p0.apply(rf);cp.cuda.Stream.null.synchronize();p0time=time.perf_counter()-t0;reference=cp.asarray(cpu['p0'][pol]);p0err=float(cp.linalg.norm(P-reference)/cp.linalg.norm(reference));t0=time.perf_counter();fa,fb=relay.spectral(P);A=relay.apply(fa);cp.cuda.Stream.null.synchronize();atime=time.perf_counter()-t0;Aref=cp.asarray(cpu[f'fiber_field_a_pol{pol}']);aerr=float(cp.linalg.norm(A-Aref)/cp.linalg.norm(Aref));pa=relay.powers(A);pa0=cp.asarray(cpu[f'arm_a_W_pol{pol}']);paerr=float(cp.max(cp.abs(pa-pa0)/cp.maximum(cp.abs(pa0),1e-300)));pbs=[];ces=[];t0=time.perf_counter()
 for j,s in enumerate(cpu['slow_opd_m']):
  B=relay.apply(fb*cp.exp(1j*relay.k*relay.qz*float(s)));pb=relay.powers(B);cross=relay.crosses(A,B)*cp.exp(1j*relay.k*float(s));pr=cp.asarray(cpu[f'arm_b_slow_W_pol{pol}'][j]);cr=cp.asarray(cpu[f'cross_slow_pol{pol}'][j]);pbs.append(float(cp.max(cp.abs(pb-pr)/cp.maximum(cp.abs(pr),1e-300))));ces.append(float(cp.max(cp.abs(cross-cr)/cp.maximum(cp.abs(pa0),1e-300))))
 cp.cuda.Stream.null.synchronize();stime=time.perf_counter()-t0;used,total=cp.cuda.runtime.memGetInfo();peak=max(peak,total-used);rows.append({'polarization':pol,'p0_complex_relative_l2':p0err,'fiber_arm_a_complex_relative_l2':aerr,'arm_a_power_max_relative':paerr,'arm_b_power_max_relative':max(pbs),'cross_max_abs_over_cpu_arm_a':max(ces),'p0_s':p0time,'fts_and_arm_a_s':atime,'nine_scan_s':stime});print(json.dumps(rows[-1]),flush=True)
r={'scope':'200nm mode 0_0 saved CPU RF, P0 and fast relay, same 16mm fixed layout; NOT whole science qualification, no upstream convergence test.','dtype':'complex128/float64','device_count':int(cp.cuda.runtime.getDeviceCount()),'init_s':init,'elapsed_s':time.perf_counter()-start,'observed_used_gpu_bytes':int(peak),'rows':rows,'strict_gate':bool(all(max(x['p0_complex_relative_l2'],x['fiber_arm_a_complex_relative_l2'],x['arm_a_power_max_relative'],x['arm_b_power_max_relative'],x['cross_max_abs_over_cpu_arm_a'])<1e-5 for x in rows))};O.mkdir(parents=True);(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
if not r['strict_gate']:raise ValueError('CPU/GPU operator control failed')
