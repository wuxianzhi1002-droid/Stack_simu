import numpy as np,json
from pathlib import Path
from fit_model import Model
from shared_fts import SharedFTS
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";src=R/"work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/observation_parallel_aligned.npz";ff=R/"work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/parallel_aligned/full13_scan/eq_band_dc/fft_complex_full.npy";d=Model(src,"A");op=SharedFTS(np.load(ff,mmap_mode="r")[2]);u=np.array([99.25,.004,-.005,26,9,43,35]);r,j=d.finite_with_jac(u,op);err=[]
for k in [0,1,3]:
 h=[1e-6,1e-7,0,1e-4][k];p=u.copy();q=u.copy();p[k]+=h;q[k]-=h;z=(d.finite(p,op)-d.finite(q,op))/(2*h);err.append(float(np.linalg.norm(z-j[:,k])/np.linalg.norm(z)))
(B/"finite_jacobian_qualification.json").write_text(json.dumps({"tested_parameters":[0,1,3],"relative_errors":err},indent=2));print("finite Jacobian checked",err,flush=True)
