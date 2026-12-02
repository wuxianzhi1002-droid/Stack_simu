"""Bounded profiling of one real 400 nm mode; not an added source result."""
import time,json,sys,os
from pathlib import Path
import numpy as np,finufft
from p0_operator_v1 import P0Operator
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import base_cavity,mode_cavity,source_field
O=R/'profile_gram_stages_400_01'
if O.exists():raise FileExistsError(O)
tim={};t=time.perf_counter();meta=json.loads((D/'field_400.000000.json').read_text());cfg=json.loads((B/'code/config.json').read_text());
with np.load(D/meta['file']) as z:env=z['envelope'].copy()
eq=build_equations(np,finufft,False);base=base_cavity(eq,np,400,meta['carrier'],cfg);point=next(x for x in meta['source_tables']['5'] if x['id']=='2_2');inc=source_field(np,base,np.fft.fft2(env),point,0);c=mode_cavity(base,np,point['carrier'],inc);tim['load_init_source_s']=time.perf_counter()-t
t=time.perf_counter();paths=c.paths(returns=12);tim['rf_13_paths_s']=time.perf_counter()-t;t=time.perf_counter();P=paths.reshape(13,-1);Q=P/np.linalg.norm(P);val,U=np.linalg.eigh(Q@Q.conj().T);U=U[:,np.argsort(val)[::-1]];basis=U.conj().T@P;tim['gram_eigh_and_basis_13_s']=time.perf_counter()-t
t=time.perf_counter();p=P0Operator(meta);tim['p0_init_s']=time.perf_counter()-t;t=time.perf_counter();relay=FastRelay(meta,R/'vector_fts_400_16mm_01/transfer.npz');tim['relay_init_s']=time.perf_counter()-t
t=time.perf_counter();E=p.apply(basis[0].reshape(2,512,512));tim['p0_one_basis_s']=time.perf_counter()-t;t=time.perf_counter();fa,fb=relay.spectral(E);tim['fts_both_arms_s']=time.perf_counter()-t;t=time.perf_counter();A=relay.apply(fa);tim['relay_one_arm_s']=time.perf_counter()-t;t=time.perf_counter();BB=relay.apply(fb*np.exp(1j*relay.k*relay.qz*.008));tim['relay_one_scan_arm_s']=time.perf_counter()-t;t=time.perf_counter();powers=relay.powers(A);cross=relay.crosses(A,BB);tim['five_core_reduce_s']=time.perf_counter()-t
O.mkdir();out={'scope':'Single 400nm central mode, first RF SVD basis, stage wall times under simultaneous local jobs; not exclusive benchmark. Saved geometry and original frozen source.','pid':os.getpid(),'seconds':tim,'retained_fourier_plan_reused':True,'core_powers':powers.tolist(),'cross_abs':abs(cross).tolist()};(O/'report.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
