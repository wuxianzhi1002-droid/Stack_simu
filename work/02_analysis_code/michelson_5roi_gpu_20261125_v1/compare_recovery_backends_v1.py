"""Independent CPU/GPU same-input small-band recovery comparison."""
import argparse,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--cpu',type=Path,required=True);p.add_argument('--gpu',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
x=np.load(a.cpu/'data.npz');y=np.load(a.gpu/'data.npz');assert set(x.files)==set(y.files);rows={}
for key in x.files:
 u=x[key];v=y[key];assert u.shape==v.shape
 if u.dtype==bool:rows[key]={'mismatch':int(np.count_nonzero(u!=v))};continue
 m=np.isfinite(u)&np.isfinite(v);assert np.array_equal(np.isfinite(u),np.isfinite(v));den=max(float(np.max(abs(u[m]))) if m.any() else 0.,1e-300);rows[key]={'max_abs_over_cpu_peak':float(np.max(abs(u[m]-v[m]))/den) if m.any() else 0.}
O.mkdir(parents=True);out={'scope':'Same local five-node UV sample/PEC pipeline; not an all-band validation.','rows':rows};(O/'report.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
