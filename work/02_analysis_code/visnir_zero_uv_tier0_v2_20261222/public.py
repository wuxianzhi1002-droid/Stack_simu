"""Frozen public optical model, recipes, calibration and protocol paths."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[var] = "1"

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/"work/04_results_and_datasets"/HERE.name
V1=HERE.with_name("visnir_zero_uv_tier0_remediation_20261221_v1")
V1_OUT=OUT.with_name(V1.name)
REPORT=ROOT/"wiki/04_Experiments/VisNIR_ZeroUV_Tier0_V2_Signoff_20261222.md"
ATTACHMENT=Path(os.getenv("VISNIR_STAGE_A_REVIEW", "C:/Users/wuxianzhi/AppData/Roaming/orca/agent-session-attachments/37711573-b7a9-49ba-a84f-1422af2991e2/visnir_stage_a_independent_review_5b858d3e343a.md"))
sys.path.insert(0,str(V1))

import numpy as np
from scipy.special import ndtr
from common import (GEOM, LO, HI, SCALE, NOMINAL, Q_E, OLD_OUT, pb, optical, opd, design_matrix,
                    atomic_json, read_json, file_sha256, path_transmission, write_csv)

SOLVER_MASTER_SEED=28662059
ROUTES={"4b":"4b_K10","5a":"5a_K8_margin"}
SCENARIOS=("base","shape","edge_or_extinction","coating","calibrated","bounded_plus","bounded_minus")
NPZ_FIELDS={"wave_nm","r_hat","sigma_r","frames_e","opd_nom_nm","cross_cal_e"}
SIGMA=.20/np.sqrt(8*np.log(2))
MODE_OFFSET=np.array([-.117,-.059,-.003,.054,.115])
MODE_WEIGHTS=np.array([.10,.19,.37,.22,.12])
AR_POWER=.005
DC_TEMPERATURE_K=298.15
MEASUREMENT_REF_W=1.e-3
REGISTRY=("wiki/log.md","wiki/sources.md","wiki/05_CodeNotes/Analysis_Code_Function_Index.md")
REVIEW_SHA_ENV="VISNIR_STAGE_A_REVIEW"
SCIENTIFIC_REFERENCE={"old":"1a3077a3e74e054fcacccb0807405c1dee0b624ec9d3dc88b501a937fb62f5f1",
                      "a_v1":"89e6bf80daebfa14c7a93ea9587e61cb1ca277ec4588f7556ade4c29bf61d1ba"}


def gaussian(x,sigma):
    return np.exp(-.5*(x/sigma)**2)/(np.sqrt(2*np.pi)*sigma)


def lp(w,edge,od=5):
    if edge==400:
        return np.interp(w,[390,398,400,402,408],[10.**-od,.076,.475,.874,.95])
    # Unit model curve, OD-stop to edge-5 nm. Edge is approximately half transmission.
    return np.interp(w,[edge-5,edge-2,edge,edge+2,edge+8],[10.**-od,.076,.475,.874,.95])


def calibration(route,scenario,perturb=0):
    """Only the observer receives a nonzero bounded perturbation."""
    varied=scenario in ("calibrated","bounded_plus","bounded_minus")
    return dict(shape=varied or scenario=="shape", extra=varied or scenario=="edge_or_extinction",
                ar=varied or scenario=="coating", pert=float(perturb))


def power_density(x,route,shaped,pert):
    if not shaped:
        return gaussian(x,SIGMA)
    if route=="5a":
        strengths=MODE_WEIGHTS*(1+pert*.02*np.array([1,-1,1,-1,1]))
        strengths/=strengths.sum()
        wings=.015
        return (1-wings)*np.sum(gaussian(x[...,None]-MODE_OFFSET,.010)*strengths,axis=-1) + wings*.0035/(np.pi*(x*x+.0035**2))
    half=.055
    g=lambda t,s:(ndtr((t+half)/s)-ndtr((t-half)/s))/(2*half)
    second=.07*(1+pert*.02)
    return (1-second)*g(x,.074)+second*g(x-.072,.10)


def spill_matrix(k,route,active,pert):
    i,j=np.indices((k,k)); distance=np.abs(i-j)
    leak=10.**(-(30.+5.*(distance%3)+pert*2.*np.where((i+j)%2,1.,-1.))/10.)
    if not (route=="5a" and active):
        leak.fill(0.)
    np.fill_diagonal(leak,1.)
    return leak


def coating(w,active,pert):
    r=-np.sqrt(AR_POWER)
    if not active:
        return np.broadcast_to(r,np.shape(w)).astype(complex)
    slope=(w-405.)/500.
    return r*(1+.12*(.6+(w-650)/500.))*(1+.002*pert)*np.exp(1j*(.12*slope+.002*pert*slope))


def arm_powers(w,route):
    rad=pb.radiometry()
    a,b,c=rad.channel_powers_W(w,budget_mode="equal_total_power")
    if route=="5a":
        factors=np.array([path_transmission(w,k,np.asarray(x)) for k,x in enumerate(w)])
        factor=factors/np.mean(factors)
        a,b,c=a*factor,b*factor,c*factor
    return a,b,np.abs(c)


def band(w,route,k,cal):
    x=w[k]
    span=6. if route=="5a" and cal["shape"] else .95
    edge=(405 if cal["extra"] and route=="4b" else 400)
    return x,span,edge


def absolute_density(lam,w,route,k,cal,edge):
    s=power_density(lam-w[k],route,cal["shape"],cal["pert"])*lp(lam,edge,5)
    if route=="5a":
        s*=path_transmission(w,k,lam)
    return s


def objective_calibration(spec):
    if spec["scenario"] in ("calibrated","bounded_plus","bounded_minus"):
        return calibration(spec["route"],"calibrated")
    return calibration(spec["route"],"base")
