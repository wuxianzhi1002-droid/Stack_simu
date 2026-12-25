"""Post-scoring diagnostic: compare sealed fits with nominal prediction at truth."""
from common import *
from collections import Counter
import csv
from kernel import Nominal


def analyze():
    score_path=OUT/"t0_review_cases.csv"
    assert score_path.is_file()
    seal=read_json(OUT/"fit_seal.json")
    obs_seal=read_json(OUT/"observation_seal.json")
    assert seal["obs_seal"]==file_sha256(OUT/"observation_seal.json")
    pl=read_json(OUT/"plan.json")
    assert file_sha256(OUT/"plan.json")==obs_seal["plan"]
    truth_dir=OUT/"scoring_only"
    truth_file=truth_dir/"truth.json"
    assert file_sha256(truth_file)==read_json(truth_dir/"truth_seal.json")["truth"]
    with score_path.open(encoding="utf-8-sig",newline="") as stream:
        scored={r["key"]:r for r in csv.DictReader(stream)}
    assert set(pl)==set(scored)==set(seal["fits"])
    truth=read_json(truth_file)
    models={}
    rows=[]
    flags=Counter()
    for key,spec in pl.items():
        fit_file=OUT/"fits"/f"{key}.json"
        obs_file=OUT/"observations"/f"{key}.npz"
        assert file_sha256(fit_file)==seal["fits"][key]
        assert file_sha256(obs_file)==obs_seal["observations"][key]["observation"]
        p=np.asarray(truth[key.split("__")[-1]])
        w=np.asarray(spec["wavelengths_nm"])
        rf=spec["gate"]!="A"
        mk=(tuple(w),spec["route"],rf)
        if mk not in models:
            models[mk]=Nominal(w,spec["route"],rf=rf,order=1536 if rf else 112)
        with np.load(obs_file,allow_pickle=False) as data:
            diff=models[mk].eval(p)-data["r_hat"]
        r=scored[key]
        truth_rms=np.sqrt(np.mean(np.abs(diff)**2)/2)
        guess=float(r["component_rms"])
        close=r["closure_threshold_met"]=="True"
        if spec["gate"] in "AB" and not close:
            reason="search_or_parameter_error" if truth_rms<1e-8 else "model_numerical_discrepancy"
            flags[reason]+=1
        else:
            reason="comparison_only" if spec["gate"]=="C" else "closed"
        rows.append(dict(key=key,gate=spec["gate"],truth_rms=truth_rms,fit_rms=guess,
                         true_nominal_peak_complex=np.abs(diff).max(),
                         center_error_nm=float(r["delta_gap_nm"]),disposition=reason))
    write_csv(OUT/"nominal_kernel_truth_diagnostic.csv",rows)
    summary=dict(rule="Post-score only; truth evaluated as a diagnostic after fit seals.",
                 failed_same_model_cases=[s for s in rows if s["disposition"] in flags],
                 maximum_truth_rms={g:max(float(s["truth_rms"]) for s in rows if s["gate"]==g) for g in "ABC"})
    atomic_json(OUT/"nominal_kernel_truth_summary.json",summary)
    print(summary,flush=True)


if __name__=="__main__":
    analyze()
