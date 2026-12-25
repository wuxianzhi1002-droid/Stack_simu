"""Check model invariants, validate denominators and record crossovers and blind local refinement."""
from hashlib import sha256
from itertools import product
import platform
import sys

from pmma_baseline import (
    OUT, Model, NOMINAL, LAYERS, BOUNDS_LO, BOUNDS_HI, base, exact_cavity, detector, SI_W, SI_R, IR_W, IR_R,
)
from freeze import MATERIAL, digest, read, save
from designs import csv_table
import numpy as np
import scipy
from scipy.optimize import least_squares
from m1_8p_crlb_band_selection import select_greedy_and_swap_8p
from designs import inputs, select

def comparisons():
    w=np.arange(250.,601.)
    hsq=Model(w,material="HSQ")
    ref=base.ComplexCavityModel8P(w,hsq.geometry)
    p=np.r_[NOMINAL[:1],.01,-.01,NOMINAL[3:7],-3.25]
    actual=hsq.evaluate_complex(p,linewidth_fwhm_nm=.05)
    expected=ref.evaluate_complex(p,linewidth_fwhm_nm=.05)
    frozen_delta=float(np.max(abs(actual-expected)))
    pmodel=Model(w)
    same=pmodel._film_paths(tuple(NOMINAL[3:7]))
    ordered=list(zip(LAYERS,NOMINAL[3:7]))
    barc=ordered[:2]+[("BARC",0.,1.6+.01j)]+ordered[2:]
    barc_identity=float(np.max(abs(np.asarray(pmodel.stack_paths(barc))-np.asarray(same))))
    try:
        pmodel.stack_paths(ordered+[("BARC",10.)])
    except ValueError:
        rejected=True
    else:
        rejected=False
    convergence={}
    for material in ("I","II"):
        grid=np.array([250.,300.,450.,600.,700.,900.,1300.,1650.])
        pquad=p.copy(); pquad[0]=108.
        exact=exact_cavity(grid,pquad,material,refine=2)
        delta=float(max(abs(exact-exact_cavity(grid,pquad,material)).ravel()))
        approx=Model(grid,material=material).evaluate_complex(pquad,linewidth_fwhm_nm=.05)
        convergence[material]={"Gauss_Hermite_refinement_max_abs":delta,"envelope_approx_max_abs":float(max(abs(approx-exact).ravel()))}
    f,_,j,_=inputs(w,NOMINAL,"HSQ")
    observed={}
    for name,native in [("D","d_opt"),("E","e_opt")]:
        found=select(f,name)
        expected_select=select_greedy_and_swap_8p(np.arange(len(w)),f,10,native)
        observed[name]={"vectorized":w[found].tolist(),"frozen":w[expected_select].tolist(),
                        "identical":bool(found==expected_select)}
    result={"frozen_HSQ_adapter_max_abs":frozen_delta,"zero_thickness_BARC_max_abs":barc_identity,
            "BARC_missing_index_rejected":rejected,"quadrature_comparison":convergence,
            "greedy_implementation_comparison":observed}
    assert frozen_delta < 1e-13 and barc_identity < 1e-13 and rejected
    assert all(v["Gauss_Hermite_refinement_max_abs"] < 1e-8 for v in convergence.values())
    save(OUT/"numerical_selfcheck.json",result)
    table=[]
    for x in np.arange(250.,1701.):
        selections={}
        for mode in ("I","II"):
            resp,dark,rsh,cap=detector([x],mode)
            selections |= {f"{mode}_selected_A_W":resp[0],f"{mode}_selected_dark_A":dark[0],
                           f"{mode}_selected_shunt_ohm":rsh[0] if np.isfinite(rsh[0]) else None,
                           f"{mode}_selected_cap_F":cap[0]}
        table.append({"wavelength_nm":x,"Si_A_W":np.interp(x,SI_W,SI_R,left=0,right=0),
                      "InGaAs_A_W":np.interp(x,IR_W,IR_R,left=0,right=0),
                      "assigned_detector":"Si" if x<=1000 else "InGaAs",**selections})
    csv_table(OUT/"b_detector_response.csv",table)

def refine_m0():
    path=OUT/"blind_m0"
    seal=read(path/"fit_seal.json")
    obs_seal=read(path/"observation_seal.json")
    plan=read(path/"plan.json")
    refined={}
    for key,spec in plan.items():
        p=path/"fit"/f"{key}.json"
        o=path/"observe"/f"{key}.npz"
        assert digest(p)==seal["records"][key] and digest(o)==obs_seal["records"][key]["sha256"]
        fit=read(p)["fit"]
        with np.load(o,allow_pickle=False) as data:
            r,w=data["r_hat"],data["wave_nm"]
        for regime in ("A01","A11"):
            start=np.asarray(fit[f"theta_{regime}"])/base.SCALE_8P
            def residual(x):
                delta=(exact_cavity(w,x*base.SCALE_8P,spec["material"])-r)/.01
                values=np.r_[delta.real.ravel(),delta.imag.ravel()]
                if regime=="A11":
                    values=np.r_[values,(x[3:7]*base.SCALE_8P[3:7]-spec["prior_center"])/.5]
                return values
            result=least_squares(residual,start,bounds=(BOUNDS_LO/base.SCALE_8P,BOUNDS_HI/base.SCALE_8P),
                                 max_nfev=250,gtol=1e-13,ftol=1e-13,xtol=1e-13)
            refined[f"{key}_{regime}"]={"fit":(result.x*base.SCALE_8P).tolist(),"success":bool(result.success),
                                      "cost_before":float(np.sum(residual(start)**2)),
                                      "cost_after":float(np.sum(result.fun**2))}
    file=path/"post_blind_integral_refinement.json"
    save(file,refined)
    sealed=digest(file)
    assert digest(path/"truth.json")==obs_seal["truth_sha256"]
    truths=read(path/"truth.json")
    results=[]
    for index,result in read(file).items():
        key,regime=index.rsplit("_",1)
        error=abs((np.array(result["fit"])-truths[key]["theta"])*base.UNIT_TO_REPORT_8P)
        results.append({"config":plan[key]["config"],"regime":regime,"fit_sha256":sealed,
                        "max_film_error_nm":float(max(error[3:7])),"gap_error_nm":float(error[0]),
                        "strict_pass":bool(result["success"] and error[0]<1e-3 and max(error[3:7])<1e-4)})
    csv_table(path/"post_blind_integral_score.csv",results)

def final_audit():
    counts={"m0":(4,8), "a2":(48,96), "b":(400,800)}
    state={}
    for group,(observations,outcomes) in counts.items():
        g=OUT/f"blind_{group}"
        obs=read(g/"observation_seal.json")
        fit=read(g/"fit_seal.json")
        plan=read(g/"plan.json")
        assert len(obs["records"])==len(fit["records"])==len(plan)==observations
        assert all(len(spec["wave_nm"])==len(set(spec["wave_nm"]))==10 for spec in plan.values())
        scores=read(g/"truth.json")
        for sample_id in {spec["sample_id"] for spec in plan.values()}:
            paired=[scores[k] for k,spec in plan.items() if spec["sample_id"]==sample_id]
            assert all(x==paired[0] for x in paired), (group,sample_id)
        for key,spec in plan.items():
            theta=np.asarray(scores[key]["theta"])
            assert np.all(theta>BOUNDS_LO) and np.all(theta<BOUNDS_HI)
        assert digest(g/"truth.json")==obs["truth_sha256"]
        assert digest(g/"plan.json")==obs["plan_sha256"]
        assert digest(g/"observation_seal.json")==fit["observation_seal_sha256"]
        errors=0
        for key in plan:
            observation=obs["records"][key]
            if "sha256" in observation:
                assert digest(g/"observe"/f"{key}.npz")==observation["sha256"]
                assert digest(g/"fit"/f"{key}.json")==fit["records"][key]
                errors+=int("failure" in read(g/"fit"/f"{key}.json"))
            else:
                assert fit["records"][key] is None
        summary=read(g/"summary.json")
        assert sum(r["n"] for r in summary)==outcomes
        state[group]={"expected_observations":observations,"regime_outcomes":outcomes,"fit_exceptions":errors,
                      "generation_exceptions":sum("failure" in r for r in obs["records"].values()),
                      "scored_success":sum(r["success_count"] for r in summary)}
    assert len(read(OUT/"design_a.json")["metrics"])==12
    assert len(read(OUT/"design_b.json")["metrics"])==16
    assert not list(OUT.rglob("*.tmp"))
    assert not list(OUT.rglob("__pycache__"))
    assert len(list(OUT.glob("fig*.png")))==4
    original=MATERIAL.read_bytes().split(b"\r\n## 7. PMMA wavelength-transfer baseline",1)[0]
    before=read(OUT/"frozen_input_hashes.json")["editable_material_reference_sha256_before"]
    assert sha256(original).hexdigest()==before
    state["material_reference_original_prefix_verified"]=True
    state["high_resolution_figures"]=4
    state["environment"]={"python":sys.version.split()[0],"numpy":np.__version__,"scipy":scipy.__version__,
                          "platform":platform.platform(),"bytecode_disabled":sys.dont_write_bytecode}
    save(OUT/"delivery_selfcheck.json",state)
    print(state)

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="numerical":
        comparisons()
        refine_m0()
    else:
        final_audit()

