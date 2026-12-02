import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from forward_model import reflect,residual_and_jac,LO,HI,SCALE
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1';w=np.linspace(211,589,2201);known=np.array([98.37,-.009,.004,27.,15.,36.,46.]);initial=np.array([98.35,-.006,.001,24.,12.,42.,42.]);
class D:pass
d=D();d.w=w;d.sigma=np.ones(5);d.calls=0;d.standard=np.exp(1j*(w[None,:]/723+np.arange(5)[:,None]*.31))*np.exp(-((w-400)/200)**2)[None,:];d.sample=-d.standard*reflect(w,known);cache={}
def ev(x):
 key=np.ascontiguousarray(x).tobytes()
 if key not in cache:
  r,j=residual_and_jac(d,x*SCALE);cache.clear();cache[key]=(r,j*SCALE[None,:])
 return cache[key]
f=least_squares(lambda x:ev(x)[0],initial/SCALE,jac=lambda x:ev(x)[1],bounds=(LO/SCALE,HI/SCALE),max_nfev=100,ftol=1e-12,xtol=1e-12,gtol=1e-12);u=f.x*SCALE;r,_=ev(f.x);v={'synthetic_known_only_for_validation':known.tolist(),'initial_nontruth':initial.tolist(),'recovered':u.tolist(),'absolute_parameter_difference':abs(u-known).tolist(),'residual_rms':float(np.sqrt(np.mean(r*r))),'success':bool(f.success),'message':f.message,'nfev':f.nfev,'note':'independent same-proxy synthetic closure; not used to initialize observational fits; not model-discrepancy or hardware qualification'};(O/'synthetic_recovery.json').write_text(json.dumps(v,indent=2));print(json.dumps(v,indent=2))
