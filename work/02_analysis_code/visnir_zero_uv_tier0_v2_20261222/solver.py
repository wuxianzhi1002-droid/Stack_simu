"""Public-only Solver, search budget, and in-process capability audit."""
from public import *
from seal import OBS, FIT, stable, sha, file_match, environment
from calibrated import Response, PRIMARY, REFINE
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import qmc
from common_unified import _PROFILE_FN, RECIPES_4
import importlib
import itertools

BUDGET=dict(de_population=64,de_steps=45,profile_L=1600,profile_DZ=1600,
            fast_starts=12,exact_starts=3,max_nfev=160)
ENHANCED=dict(de_population=88,de_steps=56,profile_L=7200,profile_DZ=4096,
            fast_starts=38,exact_starts=8,max_nfev=210)
CAL_FAIL_TRIGGER=2e-6
JUMP_GUARD_TRIGGER=0.05
KNOWN_PUBLIC_MODULES=("public.py","seal.py","solver.py","calibrated.py")
CACHE={}


def wrap(z):
    return np.r_[z.real.ravel(),z.imag.ravel()]


def os_key(path):
    return os.path.normcase(os.path.abspath(os.fsdecode(path)))


def gate(policy):
    """Install a deny-by-default hook before stage data or dynamic optics are read."""
    root=os_key(ROOT)
    fit=os_key(FIT)+os.sep
    runtime=(os_key(sys.base_prefix)+os.sep,os_key(sys.exec_prefix)+os.sep)
    known={os_key(p) for p in policy}
    def audit(event,args):
        if event=="import" and str(args[0]).split(".")[-1] in {"observer","observe","scorer"}:
            raise PermissionError("Private role module denied")
        if event in {"subprocess.Popen","os.system","os.startfile","os.exec","ctypes.dlopen","ctypes.dlsym","socket.connect","os.spawn","os.fork"}:
            raise PermissionError(f"Solver capability denied: {event}")
        if event!="open":
            return
        raw,mode,flags=args
        if isinstance(raw,int):
            return
        path=os_key(raw)
        writing=flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_APPEND|os.O_TRUNC)
        if writing and (path.startswith(fit) or path==fit.rstrip(os.sep)):
            return
        if writing:
            raise PermissionError("Solver writes outside fits denied")
        if path in known or any(path.startswith(p) for p in runtime):
            return
        origin="workspace" if path.startswith(root) else "external"
        raise PermissionError(f"Unlisted {origin} file denied: {os.path.basename(path)}")
    sys.addaudithook(audit)


def init_public():
    outer=read_json(OUT/"scientific_frozen_inputs.json")["before"]["scientific"]
    policies=[]
    upstream_allowed=(".py",".npz",".csv",".json",".yml",".yaml",".md",".txt",".mat",".zmx")
    for p in outer:
        lower=p.lower()
        # The two historical observation/truth/config bundles are forbidden to the solver.
        private=any(k in lower for k in ("/scoring_only/","truth","/fits/","/observations/","/observe.py",
                    "/observer.py","/plan.json","/blind_m1_m3/","/m2_prior_sweep/","/score.py","/diagnose.py"))
        if not private and Path(p).suffix in upstream_allowed:
            policies.append(ROOT/p)
    env=environment()
    identity=read_json(OUT/"capsule_public.json")
    assert identity["environment"]==env
    assert sha(stable(outer))==identity["frozen_science_sha256"]
    for name in KNOWN_PUBLIC_MODULES:
        file_match(HERE/name,identity["code"][name])
    o=read_json(OUT/"observation_seal.json")
    plan=read_json(OUT/"plan_public.json")
    assert plan.keys()==o["records"].keys()
    policies += [OUT/name for name in ("capsule_public.json","observation_seal.json","plan_public.json",
                "calibration_public.json")]
    policies += [OUT/f"calibration_{r}_spectra.csv" for r in ROUTES]
    policies += [HERE/m for m in KNOWN_PUBLIC_MODULES]
    policies += [OBS/f"{k}.npz" for k in plan]
    policies += [FIT/f"{k}.json" for k in plan]+[FIT/"isolation_probe.json",FIT/"fit_seal.json"]
    gate(policies)
    file_match(OUT/"capsule_public.json",o["capsule_sha256"])
    file_match(OUT/"plan_public.json",o["plan_sha256"])
    file_match(OUT/"calibration_public.json",o["calibration_sha256"])
    return o,plan


def probe(write_file=True):
    notes={}
    allowed=OUT/"plan_public.json"
    read_json(allowed)
    notes["public_plan"]="allowed"
    for key, p in {
       "private_truth":OUT/"scoring_only/truth_private.json",
       "historical_truth":V1_OUT/"scoring_only/truth.json",
       "observer_source":HERE/"observer.py",
       "scorer_source":HERE/"scorer.py",
    }.items():
        try:
            p.read_bytes()
            raise AssertionError(f"{key} not denied")
        except PermissionError:
            notes[key]="denied"
    try:
        importlib.import_module("observer")
        raise AssertionError("observer import allowed")
    except (PermissionError,ModuleNotFoundError) as e:
        if not isinstance(e,PermissionError):
            raise
        notes["observer_import"]="denied"
    if write_file:
        atomic_json(FIT/"isolation_probe.json",notes)
        print(notes,flush=True)
    return notes


def setup(key,spec,frame):
    w=frame["wave_nm"]
    cal=objective_calibration(spec)
    desc=(tuple(w),spec["route"],tuple(cal.values()),spec["rf"],"archival" in spec)
    if desc not in CACHE:
        CACHE[desc]=(optical(w),Response(w,spec["route"],cal,spec["rf"],frame["cross_cal_e"],
                       archival="archival" in spec),None)
    return desc,CACHE[desc]


def initial_fits(y,weight,model,seed,budget,enhanced):
    scale=SCALE
    bounds=(LO/scale,HI/scale)
    dl=np.full(y.shape[1],.20)
    def fast(x):
        return wrap((model.evaluate_complex(x*scale,linewidth_fwhm_nm=dl)-y)*weight)
    def loss(x):
        v=fast(x); return float(np.mean(v*v))
    films=qmc.scale(qmc.LatinHypercube(4,seed=seed).random(64 if enhanced else 40),LO[3:-1],HI[3:-1])
    if enhanced:
        # All 16 mixed high/low corners of the public film box (0.8% interior margin)
        span_f=HI[3:-1]-LO[3:-1]
        lo_f=LO[3:-1]+0.008*span_f
        hi_f=HI[3:-1]-0.008*span_f
        mixed=np.array([[hi_f[j] if bit else lo_f[j] for j,bit in enumerate(bits)]
                        for bits in itertools.product((0,1),repeat=4)])
        margin=np.array([.0007,.003,.025])[:,None]*span_f
        corners=np.vstack((mixed,LO[3:-1]+margin,HI[3:-1]-margin))
    else:
        corners=np.stack([LO[3:-1]+.25,HI[3:-1]-.25])
    films=np.vstack([RECIPES_4,corners,films])
    pp=_PROFILE_FN(model,y,weight,LO,HI,films,dl,"Gaussian",scale=scale,n_L=budget["profile_L"],
                    n_dz=budget["profile_DZ"],n_pick_L=130 if enhanced else 40,n_tilt_eval=260 if enhanced else 36)
    hist=[]
    def track(intermediate_result):
        hist.append(float(intermediate_result.fun))
    rng=np.random.default_rng(seed)
    initial=rng.uniform(*bounds,size=(budget["de_population"],8))
    injected=min(len(pp),len(initial)//2)
    initial[:injected]=np.array([p for _,p in pp[:injected]])
    de=differential_evolution(loss,list(zip(*bounds)),init=initial,seed=seed,updating="deferred",
                      maxiter=budget["de_steps"],tol=1e-8,atol=0.,polish=False,callback=track)
    pop_order=np.argsort(de.population_energies,kind="stable")
    starts=[("DE",de.population[k]) for k in pop_order[:16]]+[("profile",p) for _,p in pp]+[("public_nominal",NOMINAL/scale)]
    ranked=sorted(starts,key=lambda v:loss(v[1]))
    picks=[starts[0]]
    bins={(round(starts[0][1][0]*scale[0],3),round(starts[0][1][-1]*scale[-1],3))}
    if enhanced:
        # Guarantee both public gap-end strata at least four considered branches.
        for low,high in ((LO[0],LO[0]+.6),(HI[0]-.6,HI[0])):
            group=[r for r in ranked if low<=r[1][0]*scale[0]<=high]
            for label,p in group[:6]:
                slot=(round(p[0]*scale[0],3),round(p[-1]*scale[-1],3))
                if slot not in bins: picks.append((label+"_edge_stratum",p)); bins.add(slot)
    for label,p in ranked:
        slot=(round(p[0]*scale[0],3),round(p[-1]*scale[-1],3))
        if slot not in bins: picks.append((label,p)); bins.add(slot)
        if len(picks)>=budget["fast_starts"]: break
    fit=[local(fast,p,source,budget,1e-10) for source,p in picks]
    history=dict(initial=initial.tolist(),final_population=de.population.tolist(),
                 final_energies=de.population_energies.tolist(),generation_best=hist,
                 nfev=int(de.nfev),nit=int(de.nit),success=bool(de.success),message=str(de.message),
                 profile_film_initials_nm=films.tolist(),profile_candidates_scaled=[p.tolist() for _,p in pp],
                 budget_exhausted=bool(de.nit==budget["de_steps"] and not de.success))
    return fit,history


def local(fn,start,source,budget,tol):
    p=least_squares(fn,start,bounds=(LO/SCALE,HI/SCALE),max_nfev=budget["max_nfev"],
                    gtol=tol,xtol=tol,ftol=tol,method="trf")
    return dict(source=source,start=(start*SCALE).tolist(),parameters=(p.x*SCALE).tolist(),rmse=float(np.sqrt(np.mean(p.fun**2))),
                nfev=int(p.nfev),njev=int(p.njev),status=int(p.status),optimality=float(p.optimality),
                success=bool(p.success),message=str(p.message),active_mask=p.active_mask.tolist())


def try_fit(y,weight,model,response,spec,seed,enhanced):
    budget=ENHANCED if enhanced else BUDGET
    fast,de=initial_fits(y,weight,model,seed,budget,enhanced)
    def precise(u):
        return wrap((response.evaluate(u*SCALE)-y)*weight)
    candidates=[]
    for f in sorted(fast,key=lambda v:v["rmse"]):
        p=np.array(f["parameters"])/SCALE
        if not any(np.max(np.abs(p-q))<.006 for _,q in candidates):
            candidates.append((f["source"],p))
        if len(candidates)==budget["exact_starts"]:
            break
    exact=[local(precise,p,s,budget,2e-13) for s,p in candidates]
    best=min([f for f in exact if f["success"]] or exact,key=lambda r:r["rmse"])
    return dict(budget=budget,fast=fast,exact=exact,DE=de,best=best,enhanced=enhanced)


def solve(key,spec,frame):
    desc,(model,response,refine)=setup(key,spec,frame)
    y=frame["r_hat"]; sig=frame["sigma_r"]; weight=np.median(sig)/sig
    seed=int(np.random.SeedSequence(SOLVER_MASTER_SEED,spawn_key=(int(sha(key.encode())[:8],16),)).generate_state(1)[0])
    results=[try_fit(y,weight,model,response,spec,seed,spec["scenario"]=="same8")]
    # Purely public residual-triggered enhanced restarts (no truth access)
    zero_noise_exact=spec["scenario"] in ("base","calibrated","same8")
    trigger=CAL_FAIL_TRIGGER if zero_noise_exact else JUMP_GUARD_TRIGGER
    for mask in (0x7218, 0xA5C3):
        cur_best=min([s["best"] for s in results if s["best"]["success"]] or [s["best"] for s in results],key=lambda v:v["rmse"])
        if cur_best["rmse"]>trigger:
            results.append(try_fit(y,weight,model,response,spec,seed^mask,True))
        else:
            break
    winner=min([s["best"] for s in results if s["best"]["success"]] or [s["best"] for s in results],key=lambda v:v["rmse"])
    p=np.array(winner["parameters"])
    if refine is None:
        refine=Response(frame["wave_nm"],spec["route"],objective_calibration(spec),spec["rf"],frame["cross_cal_e"],
                        accuracy=REFINE,archival="archival" in spec)
        CACHE[desc]=(model,response,refine)
    r=response.evaluate(p)-y
    fine=refine.evaluate(p)-y
    return dict(seed=seed,attempts=results,best=winner,primary_real=r.real.tolist(),primary_imag=r.imag.tolist(),
                refined_real=fine.real.tolist(),refined_imag=fine.imag.tolist(),
                refinement_peak=float(np.max(np.abs(r-fine))),refined_rms=float(np.sqrt(np.mean(wrap(fine*weight)**2))))


def run():
    FIT.mkdir(exist_ok=True)
    shard_idx=None; shard_total=None; seal_only=False
    args=sys.argv[1:]
    if "--shard" in args:
        spec_s=args[args.index("--shard")+1]
        shard_idx,shard_total=map(int,spec_s.split("/"))
    if "--seal" in args:
        seal_only=True
    seal,plan=init_public()
    probe(write_file=(shard_idx is None or shard_idx==0))
    keys=list(plan.keys())
    if shard_idx is not None:
        selected=[k for i,k in enumerate(keys) if i%shard_total==shard_idx]
    else:
        selected=keys
    fits={}
    status_by_key={}
    for key in selected:
        spec=plan[key]
        path=OBS/f"{key}.npz"
        file_match(path,seal["records"][key]["npz"])
        output=FIT/f"{key}.json"
        ident=dict(obs=seal["records"][key]["npz"],capsule=seal["capsule_sha256"],plan=seal["plan_sha256"],
                   calibration=seal["calibration_sha256"])
        r=None
        if output.exists():
            cand=read_json(output)
            if cand.get("inputs")==ident:
                r=cand
        if r is None:
            if seal_only:
                raise RuntimeError(f"Missing or stale fit for {key} during --seal")
            with np.load(path,allow_pickle=False) as f:
                assert set(f.files)==NPZ_FIELDS
                frame={k:f[k] for k in ("wave_nm","sigma_r","r_hat","cross_cal_e")}
            assert np.array_equal(frame["wave_nm"],spec["wave_nm"])
            r=dict(inputs=ident,**solve(key,spec,frame))
            atomic_json(output,r)
        fits[key]=file_sha256(output)
        de_exh=all(a["DE"]["budget_exhausted"] for a in r["attempts"])
        trf_acc=bool(r["best"]["success"])
        status_by_key[key]=dict(
            de_budget_exhausted_all=de_exh,
            trf_accepted=trf_acc,
            trf_status=int(r["best"]["status"]),
            search_attempts=len(r["attempts"]),
            refined_rms=float(r["refined_rms"]),
            refinement_peak=float(r["refinement_peak"]),
        )
        print(key,f"rms={r['refined_rms']:.3e}",f"qdiff={r['refinement_peak']:.3e}",
              f"trf={trf_acc}",f"att={len(r['attempts'])}",flush=True)
    if shard_idx is None:
        summary=dict(
            total_cases=len(fits),
            de_budget_exhausted_all_count=sum(v["de_budget_exhausted_all"] for v in status_by_key.values()),
            trf_accepted_count=sum(v["trf_accepted"] for v in status_by_key.values()),
            multi_attempt_restarts_count=sum(v["search_attempts"]>1 for v in status_by_key.values()),
            max_refinement_peak=max(v["refinement_peak"] for v in status_by_key.values()),
        )
        atomic_json(FIT/"fit_seal.json",dict(
            fits=fits,
            observation_seal_sha256=file_sha256(OUT/"observation_seal.json"),
            policy_probe_sha256=file_sha256(FIT/"isolation_probe.json"),
            fit_status_summary=summary,
            fit_status_by_key=status_by_key,
        ))
        print("SEALED fit_seal.json:", summary, flush=True)


if __name__=="__main__":
    run()
