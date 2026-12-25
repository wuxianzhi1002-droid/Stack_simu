"""Scorer: validates sealed IO and role provenance before opening private truth."""
from public import *
from seal import FIT, OBS, PRIVATE, checked_seals, file_match, sha, stable


def verify_payload(data,digest):
    if sha(data)!=digest:
        raise ValueError("Tampered payload rejected")


def tamper_checks(obs,fit):
    key=next(iter(obs["records"]))
    fixtures={
        "observation":(OBS/f"{key}.npz",obs["records"][key]["npz"]),
        "fit":(FIT/f"{key}.json",fit["fits"][key]),
        "truth":(PRIVATE/"truth_private.json",obs["truth_commitment_sha256"]),
        "plan":(OUT/"plan_public.json",obs["plan_sha256"]),
    }
    outcomes={}
    for label,(p,digest) in fixtures.items():
        # The truth bytes are not materialized by this procedure before checked_seals.
        data=p.read_bytes()
        verify_payload(data,digest)
        k=len(data)//2
        modified=data[:k]+bytes([data[k]^1])+data[k+1:]
        try:
            verify_payload(modified,digest)
            raise AssertionError(f"Accepted altered {label}")
        except ValueError:
            outcomes[label]=dict(intact="accepted",single_byte_in_memory="rejected",offset=k)
    return outcomes


def run():
    obs,fit=checked_seals()
    file_match(PRIVATE/"truth_private.json",obs["truth_commitment_sha256"])
    truth=read_json(PRIVATE/"truth_private.json")
    plan=read_json(OUT/"plan_public.json")
    iso=read_json(FIT/"isolation_probe.json")
    assert iso["observer_import"]=="denied" and iso["private_truth"]=="denied"
    assert truth["public_run_id"]==obs.get("observer_run_id",read_json(OUT/"capsule_public.json")["run_id"])
    p0=truth["reused_bottom_samples"]
    rows=[]; channel=[]; buckets={}
    coords=np.asarray(GEOM["centers_nm"])
    for key,s in plan.items():
        r=read_json(FIT/f"{key}.json")
        true=np.array(p0[s["id"]]); p=np.array(r["best"]["parameters"])
        diff=p-true
        slopes=np.tan(np.deg2rad(p[1:3]))-np.tan(np.deg2rad(true[1:3]))
        roi=1000*diff[0]+coords@slopes
        metric=np.r_[1000*diff[0],250000*slopes,diff[3:-1],1000*diff[-1]]
        with np.load(OBS/f"{key}.npz",allow_pickle=False) as f:
            assert set(f.files)==NPZ_FIELDS
            rhat=f["r_hat"]; sig=f["sigma_r"]
        resid=np.array(r["refined_real"])+1j*np.array(r["refined_imag"])
        rmse=float(np.sqrt(np.mean(np.abs(resid*np.median(sig)/sig)**2)/2))
        assert abs(rmse-r["refined_rms"])<2e-14
        accepted=r["best"]["success"]
        jump=abs(metric[0])>100.
        raw_diag=read_json(OBS/f"{key}.json")
        rec=dict(key=key,route=s["route"],scenario=s["scenario"],sample_id=s["id"],rf=s["rf"],
                 trf_accepted=accepted,trf_status=r["best"]["status"],
                 de_budget_exhausted_all=all(z["DE"]["budget_exhausted"] for z in r["attempts"]),
                 best_source=r["best"]["source"],search_attempts=len(r["attempts"]),
                 rms=rmse,quadrature_disagreement=r["refinement_peak"],
                 peak_resid=float(np.max(np.abs(resid))),simpson_grid_diff=raw_diag.get("simpson_refinement_complex",""),
                 max_8param_nm=float(np.max(abs(metric))),max_5roi_nm=float(np.max(abs(roi))),
                 closure=bool(accepted and max(np.max(abs(metric)),np.max(abs(roi)))<.001 and rmse<1e-8),
                 c3_geometry=bool(accepted and abs(metric[0])<.5 and np.max(abs(roi))<1. and not jump),
                 jump=bool(jump), max_angle_deg=float(np.max(abs(diff[1:3]))))
        for name,val in zip(("L0_nm","tilt_x_edge_nm","tilt_y_edge_nm","PMMA_nm","PSS_nm","SOC_nm","TiO2_nm","arm_nm"),metric):
            rec["delta_"+name]=float(val)
        for name,truth_value,est_value in zip(("L0_um","beta_x_deg","beta_y_deg","PMMA_nm","PSS_nm","SOC_nm","TiO2_nm","arm_um"),true,p):
            rec["truth_"+name]=float(truth_value)
            rec["fit_"+name]=float(est_value)
        rec.update({f"delta_roi_{i}_nm":float(v) for i,v in enumerate(roi)})
        rows.append(rec)
        buckets.setdefault((s["route"],s["scenario"],s["rf"]),[]).append(rec)
        for k,w in enumerate(s["wave_nm"]):
            for i in range(5):
                dz=resid[i,k]; z=rhat[i,k]
                channel.append(dict(key=key,roi=i,wavelength_nm=w,resid_real=dz.real,resid_imag=dz.imag,
                         observation_real=z.real,observation_imag=z.imag,fit_real=(z+dz).real,fit_imag=(z+dz).imag))
    sums=[]
    for (route,s,rf),rs in buckets.items():
        rec=dict(route=route,scenario=s,rf=rf,n=len(rs),closure=sum(r["closure"] for r in rs),
                 geometry=sum(r["c3_geometry"] for r in rs),jumps=sum(r["jump"] for r in rs),
                 trf_accepted=sum(r["trf_accepted"] for r in rs),de_exhaustion=sum(r["de_budget_exhausted_all"] for r in rs),
                 max_gap=max(abs(r["delta_L0_nm"]) for r in rs))
        for n in ("max_8param_nm","max_5roi_nm","rms","peak_resid","quadrature_disagreement"):
            rec[n]=max(r[n] for r in rs)
        sums.append(rec)
    write_csv(OUT/"scores_cases.csv",rows)
    write_csv(OUT/"scores_channels.csv",channel)
    write_csv(OUT/"scores_summary.csv",sums)
    atomic_json(OUT/"scores_summary.json",sums)
    atomic_json(OUT/"role_isolation_and_tamper.json",dict(runtime_probe=iso,tamper=tamper_checks(obs,fit),
                score_order=["code/environment/frozen","observations/fit","truth commitment","open truth","score"],
                scope="Python process audit hook over Solver execution; OS account and administrator are shared."))
    print(len(rows),len(channel),flush=True)


if __name__=="__main__":
    run()
