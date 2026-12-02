"""Constant/linear complex envelope: clipped hat-Filon vs independent adaptive integral."""
from pathlib import Path
import json,numpy as np
from scipy.integrate import quad_vec
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/filon_analytic_control_01'
if O.exists():raise FileExistsError(O)
lo=.23;hi=9.74;ds=1.;nodes=np.arange(np.ceil(lo),np.floor(hi)+1)*ds;x,w=np.polynomial.legendre.leggauss(8)
def gl(a,b,fun):
 u=(a+b)/2+(b-a)/2*x;return np.sum((b-a)/2*w*fun(u))
rows=[]
for slope in (0j,.031-.027j):
 fun=lambda s:(.8+.2j)+slope*s
 for t in (0.,.05,.2,.4,.5):
  phase=lambda s:np.exp(-2j*np.pi*s*t);hat=ds*np.sinc(ds*t)**2*np.sum(fun(nodes)*phase(nodes));n0=nodes[0];n1=nodes[-1]
  left=gl(n0-ds,n0,lambda s:fun(n0)*((s-(n0-ds))/ds)*phase(s));right=gl(n1,n1+ds,lambda s:fun(n1)*(((n1+ds)-s)/ds)*phase(s));realleft=gl(lo,n0,lambda s:fun(s)*phase(s));realright=gl(n1,hi,lambda s:fun(s)*phase(s));got=hat-left-right+realleft+realright;expected=quad_vec(lambda s:fun(s)*phase(s),lo,hi,epsabs=1e-13,epsrel=1e-13)[0];rows.append({'slope_real':slope.real,'slope_imag':slope.imag,'opd_times_ds':t,'abs_error':float(abs(got-expected)),'relative_error':float(abs(got-expected)/max(abs(expected),1e-300))})
O.mkdir();r={'scope':'Synthetic constant/linear complex spectra; full hat-sinc formula, subtract virtual triangles and add true clipped ends, independent adaptive quadrature.','rows':rows,'max_abs_error':max(x['abs_error'] for x in rows),'max_relative_error':max(x['relative_error'] for x in rows)};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
