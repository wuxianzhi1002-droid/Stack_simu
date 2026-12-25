"""Scoring role: validate observation/fit seals before opening truth."""
from common import *


def wilson(k, n):
    return list(pb.base.wilson_ci_95(k,n))


def scores():
    o = read_json(OUT / "observation_seal.json")
    f = read_json(OUT / "fit_seal.json")
    p = read_json(OUT / "plan.json")
    assert set(o["observations"]) == set(f["fits"]) == set(p)
    assert file_sha256(OUT/"observation_seal.json") == f["obs_seal"]
    assert file_sha256(OUT/"plan.json") == o["plan"]
    for key,h in f["fits"].items():
        assert file_sha256(OUT/"fits"/f"{key}.json") == h
        assert file_sha256(OUT/"observations"/f"{key}.npz") == o["observations"][key]["observation"]
        assert file_sha256(OUT/"observations"/f"{key}_integration.json") == o["observations"][key]["integration"]
    scoring = OUT / "scoring_only"
    assert file_sha256(scoring/"truth.json") == read_json(scoring/"truth_seal.json")["truth"]
    truth = read_json(scoring/"truth.json")
    centers = np.asarray(GEOM["centers_nm"])
    cases, channels, groups = [], [], {}
    for key, spec in p.items():
        route, gate, i = key.split("__")
        t = np.array(truth[i])
        fit = read_json(OUT/"fits"/f"{key}.json")
        est = np.array(fit["best"]["parameters"])
        raw = est-t
        slope = np.tan(np.deg2rad(est[1:3]))-np.tan(np.deg2rad(t[1:3]))
        roi = raw[0]*1000 + centers @ slope
        length_error = np.r_[raw[0]*1000, 250000.*slope, raw[3:-1], raw[-1]*1000]
        residual = np.array(fit["residual_real"]) + 1j*np.array(fit["residual_imag"])
        w = np.array(spec["wavelengths_nm"])
        rms = float(np.sqrt(np.mean(np.r_[residual.real.ravel(),residual.imag.ravel()]**2)))
        assert np.all(np.isfinite(est)) and np.all(np.isfinite(residual)) and np.isclose(rms,fit["best"]["rmse"],atol=1e-14)
        closure = bool(fit["final_accepted"] and np.abs(length_error).max()<.001 and np.abs(roi).max()<.001 and rms<1e-8)
        row = dict(key=key, design=route, gate=gate, id=i, final_accepted=fit["final_accepted"],
                   closure_threshold_met=closure, component_rms=rms, max_channel_complex=np.abs(residual).max(),
                   max_parameter_nm=np.abs(length_error).max(), max_roi_nm=np.abs(roi).max(),
                   delta_gap_nm=length_error[0], beta_x_error_deg=raw[1], beta_y_error_deg=raw[2],
                   beta_x_edge_nm=length_error[1], beta_y_edge_nm=length_error[2],
                   delta_arm_nm=length_error[-1], delta_PMMA_nm=raw[3], delta_PSS_nm=raw[4],
                   delta_SOC_nm=raw[5], delta_TiO2_nm=raw[6], **{f"ROI{n}_nm":r for n,r in enumerate(roi)},
                   de_budget_exhausted=fit["DE"]["budget_exhausted"], trf_status=fit["best"]["status"],
                   exact_refinement=fit["max_exact_refinement"])
        cases.append(row)
        groups.setdefault((route,gate),[]).append(row)
        for n, c in enumerate(w):
            for r, z in enumerate(residual[:,n]):
                channels.append(dict(key=key, design=route, gate=gate, id=i, roi=r,wavelength_nm=c,
                                     residual_real=z.real,residual_imag=z.imag,residual_abs=abs(z)))
    summary = []
    for (a,b),rows in groups.items():
        count = sum(r["closure_threshold_met"] for r in rows)
        accepted = sum(r["final_accepted"] for r in rows)
        edges = wilson(count,len(rows))
        result = dict(design=a,gate=b,n=len(rows),closure=count,final_accepted=accepted,
                      de_budget_exhausted=sum(r["de_budget_exhausted"] for r in rows),wilson_lo=edges[0],wilson_hi=edges[1])
        for metric in ("component_rms","max_channel_complex","max_parameter_nm","max_roi_nm",
                       "delta_gap_nm","beta_x_edge_nm","beta_y_edge_nm","beta_x_error_deg","beta_y_error_deg",
                       "delta_arm_nm","delta_PMMA_nm","delta_PSS_nm","delta_SOC_nm","delta_TiO2_nm","exact_refinement"):
            vals = np.abs([r[metric] for r in rows])
            result[metric+"_max"] = float(vals.max())
            result[metric+"_median"] = float(np.median(vals))
        summary.append(result)
    write_csv(OUT/"t0_review_cases.csv",cases)
    write_csv(OUT/"t0_review_roi_channels.csv",channels)
    write_csv(OUT/"t0_review_summary.csv",summary)
    atomic_json(OUT/"t0_review_summary.json",summary)
    print(f"{len(cases)} cases, {len(channels)} ROI-channel residuals",flush=True)


if __name__ == "__main__":
    scores()
