"""Independent same-model numerical closure, not a blind result."""
import json,time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from fit_model import m
from shared_fts import SharedFTS
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";old=R/"work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/parallel_aligned/full13_scan/eq_band_dc/fft_complex_full.npy";F=np.load(old,mmap_mode="r");op=SharedFTS(F[2]);true=np.array([97.3,.004,-.005,26.,9.,43.,35.]);t=time.perf_counter();sample=op.project(m.reflect(op.wave,true));std=np.asarray(F[2])[:,op.target_idx];sigma=np.full(5,1.);idx=np.arange(0,len(op.target_wave),16);w=op.target_wave[idx];sm=sample[:,idx];st=std[:,idx]
def fun(x):
 v=(sm+st*m.reflect(w,x*m.SCALE));return np.r_[v.real.ravel(),v.imag.ravel()]/np.sqrt(v.size*2)
start=true+np.array([.002,.00005,-.00005,.2,-.2,.2,-.2]);fit=least_squares(fun,start/m.SCALE,bounds=(m.LO/m.SCALE,m.HI/m.SCALE),max_nfev=30,xtol=1e-11,ftol=1e-11,gtol=1e-14);result=fit.x*m.SCALE;(B/"synthetic_closure_point.json").write_text(json.dumps({"purpose":"non-blind independent same-model synthetic finite-scan data, point-frequency fit qualification only","generator_parameters":true.tolist(),"recovered":result.tolist(),"difference":(result-true).tolist(),"success":bool(fit.success),"nfev":int(fit.nfev),"objective":float(fun(fit.x)@fun(fit.x)),"seconds":time.perf_counter()-t},indent=2));print("synthetic closure complete",flush=True)
