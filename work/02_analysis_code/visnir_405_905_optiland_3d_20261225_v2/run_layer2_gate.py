"""Execute weighted, bounded Stage B PMMA closure and signed perturbation inversions."""
from runtime_lock import bootstrap, OUT, DATA, STAGE, write_json
bootstrap()
import json
from functools import lru_cache
import sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from stage_models import LO, HI, SCALE, A01_MODEL_FLOOR, TableCalibratedResponse, optical_model
from layer2_contract_adapter import SpectralResponse, load_contract

NOMINAL = np.array([100.,0.,0.,30.,10.,40.,40.,0.])
THICK = np.array([100.,.008,.005,60.,18.,65.,65.,0.])
SCALED_STEP = np.array([1.e-6,1.e-6,1.e-6,1.e-5,1.e-5,1.e-5,1.e-5,1.e-6])


def stack_residual(z):
    return np.r_[z.real.ravel(),z.imag.ravel()]


def jacobian(fn,u):
    return np.column_stack([(fn(u+h)-fn(u-h))/(2*size)
                            for h,size in zip(np.diag(SCALED_STEP),SCALED_STEP)])


def refine(response,obs,weights,starts,*,max_nfev=65):
    residual = lambda u: stack_residual((response.evaluate(u*SCALE)-obs)*weights)
    fits=[]
    for start in starts:
        s = np.clip(start/SCALE,LO/SCALE+1.e-12,HI/SCALE-1.e-12)
        fit = least_squares(residual,s,jac=lambda u:jacobian(residual,u),bounds=(LO/SCALE,HI/SCALE),
                            method="trf",max_nfev=max_nfev,gtol=2.e-10,xtol=2.e-12,ftol=2.e-12)
        fits.append(dict(start=start.tolist(),fit=(fit.x*SCALE).tolist(),res_rms=np.sqrt(np.mean(fit.fun**2)),
                         status=int(fit.status),accepted=bool(fit.success),nfev=int(fit.nfev),
                         optimality=float(fit.optimality)))
    return min(fits,key=lambda r:(not r["accepted"],r["res_rms"])),fits


def score(p,q,centers):
    d = np.asarray(q)-p
    regional = 1.e3*d[0]+1.e6*centers@(np.tan(np.deg2rad(np.asarray(q)[1:3]))-np.tan(np.deg2rad(p[1:3])))
    return dict(center_nm=abs(1.e3*d[0]),max_tilt_deg=np.max(abs(d[1:3])),
                film_nm=np.max(abs(d[3:7])),five_roi_nm=np.max(abs(regional)), ref_arm_nm=1.e3*d[7],
                signed_L0_nm=1.e3*d[0],signed_film_nm=d[3:7].tolist())


def condition(response, p):
    matrix=jacobian(lambda u:stack_residual(response.evaluate(u*SCALE)),p/SCALE)
    return float(np.linalg.cond(matrix/np.linalg.norm(matrix,axis=0)))


def stage_cases(nominal_response):
    with (DATA/STAGE/"private_truth_vault/truth_specimens_n48.json").open(encoding="utf-8") as stream:
        truth=json.load(stream)
    specimens={sid:np.array(p) for sid,p in truth["specimens"].items()}
    boundaries=[sid for sid in specimens if truth["strata_by_id"][sid]=="near_gap_and_film_boundary"]
    boundary=min(boundaries,key=lambda sid:np.min(np.minimum(specimens[sid][3:7]-LO[3:7],HI[3:7]-specimens[sid][3:7])))
    # Screen all remaining Stage B specimens at the route's centers, then report the full-spectrum condition.
    model=optical_model(nominal_response.w)
    def proxy(p):
        def fn(u):
            x=u*SCALE
            return stack_residual(model.evaluate_complex(x[:7])*np.exp(-4j*np.pi*1000*x[-1]/nominal_response.w))
        mat=jacobian(fn,p/SCALE)
        return np.linalg.cond(mat/np.linalg.norm(mat,axis=0))
    high=max((sid for sid in specimens if sid!=boundary),key=lambda sid:proxy(specimens[sid]))
    return {"nominal_30_10_40_40":NOMINAL,"tilted_60_18_65_65":THICK,
            "StageB_endpoint_"+boundary:specimens[boundary],"StageB_high_condition_"+high:specimens[high]}


def calibration(route):
    design = "4b_K10" if route=="4b" else "5a_K8_margin"
    frame=DATA/STAGE/"observations"/f"M1_T1_Tier1__{design}__00.npz"
    with np.load(frame,allow_pickle=False) as f:
        cal=f["cross_cal_e"]
        sigma=f["sigma_r"]
    return cal,1/np.hypot(sigma,A01_MODEL_FLOOR)


def layer2(route, thermal):
    cal,weights=calibration(route)
    con=load_contract()
    real=SpectralResponse(route,cal,con,real=True)
    ideal=SpectralResponse(route,cal)
    original=TableCalibratedResponse(real.w,route,cal,design_label=real.design,rf=True)
    base_diff=max(float(np.max(abs(original.evaluate(p)-ideal.evaluate(p)))) for p in (NOMINAL,THICK))
    print(route,"degeneration",base_diff,flush=True)
    nominal_obs=real.evaluate(NOMINAL)
    start=np.array([100.005,.00002,-.00002,33.,8.,44.,36.,.003])
    second=np.array([99.99,-.00004,.00003,28.,12.,39.,45.,-.006])
    closure,fits=refine(real,nominal_obs,weights,(start,second))
    metrics=score(NOMINAL,closure["fit"],real.centers)
    print(route,"closure",metrics,flush=True)
    rows=[]
    perturbations = {"deltaT_pos_both":dict(delta_air=.04,delta_etalon=.04),
                     "deltaT_neg_both":dict(delta_air=-.04,delta_etalon=-.04),
                     "pzt_x_10urad":dict(tip_urad=10.),
                     "pzt_y_10urad":dict(tip_urad=10.,tip_axis=1),
                     "m4_tight_cross_core":dict(mix="m4")}
    if route == "5a":
        perturbations.update(pzt_x_10urad_shared32=dict(tip_urad=10.,shared=True),
                             pzt_y_10urad_shared32=dict(tip_urad=10.,tip_axis=1,shared=True))
    else:
        perturbations.update(spatial_cross_core=dict(mix="spatial"),
                             order_raw=dict(mix="raw"),order_lp550=dict(mix="lp550"),
                             order_raw_only=dict(mix="raw_only"),order_lp550_only=dict(mix="lp550_only"))
    for name,kw in perturbations.items():
        injected=real.evaluate(NOMINAL,real.operator(**kw))
        win,all_fits=refine(real,injected,weights,(np.array(closure["fit"]), start))
        rows.append(dict(scenario=name,accepted=win["accepted"],status=win["status"],
                         spectral_bias_peak=np.max(abs(injected-nominal_obs)),
                         **score(NOMINAL,win["fit"],real.centers),fit=win["fit"],starts=all_fits))
    pd.DataFrame(rows).to_csv(OUT/f"layer2_injections_{route}.csv",index=False)
    result=dict(route=route, degeneration_max_abs=base_diff, degeneration_pass=base_diff<1.e-12,
                closure_metrics=metrics,closure_starts=fits,closure_pass=bool(closure["accepted"] and
                max(metrics["center_nm"],metrics["film_nm"],metrics["five_roi_nm"])<.001),
                calibration="Stage B M1 Track1 Tier1 specimen 00 public observation cross_cal_e and sigma_r",
                nominal_forward="4b uses all five physical LSFs; 5a uses Stage B five-mode laser spectrum")
    write_json(OUT/f"layer2_gate_{route}.json",result)
    if thermal:
        thermal_sweep(real,weights,route)


def thermal_sweep(response,weights,route,selection=None):
    cases=stage_cases(response)
    values=(.01,.025,.05,.10,.20,.40,.70,1.)
    modes={"air_only":(1.,0.),"etalon_only":(0.,1.),"both":(1.,1.)}
    bounds={"film_0p5":.5,"film_5":5.}
    rows,redlines=[],[]
    suffix="" if selection is None else f"_{selection[0]}_{selection[1]:+d}"
    for mode,(air,etalon) in modes.items():
        for sign in (-1,1):
            if selection is not None and (mode,sign)!=selection:
                continue
            # Operators depend on temperature and route, not the specimen.
            ops={v:response.operator(delta_air=sign*v*air,delta_etalon=sign*v*etalon) for v in values}
            @lru_cache(maxsize=4)
            def refine_operator(v):
                return response.operator(delta_air=sign*v*air,delta_etalon=sign*v*etalon)

            for spec,p in cases.items():
                if mode=="air_only" and sign==-1:
                    print(route,spec,"scaled_jacobian_condition",condition(response,p),flush=True)
                def evaluate(v,operator,start):
                    obs=response.evaluate(p,operator)
                    best,fits=refine(response,obs,weights,(start,))
                    row=dict(route=route,mode=mode,case=spec,dT_K=sign*v,
                             accepted=best["accepted"],status=best["status"],weighted_rms=best["res_rms"],
                             fit=best["fit"],start=best["start"],**score(p,best["fit"],response.centers))
                    rows.append(row)
                    return row
                def passed(row,limit):
                    return (row["accepted"] and row["film_nm"]<limit and row["center_nm"]<1
                            and row["max_tilt_deg"]<.002 and row["five_roi_nm"]<=2.5)
                last=p.copy()
                tested=[dict(dT_K=0.,fit=p.tolist(),accepted=True,film_nm=0.,center_nm=0.,
                             max_tilt_deg=0.,five_roi_nm=0.)]
                for v,operator in ops.items():
                    row=evaluate(v,operator,last)
                    tested.append(row)
                    if row["accepted"]:
                        last=np.array(row["fit"])
                for name,limit in bounds.items():
                    idx=next((i for i,row in enumerate(tested) if not passed(row,limit)),None)
                    low=abs(tested[-1 if idx is None else idx-1]["dT_K"])
                    high=None if idx is None else abs(tested[idx]["dT_K"])
                    last_pass=tested[-1 if idx is None else idx-1]
                    failing = None if idx is None else tested[idx]
                    if high is not None:
                        for _ in range(4):
                            mid=(low+high)/2
                            row=evaluate(mid,refine_operator(mid),
                                         np.array(last_pass["fit"]))
                            if passed(row,limit):
                                low,last_pass=mid,row
                            else:
                                high,failing=mid,row
                    redlines.append(dict(route=route,case=spec,mode=mode,sign=sign,gate=name,
                                         lower_pass_abs_K=low,upper_fail_abs_K=high,first_failing=failing))
            pd.DataFrame(rows).to_csv(OUT/f"pmma_thermal_sweep_{route}{suffix}.csv",index=False)
            write_json(OUT/f"pmma_thermal_redlines_{route}{suffix}.json",redlines)
    if selection is not None and selection!=("air_only",-1):
        return
    write_json(OUT/f"pmma_thermal_cases_{route}.json",
               {sid:{"parameters":p.tolist(),"full_spectrum_condition":condition(response,p)} for sid,p in cases.items()})


if __name__=="__main__":
    if "--projection-check" in sys.argv:
        from time import perf_counter
        route=sys.argv[1]
        cal,_=calibration(route)
        con=load_contract()
        fast=SpectralResponse(route,cal,con,real=True)
        start=perf_counter()
        a=fast.operator(delta_air=.027,delta_etalon=-.039)
        t_fast=perf_counter()-start
        fast.rowwise_projection=True
        start=perf_counter()
        b=fast.operator(delta_air=.027,delta_etalon=-.039)
        t_old=perf_counter()-start
        err=max(np.max(abs(fast.evaluate(p,a)-fast.evaluate(p,b))) for p in (NOMINAL,THICK))
        assert err<1.e-12
        write_json(OUT/f"projection_equivalence_{route}.json",dict(delta_air_K=.027,delta_etalon_K=-.039,
                   max_abs_diff=err,time_rowwise_s=t_old,time_shared_s=t_fast))
        print(route,err,t_fast,t_old)
    elif "--thermal-slice" in sys.argv:
        route=sys.argv[1]
        cal,weights=calibration(route)
        thermal_sweep(SpectralResponse(route,cal,load_contract(),real=True),weights,route,(sys.argv[3],int(sys.argv[4])))
    elif "--thermal-only" in sys.argv:
        route=sys.argv[1]
        cal,weights=calibration(route)
        thermal_sweep(SpectralResponse(route,cal,load_contract(),real=True),weights,route)
    elif "--ideal-only" in sys.argv:
        route=sys.argv[1]
        cal,_=calibration(route)
        ideal=SpectralResponse(route,cal)
        original=TableCalibratedResponse(ideal.w,route,cal,design_label=ideal.design,rf=True)
        a,b=original.evaluate(NOMINAL),ideal.evaluate(NOMINAL)
        print("ideal diagnostics",route,max(np.max(abs(original.evaluate(p)-ideal.evaluate(p))) for p in (NOMINAL,THICK)))
        print("original",a[0],"adapter",b[0])
    else:
        layer2(sys.argv[1],"--thermal" in sys.argv)
