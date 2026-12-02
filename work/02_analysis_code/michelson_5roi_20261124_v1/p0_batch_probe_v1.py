"""Bounded two-RF-path batch projection against the validated P0 operator."""
import json,time
from pathlib import Path
import numpy as np
from p0_operator_v1 import P0Operator
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'p0_batch_probe_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_400.000000.json').read_text());p=P0Operator(meta)
with np.load(R/'rf_path_basis_400_01/rf_path_basis.npz') as z:fields=z['paths'][0,:2].copy()
t=time.perf_counter();ref=np.array([p.apply(e) for e in fields]);serial=time.perf_counter()-t
t=time.perf_counter();f=p.zy(p.zx(fields,axis=-1),axis=-2).reshape(len(fields),2,-1)/p.Nin**2;ez=-(p.kx[None,:]*f[:,0]+p.ky[None,:]*f[:,1])/p.kz[None,:];E=np.stack((f[:,0],f[:,1],ez),axis=-1)@p.B.T;es=np.sum(E*p.s1,axis=-1);ep=np.sum(E*p.pi1,axis=-1);Et=p.ts[None,:,None]*es[:,:,None]*p.s1+p.tp[None,:,None]*ep[:,:,None]*p.pt1;es=np.sum(Et*p.s2,axis=-1);ep=np.sum(Et*p.pi2,axis=-1);Er=p.rs[None,:,None]*es[:,:,None]*p.s2+p.rp[None,:,None]*ep[:,:,None]*p.pr2;coeff=np.stack([np.einsum('bki,i->bk',Er,p.B0[:,0]),np.einsum('bki,i->bk',Er,p.B0[:,1])],axis=1)*p.phase;out=np.array([p.plan.execute(np.ascontiguousarray(row[:,p.mask])) for row in coeff]);batched=time.perf_counter()-t
err=float(np.linalg.norm(out-ref)/np.linalg.norm(ref));O.mkdir();r={'scope':'Two saved complex RF paths, same 400nm mode/polarization, batched CZT/Jones with unchanged reused 2-component NUFFT plan versus serial P0; concurrent local load.','serial_s':serial,'batched_s':batched,'serial_over_batch':serial/batched,'relative_field_error':err};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
