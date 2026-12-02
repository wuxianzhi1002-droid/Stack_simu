import json,sys,time,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R/'work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1'));from forward_model import Dataset,LO,HI,SCALE,residual_and_jac
B=R/'work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1';O=R/'work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1';p=B/'run_v2/parallel_full/sealed_fit.json';old=json.loads(p.read_text());obs=B/'observation_parallel_aligned.npz';d=Dataset(obs,stride=1);u=np.array(old['parameters']);cache={};t=time.perf_counter()
def ev(x):
 k=np.ascontiguousarray(x).tobytes()
 if k not in cache:
  rr,jj=residual_and_jac(d,x*SCALE);cache.clear();cache[k]=(rr,jj*SCALE[None,:])
 return cache[k]
r0,J=ev(u/SCALE);fit=least_squares(lambda x:ev(x)[0],u/SCALE,jac=lambda x:ev(x)[1],bounds=(LO/SCALE,HI/SCALE),max_nfev=10,ftol=1e-10,xtol=1e-10,gtol=1e-10);r,j=ev(fit.x);v=fit.x*SCALE;out={'purpose':'A0 reproduction only, NOT a blind evaluation or independent sample','old_sealed_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'observation_sha256':hashlib.sha256(obs.read_bytes()).hexdigest(),'old_L_um':u[0],'reproduced_L_um':v[0],'delta_nm':(v[0]-u[0])*1000,'old_objective':old['native_objective'],'objective_at_saved':float(r0@r0),'objective_reoptimized':float(r@r),'delta_all_parameters':(v-u).tolist(),'nfev':fit.nfev,'elapsed_s':time.perf_counter()-t,'criterion':'numerical closure to old sealed result; sample only used for qualification'};(O/'a0_reproduction.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
