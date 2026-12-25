"""Separate generation, blind v4 fitting, and post-seal scoring."""
from __future__ import annotations
import argparse
import inspect
import io
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import partial

from pmma_baseline import (
    OUT, NOMINAL, RECIPES, BOUNDS_LO, BOUNDS_HI, WL_FWHM, PARAMS, Model, base, frozen,
    geometry, radiometry, detector, group_index, window_reflection, exact_cavity,
)
from freeze import digest, read, save
from designs import SIOPT, ROBUST, FIXED, csv_table
from lineshape_and_forward_v3 import demodulate_mstep_gls
import numpy as np
from scipy.stats import qmc

TRUTH_SEED = 2026121601
PRIOR_SEED = 2026121602
NOISE_SEED = 2026121603
LIMITS = np.array([[13,4,21,18],[88,21,75,78]],float)

def transform(function, substitutions, **scope):
    """Execute the sealed implementation with checked adapters, without modifying upstream files."""
    source = inspect.getsource(function)
    for old,new in substitutions.items():
        if source.count(old) != 1:
            raise ValueError(f"Frozen function drift: {function.__name__}: {old}")
        source = source.replace(old,new)
    globals_copy = function.__globals__ | scope
    exec(compile(source, f"<PMMA adapter of {function.__name__}>", "exec"), globals_copy)
    return globals_copy[function.__name__]

def detector_params(wave, material, broad):
    if broad:
        return detector(wave,material)
    response = base.responsivity_a_per_w(wave,base.uv_si_qe(wave))
    return response, np.full_like(wave,10e-12), np.full_like(wave,np.inf), np.full_like(wave,30e-12)

def per_detector_circuit(frames, wave, dt, material, broad):
    _, dark, shunt, cap = detector_params(wave,material,broad)
    peaks = np.maximum(1.15 * np.max(frames,axis=(0,2))*base.Q_E/dt,1e-12)
    gains = {}
    by_detector = [None]*len(wave)
    for d,c,r in sorted(set(zip(dark,cap,shunt))):
        mask = (dark==d)&(cap==c)&(shunt==r)
        ci = base.detector_circuit_params("step",dt,1.,24,float(peaks[mask].max()),i_dark_A=float(d),c_j_F=float(c))
        ci["sigma_tia_e"] = float(np.hypot(ci["sigma_tia_e"], np.sqrt(4*base.K_B*298.15/r*ci["b_eff_hz"])*dt/base.Q_E))
        gains[float(d)] = ci
        for index in np.flatnonzero(mask):
            by_detector[index] = ci
    return {key:np.asarray([item[key] for item in by_detector]) for key in ("saturated","e_well","sigma_tia_e","rf_ohm")}

def synthesize(wave,theta,material,broad,seed,temperature, zero=False):
    function = transform(frozen.simulate_pzt_acquisition_v4, {
        "responsivity_a_per_w(w_nom, uv_si_qe(w_nom))": "get_detector(w_nom)[0]",
        "responsivity_a_per_w(w_true, uv_si_qe(w_true))": "get_detector(w_true)[0]",
        'i_peak_A = float(np.max(frames_e) / scale_e * 1.15)': 'i_peak_A = float(np.max(frames_e) / scale_e * 1.15)',
        'circuit = detector_circuit_params("step", dt_step, 1.0, 24, max(i_peak_A, 1e-12))':
            'circuit = actual_circuits(frames_e, w_true, dt_step)',
        'if circuit["saturated"]:': 'if np.any(circuit["saturated"]):',
        'dark_e = 10e-12 * scale_e': 'dark_e = get_detector(w_true)[1][None, :, None] * scale_e',
        'lsb = circuit["e_well"] / (2 ** 24)': 'lsb = circuit["e_well"][None, :, None] / (2 ** 24)',
        'rng.normal(0.0, circuit["sigma_tia_e"], frames_e.shape)':
            'rng.normal(0.0, circuit["sigma_tia_e"][None, :, None], frames_e.shape)',
        'analog >= circuit["e_well"]': 'analog >= circuit["e_well"][None, :, None]',
        'dc_est_e + dark_e + circuit["sigma_tia_e"] ** 2 + (lsb ** 2) / 12.0':
            'dc_est_e + dark_e[..., 0] + circuit["sigma_tia_e"] ** 2 + (lsb[..., 0] ** 2) / 12.0',
        'u_e = (w_true - 400.0) / 200.0': 'u_e = (np.minimum(w_true, 600.) - 400.0) / 200.0',
        'color_w = ((w_true - 400.0) / 200.0)[:, None]':
            'color_w = ((np.minimum(w_true, 600.) - 400.0) / 200.0)[:, None]',
    }, ComplexCavityModel8P=partial(Model,material=material),
       get_detector=partial(detector_params,material=material,broad=broad),
       actual_circuits=partial(per_detector_circuit,material=material,broad=broad),
       c79_refractive_index=(
           __import__("pmma_baseline").glass_ii if material=="II" else base.c79_refractive_index),
       c79_group_index=partial(group_index,material=material),
       rf_slab_effective_reflection=partial(window_reflection,material=material))
    return function(wave,theta,geometry(),radiometry(),seed=seed,delta_T_K=temperature,zero_noise=zero,
                    t_total_s=1., budget_mode="equal_total_power", pzt_scale_err=.002, pzt_jitter_nm=.2,
                    use_monitor=True, lamp_fluct_rms=.0015, b1b_tier=1,e2_tier=1,b3_tier=1,d1_tier=1,b2_tier=1,
                    include_rf_top=True,r_top_mode="diel_ar_0p5pct",linewidth_fwhm_nm=.05)

def blind_fit(wave,r_hat,sigma,prior,material):
    function = transform(frozen.solve_blind_sparse_8p_v4, {
        '    order_de = np.argsort(de_res.population_energies':
            '    order_de = np.argsort(de_res.population_energies',
        '    out["seconds"] = time.perf_counter() - t0': '''    out["search_audit"] = {
        "film_lhs_native_nm": films_lhs.tolist(), "initial_population_scaled": population.tolist(),
        "profile_candidates_scaled": [x.tolist() for x in profile_seeds],
        "de_final_population_scaled": de_res.population.tolist(), "de_final_energies": de_res.population_energies.tolist(),
        "de_nfev": int(de_res.nfev), "de_nit": int(de_res.nit), "de_message": str(de_res.message),
        "de_success": bool(de_res.success),
        "wls_starts_scaled": [{"source":src,"parameters":x.tolist()} for src,x in selected],
        "wls_runs": wls_runs, "ols_runs": ols_runs}
    out["seconds"] = time.perf_counter() - t0''',
        '        best_r, fb_r = _select_best_converged(runs, "chi2")':
            '        out[f"{key_prefix}_candidates"] = [{"start_scaled": s.tolist(), **r} for s,r in zip(starts,runs)]\n'
            '        best_r, fb_r = _select_best_converged(runs, "chi2")',
    }, ComplexCavityModel8P=partial(Model,material=material), LOWER_8P=BOUNDS_LO, UPPER_8P=BOUNDS_HI)
    return function(wave,r_hat,sigma,geometry(),film_prior_unbiased_nm=prior,film_prior_sigma_nm=.5,
                    run_a01=True,run_a10=False,run_a11=True,run_a11_biased=False)

def samples():
    u=qmc.LatinHypercube(8,seed=TRUTH_SEED).random(24)
    films=qmc.scale(u[:,:4],LIMITS[0],LIMITS[1])
    for i in range(24):
        yield i, np.r_[100., -.015+.03*u[i,4:6], films[i], -6+12*u[i,6]], float(-.5+u[i,7])

def folder(group):
    return OUT / f"blind_{group}"

def build_plan(group):
    designs, material = {}, {}
    if group == "a2":
        all_w = read(OUT/"design_a.json")["wavelengths_nm"]
        designs = {tag:all_w[tag] for tag in (SIOPT,ROBUST)}
    elif group == "b":
        designs = read(OUT/"design_b.json")["wavelengths_nm"]
        material = {name:name.split("_")[1] for name in designs}
    elif group == "m0":
        a = read(OUT/"design_a.json")["wavelengths_nm"]
        designs={"frozen_HSQ_K10":FIXED.tolist(),"PMMA_frozen_K10":FIXED.tolist(),
                 "PMMA_reselected_D":a["R1_D"],"PMMA_reselected_E":a["R1_E"]}
        material={"frozen_HSQ_K10":"HSQ"}
    truth, plan = {}, {}
    for tag,wave in designs.items():
        cases = [] if group=="m0" else list(samples())
        if group != "a2":
            cases.insert(0,(-1,NOMINAL,0.))
        for i,theta,temp in cases:
            case = f"{tag}__{i+1:02d}"
            rng = np.random.default_rng(np.random.SeedSequence([PRIOR_SEED,i+1]))
            prior = theta[3:7] + rng.normal(0,.5,4)
            truth[case] = {"theta":theta.tolist(),"delta_T_K":temp}
            plan[case] = {"sample_id":int(i),"wave_nm":wave,"material":material.get(tag,"I"),"config":tag,
                          "seed":NOISE_SEED+i+1,"prior_center":prior.tolist(),"broad":group=="b","m0":group=="m0"}
    return plan,truth

def artifact(group,phase,key):
    suffix = "npz" if phase=="observe" else "json"
    return folder(group) / phase / f"{key}.{suffix}"

def write_obs(path,**array):
    buffer = io.BytesIO()
    np.savez_compressed(buffer,**array)
    base.atomic_bytes(path,buffer.getvalue())

def generate(group,key,spec,truth):
    path=artifact(group,"observe",key)
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        wave=np.asarray(spec["wave_nm"])
        theta=np.asarray(truth["theta"])
        if spec["m0"]:
            rc=exact_cavity(wave,theta,spec["material"])
            opd=wave[:,None]*np.arange(4)/4
            z_ref=np.full(rc.shape,.8+.05j)
            frames=1.5+(z_ref[:,:,None]*rc[:,:,None]*np.exp(-2j*np.pi*opd/wave[:,None])).real
            acq={"r_hat":demodulate_mstep_gls(frames,opd,wave,z_ref),"sigma_r":np.full(rc.shape,1e-12),
                 "saturation_count":0,"rf_ohm":np.zeros(len(wave)),"opd_nom_nm":opd,"opd_true_nm":opd}
        else:
            acq=synthesize(wave,theta,spec["material"],spec["broad"],spec["seed"],truth["delta_T_K"])
            acq["rf_ohm"]=acq["circuit"]["rf_ohm"]
        write_obs(path, wave_nm=wave, **{name:acq[name] for name in
                  ("r_hat","sigma_r","saturation_count","rf_ohm","opd_nom_nm","opd_true_nm")})
        return key, {"sha256":digest(path),"saturation_count":int(acq["saturation_count"])}
    except Exception:
        return key, {"failure":traceback.format_exc()}

def fit(group,key,spec,observation):
    path=artifact(group,"fit",key)
    result = {"observation_sha256":observation.get("sha256")}
    try:
        obs=artifact(group,"observe",key)
        if digest(obs)!=observation["sha256"]:
            raise ValueError("Observation SHA mismatch")
        with np.load(obs,allow_pickle=False) as z:
            result["fit"]=blind_fit(z["wave_nm"],z["r_hat"],z["sigma_r"],np.asarray(spec["prior_center"]),spec["material"])
    except Exception:
        result["failure"]=traceback.format_exc()
    save(path,result)
    return key, digest(path)

def run_jobs(fn,jobs,workers,phase):
    results={}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tasks=[pool.submit(fn,*job) for job in jobs]
        for i, future in enumerate(as_completed(tasks),1):
            key,result = future.result()
            results[key]=result
            if i%8==0 or i==len(tasks):
                print(phase,i,"/",len(tasks),key,flush=True)
    return dict(sorted(results.items()))

def observe(group,workers):
    path=folder(group)
    plan,truth=build_plan(group)
    save(path/"truth.json",truth)
    save(path/"plan.json",plan)
    jobs=[(group,key,spec,truth[key]) for key,spec in plan.items()]
    results=run_jobs(generate,jobs,workers,group+" observe")
    save(path/"observation_seal.json",{"records":results,"truth_sha256":digest(path/"truth.json"),
                                       "plan_sha256":digest(path/"plan.json")})

def fit_plan(group,workers):
    path=folder(group)
    plan=read(path/"plan.json")
    observation=read(path/"observation_seal.json")
    if digest(path/"plan.json")!=observation["plan_sha256"]:
        raise RuntimeError("Plan SHA mismatch")
    # Generation failures retain denominator slots and never enter the solver.
    jobs=[]; fits={}
    for key,spec in plan.items():
        obs=observation["records"][key]
        if "failure" in obs:
            fits[key]=None
        else:
            existing=artifact(group,"fit",key)
            if existing.exists():
                old=read(existing)
                if old.get("observation_sha256")==obs["sha256"] and "fit" in old:
                    fits[key]=digest(existing)
                    continue
            jobs.append((group,key,spec,obs))
    fits |= run_jobs(fit,jobs,workers,group+" fit")
    save(path/"fit_seal.json",{"records":fits,"observation_seal_sha256":digest(path/"observation_seal.json")})

def score(group):
    path=folder(group)
    fits=read(path/"fit_seal.json")
    if digest(path/"observation_seal.json")!=fits["observation_seal_sha256"]:
        raise RuntimeError("Observation seal altered")
    seal=read(path/"observation_seal.json")
    if digest(path/"truth.json")!=seal["truth_sha256"] or digest(path/"plan.json")!=seal["plan_sha256"]:
        raise RuntimeError("Truth or plan altered")
    truth,plan=read(path/"truth.json"),read(path/"plan.json")
    rows=[]
    centers=geometry()["centers_nm"]
    for key,spec in plan.items():
        fit_path=artifact(group,"fit",key)
        fit_result=None
        if fits["records"][key] is not None:
            if digest(fit_path)!=fits["records"][key]:
                raise RuntimeError(f"Fit seal altered: {key}")
            fit_result=read(fit_path).get("fit")
        theta=np.asarray(truth[key]["theta"])
        observation=seal["records"][key]
        for regime in ("A01","A11"):
            success=bool(fit_result and fit_result[f"{regime}_success"] and not observation.get("saturation_count",0))
            row={"case":key,"config":spec["config"],"regime":regime,"sample_id":spec["sample_id"],
                 "cohort":"nominal" if spec["sample_id"]==-1 else "cross","success":success,
                 "saturation_count":observation.get("saturation_count"),"failure":(
                     "acquisition" if "failure" in observation else "fit" if fit_result is None else
                     "saturation" if observation.get("saturation_count",0) else "not_converged" if not success else ""),
                 "delta_T_K":truth[key]["delta_T_K"]}
            for name,value in zip(PARAMS,theta*base.UNIT_TO_REPORT_8P):
                row[f"true_{name}"]=value
            if fit_result:
                est=np.asarray(fit_result[f"theta_{regime}"])
                err=(est-theta)*base.UNIT_TO_REPORT_8P
                local=err[0]+np.asarray(centers)@(np.tan(np.deg2rad(est[1:3]))-np.tan(np.deg2rad(theta[1:3])))
                geometry_err=float(max(abs(local)))
                bound=np.any(np.minimum(abs(est[3:7]-BOUNDS_LO[3:7]),abs(est[3:7]-BOUNDS_HI[3:7]))<=.05)
                row|={f"error_{p}":e for p,e in zip(PARAMS,err)}
                row|={"geometry_max_nm":geometry_err,"film_bound_hit":bool(bound),
                      "objective_chi2":fit_result[f"{regime}_residual"],
                      "m0_blind_strict":bool(success and abs(err[0])<1e-3 and max(abs(err[3:7]))<1e-4)}
            else:
                err=np.full(8,np.inf)
                geometry_err=np.inf
                bound=True
            row["gap_pass"]=bool(success and abs(err[0])<1.)
            row["arm_displacement_pass"]=bool(success and abs(err[7])<1.)
            row["geometry_pass"]=bool(success and max(geometry_err,abs(err[0]))<1.)
            row["geometry_with_arm_pass"]=bool(row["geometry_pass"] and row["arm_displacement_pass"])
            for threshold in (1.,1.5,2.):
                for label,value in zip(PARAMS[3:7],err[3:7]):
                    row[f"{label}_lt_{threshold:g}"]=bool(success and abs(value)<threshold)
                film_pass=bool(success and max(abs(err[3:7]))<threshold)
                row[f"films_lt_{threshold:g}"]=film_pass
                row[f"films_and_geometry_lt_{threshold:g}"]=bool(film_pass and row["geometry_pass"])
                row[f"films_and_geometry_with_arm_lt_{threshold:g}"]=bool(film_pass and row["geometry_with_arm_pass"])
                row[f"films_no_bound_lt_{threshold:g}"]=bool(film_pass and not bound)
            rows.append(row)
    rule=[k for k in rows[0] if k in ("success","gap_pass","arm_displacement_pass","geometry_pass","geometry_with_arm_pass","m0_blind_strict") or "_lt_" in k]
    summary=[]
    grouped=sorted({(r["config"],r["regime"],r["cohort"]) for r in rows})
    for config,regime,cohort in grouped:
        selected=[r for r in rows if (r["config"],r["regime"],r["cohort"])==(config,regime,cohort)]
        n=len(selected)
        record={"config":config,"regime":regime,"cohort":cohort,"n":n}
        for k in rule:
            count=sum(r.get(k,False) for r in selected)
            record[k+"_count"]=count
            record[k+"_rate"]=count/n
        for p in PARAMS:
            errors=[abs(r[f"error_{p}"]) for r in selected if f"error_{p}" in r]
            record[f"{p}_scored_n"]=len(errors)
            record[f"{p}_abs_median"]=float(np.median(errors)) if errors else None
            record[f"{p}_abs_q95"]=float(np.quantile(errors,.95)) if errors else None
        summary.append(record)
    csv_table(path/"case_scores.csv",rows)
    csv_table(path/"summary.csv",summary)
    save(path/"summary.json",summary)
    if group=="a2":
        by_key={(r["config"],r["regime"],r["sample_id"]):r for r in rows}
        gains=[]
        for regime in ("A01","A11"):
            for metric in rule:
                pairs=[(by_key[SIOPT,regime,i].get(metric,False),by_key[ROBUST,regime,i].get(metric,False)) for i in range(24)]
                plus=sum(b and not a for a,b in pairs)
                minus=sum(a and not b for a,b in pairs)
                gains.append({"regime":regime,"metric":metric,"n":24,"robust_only":plus,"nominal_only":minus,
                              "gain_percentage_points":(plus-minus)*100/24})
        csv_table(path/"paired_gains.csv",gains)
    print(group,"scored",len(rows),"regime outcomes",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("group",choices=["m0","a2","b"])
    parser.add_argument("action",choices=["observe","fit","score"])
    parser.add_argument("--workers",type=int,choices=[1,2],default=2)
    args=parser.parse_args()
    if args.action=="score":
        score(args.group)
    else:
        {"observe":observe,"fit":fit_plan}[args.action](args.group,args.workers)

