"""Bounded batched-vs-serial relay on two real 600 nm source polarizations."""
import json,time
from pathlib import Path
import numpy as np
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'relay_batch_probe_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_600.000000.json').read_text());relay=FastRelay(meta,R/'vector_fts_600_16mm_01/transfer.npz')
with np.load(R/'p0_600_mode22_16mm_01/p0_main_field.npz') as z:E=z['fields'][:,:2].copy()
F=np.array([relay.spectral(e)[1] for e in E]);t=time.perf_counter();ref=np.array([relay.apply(x) for x in F]);serial=time.perf_counter()-t
t=time.perf_counter();x=np.fft.ifft2(F,axes=(-2,-1));x=np.einsum('ij,bjyx->biyx',relay.Jconst,x);m=relay.zy1(relay.zx1(x*relay.pre1,axis=-1),axis=-2);m*=relay.p1[None,None,:,None]*relay.p1[None,None,None,:]*relay.post1[None,None];out=relay.zy2(relay.zx2(m*relay.pre2,axis=-1),axis=-2);out*=relay.py[None,None,:,None]*relay.px[None,None,None,:];out*=relay.post2[None,None];batch=time.perf_counter()-t
err=float(np.linalg.norm(out-ref)/np.linalg.norm(ref));O.mkdir();r={'scope':'Two actual 600 nm source polarization wavefields, same FTS arm, serial vs vectorized fixed relay; concurrent jobs, wall time not exclusive.','serial_s':serial,'batch_s':batch,'serial_over_batch':serial/batch,'relative_field_error':err};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
