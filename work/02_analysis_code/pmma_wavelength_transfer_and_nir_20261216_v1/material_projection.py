"""Quantify local error projection when the generating material differs from the fitted proxy."""
from itertools import product
from pmma_baseline import OUT,NOMINAL, PARAMS, base, exact_cavity
from designs import csv_table, quadrature_jacobian
from freeze import read,save
import numpy as np

def integrate_projection():
    book=read(OUT/"design_b.json")
    rows=[]
    scenarios=("proxy_low","proxy_high","Cu_linear","rutile_o","rutile_e","PMMA_extrap")
    for r,scenario in product((r for r in book["metrics"] if r["material"]=="II"),scenarios):
        w=np.asarray(r["wavelengths_nm"])
        center=exact_cavity(w,NOMINAL,"II")
        generated=exact_cavity(w,NOMINAL,"II",sensitivity=scenario)
        d=generated-center
        target=np.r_[d.real.T,d.imag.T].reshape(2,len(w),5).transpose(1,0,2).ravel()
        J=quadrature_jacobian(w,NOMINAL,"II")["j_scaled"].reshape(-1,8)
        update,_,rank,_=np.linalg.lstsq(J,target,rcond=None)
        biases=update*base.SCALE_8P*base.UNIT_TO_REPORT_8P
        residual=target-J@update
        rows.append({"design":r["design"],"scenario":scenario,"rank":int(rank),
                     "delta_optical_rms":float(np.sqrt(np.mean(target**2))),
                     "unexplained_rms":float(np.sqrt(np.mean(residual**2))),
                     **{f"projected_bias_{k}":float(v) for k,v in zip(PARAMS,biases)}})
    csv_table(OUT/"b_proxy_local_projection.csv",rows)
    limits={}
    film_keys=[f"projected_bias_{m}" for m in PARAMS[3:7]]
    for scenario in scenarios:
        maxima=max((r for r in rows if r["scenario"]==scenario),key=lambda r:max(abs(r[k]) for k in film_keys))
        limits[scenario]={"window":maxima["design"],"max_projected_film_abs_nm":max(abs(maxima[k]) for k in film_keys)}
    save(OUT/"b_proxy_local_projection_summary.json",limits)
    print("Material mismatch projections:",len(rows),flush=True)

if __name__=="__main__":
    integrate_projection()

