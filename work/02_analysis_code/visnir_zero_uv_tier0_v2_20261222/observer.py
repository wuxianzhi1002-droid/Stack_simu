"""Independent Observer process. Simpson frames, private truth and commitment."""
from public import *
from seal import OBS, PRIVATE, sha, stable, file_match, capsule
from scipy.integrate import simpson

OBS_MASTER_SEED=473569108


def partitions(center,span,edge):
    breaks=np.r_[center-span,center+span,edge+np.array([-10,-5,-2,0,2,8]),pb.SI_W]
    return np.unique(np.r_[center-span,breaks[(breaks>center-span)&(breaks<center+span)],center+span])


def sample_grid(bounds,ref=1):
    def make(a,b):
        n=max(16,int(np.ceil((b-a)/.0006/2))*2)*ref
        return np.linspace(a,b,n+1)
    pieces=[make(a,b) for a,b in zip(bounds[:-1],bounds[1:])]
    lam=np.concatenate(pieces)
    ws=[]
    for piece in pieces:
        h=(piece[-1]-piece[0])/(len(piece)-1)
        wt=np.ones(len(piece)); wt[1:-1:2]=4; wt[2:-1:2]=2
        ws.append(wt*h/3)
    return lam,np.concatenate(ws)


def response_grid(w,route,k,cal,ref):
    center,span,edge=band(w,route,k,cal)
    wl,quad=sample_grid(partitions(center,span,edge),ref)
    profile=absolute_density(wl,w,route,k,cal,edge)
    pwr=profile*quad
    density=pwr/pwr.sum()
    resp=pb.detector(wl,"II")[0]
    return wl,density*resp,float(pwr.sum())


def generate(w,route,p,scenario,ref,cal_e=None,rf=True):
    pert=1 if scenario=="bounded_plus" else -1 if scenario=="bounded_minus" else 0
    c=calibration(route,scenario,pert)
    goal=objective_calibration(dict(route=route,scenario=scenario))
    d=opd(w,route)
    mix=spill_matrix(len(w),route,c["extra"],pert)
    dt=1/(6 if route=="4b" else 4*len(w))
    a,b,cross=arm_powers(w,route)
    exp_e=dt/Q_E
    if cal_e is None:
        resp_nom=np.array([response_grid(w,route,k,goal,ref)[1].sum() for k in range(len(w))])
        cal_e=cross*resp_nom*exp_e
    arr=np.zeros((5,len(w),d.shape[-1]))
    coherence=[]
    coverage=[]
    for k in range(len(w)):
        lam,wt,coverage_k=response_grid(w,route,k,c,ref)
        coverage.append(coverage_k)
        model=optical(lam)
        z=model.evaluate_complex(p[:7])
        dc=model.evaluate_dc(p)
        if rf:
            eta=coating(lam,c["ar"],pert)
            ph=4*np.pi*3e6*pb.glass_ii(lam)/lam
            pr=np.exp(1j*ph)
            zr=(eta/pr+(1-abs(eta)**2)*z/(1+eta*z*pr))/.995
            dc=abs(zr)**2+np.maximum(dc-abs(z)**2,0)
            z=zr
            base=ph[len(ph)//2]
            coherence.append(abs(wt@np.exp(1j*(ph-base))/np.sum(wt)))
        z*=np.exp(-4j*np.pi*1000*p[-1]/lam)
        current=(a[:,k]*(dc@wt)+b[:,k]*wt.sum())[:,None]
        for j in np.flatnonzero(mix[:,k]):
            e=np.exp(-2j*np.pi*d[j,:,None]/lam)
            mod=(z*wt)@e.T
            arr[:,j,:]+=mix[j,k]*(current+cross[:,k,None]*mod.real)*exp_e
    v=np.empty((5,len(w)),complex)
    for j,m in enumerate(design_matrix(w,d)):
        coeff=np.linalg.lstsq(m,(arr[:,j,:]/cal_e[:,j,None]).T,rcond=None)[0]
        v[:,j]=coeff[1]+1j*coeff[2]
    return arr,v,cal_e,coherence,coverage


def planned_cases():
    old=read_json(V1_OUT/"designs.json")
    plan={}
    for route,label in ROUTES.items():
        w=old[label]["wavelengths_nm"]
        for s in SCENARIOS:
            for i in range(8):
                plan[f"{route}__{s}__{i:02d}"]=dict(route=route,scenario=s,id=f"{i:02d}",wave_nm=w,rf=True)
        for variant in ("A","B"):
            prev=f"{route}_same8__{variant}__02"
            w2=old[route+"_same8"]["wavelengths_nm"]
            plan[f"{route}__same8_{variant}__02"]=dict(route=route,scenario="same8",id="02",
                                                       wave_nm=w2,rf=variant=="B", archival=prev)
    return plan


def calibration_record(plan):
    records={}
    for route in ROUTES:
        d=next(spec for spec in plan.values() if spec["route"]==route and spec["scenario"]=="calibrated")
        w=np.array(d["wave_nm"])
        x=np.linspace(-6 if route=="5a" else -.95,6 if route=="5a" else .95,8193)
        cal=objective_calibration(d)
        functions=np.stack([absolute_density(x+center,w,route,k,cal,band(w,route,k,cal)[2]) for k,center in enumerate(w)])
        path=OUT/f"calibration_{route}_spectra.csv"
        write_csv(path,[{"offset_nm":a,**{f"nm_{ww:g}":y for ww,y in zip(w,b)}} for a,b in zip(x,functions.T)])
        op=opd(w,route)
        r=coating(w,True,0)
        records[route]=dict(wave_nm=w.tolist(),opd_nom_nm=op.tolist(),
                      condition_numbers=np.linalg.cond(design_matrix(w,op)).tolist(),
                      spill_target_by_source=spill_matrix(len(w),route,True,0).tolist(),
                      window_physical_thickness_nm=3e6, window_model="Corning 7980 proxy",
                      window_roundtrip_OPD_at_centers_nm=(6e6*pb.glass_ii(w)).tolist(),
                      surface_complex_reflectivity_real=r.real.tolist(),surface_complex_reflectivity_imag=r.imag.tolist(),
                      synthetic_calibration=True, spectral_table_sha256=file_sha256(path), spectral_table=path.name)
    return records


def run():
    OBS.mkdir(exist_ok=True)
    PRIVATE.mkdir(exist_ok=True)
    identity=capsule()
    fixed_plan=planned_cases()
    t=read_json(V1_OUT/"scoring_only/truth.json")
    rng=np.random.default_rng(OBS_MASTER_SEED)
    secret=dict(reused_bottom_samples=t,observer_nonce=rng.bytes(32).hex(),observer_master_seed=OBS_MASTER_SEED,
                public_run_id=identity["run_id"])
    truth_path=PRIVATE/"truth_private.json"
    plan_path=OUT/"plan_public.json"
    cal_path=OUT/"calibration_public.json"
    seal_path=OUT/"observation_seal.json"
    if seal_path.exists():
        saved=read_json(seal_path)
        file_match(truth_path,saved["truth_commitment_sha256"])
        file_match(plan_path,saved["plan_sha256"])
        file_match(cal_path,saved["calibration_sha256"])
        for key,r in saved["records"].items():
            file_match(OBS/f"{key}.npz",r["npz"])
            file_match(OBS/f"{key}.json",r["diagnostic"])
        print("Verified sealed archive",len(saved["records"]),flush=True)
        return
    atomic_json(truth_path,secret)
    atomic_json(plan_path,fixed_plan)
    atomic_json(cal_path,calibration_record(fixed_plan))
    records={}
    for key,spec in fixed_plan.items():
        w=np.array(spec["wave_nm"])
        obs=OBS/f"{key}.npz"
        p=np.array(t[spec["id"]])
        if "archival" in spec:
            src=V1_OUT/"observations"/(spec["archival"]+".npz")
            obs.write_bytes(src.read_bytes())
            diagnostic=dict(archive_source=src.name,source_sha256=file_sha256(src))
        else:
            f0,r0,ce,_,_=generate(w,spec["route"],p,spec["scenario"],1)
            f1,r1,ce,revisit,coverage=generate(w,spec["route"],p,spec["scenario"],2,ce)
            np.savez_compressed(obs,wave_nm=w,r_hat=r1,sigma_r=np.ones_like(r1.real),frames_e=f1,
                                opd_nom_nm=opd(w,spec["route"]),cross_cal_e=ce)
            diagnostic=dict(simpson_refinement_complex=float(np.max(np.abs(r1-r0))),
                simpson_refinement_frame_rel=float(np.max(np.abs(f1-f0))/np.max(np.abs(f1))),
                spectral_unnormalized_mass=coverage,RF_first_return_coherence=revisit)
        jq=OBS/f"{key}.json"
        atomic_json(jq,diagnostic)
        records[key]=dict(npz=file_sha256(obs),diagnostic=file_sha256(jq))
        if spec["id"] in ("07",) or "archival" in spec:
            print(key,flush=True)
    atomic_json(seal_path,dict(records=records,plan_sha256=file_sha256(plan_path),
                  calibration_sha256=file_sha256(cal_path),capsule_sha256=file_sha256(OUT/"capsule_public.json"),
                  truth_commitment_sha256=file_sha256(truth_path), observer_role="Simpson raw-frame subprocess"))


if __name__=="__main__":
    run()
