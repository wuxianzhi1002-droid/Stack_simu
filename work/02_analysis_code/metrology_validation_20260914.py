"""Independent, local metrology diagnostics; does not change V18--V20.

All lengths passed to DiagnosticModel are nm. This is NOT a replacement
production generator: known-material calibration uses the parallel limiting
case; wedge calculations use explicitly identified local-gap averaging.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, brentq
from scipy.stats import qmc
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "work/04_results_and_datasets/static_stackrt_v18_combined_in_spec_50_20260907_182712/combined_in_spec"
BASELINE = ROOT / "wiki/CURRENT_SIMULATION_TASK.md"
PARAMETERS = ["Air", "HSQ", "PSS", "SOC", "TiO2"]
SIGMA_R = 0.002  # Declared conditional detector scenario, NOT combined_in_spec.
P0 = np.array([100000., 30., 10., 40., 40.])
STANDARDS = [np.array([80000., 25., 8., 35., 45.]),
             np.array([120000., 35., 12., 45., 35.])]

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dump(path, obj):
    def default(x):
        if isinstance(x, np.ndarray): return x.tolist()
        if isinstance(x, np.generic): return x.item()
        raise TypeError(type(x).__name__)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2,
                                   default=default, allow_nan=False)+"\n", encoding="utf-8")

def table(path, rows):
    with Path(path).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

def material_n(w, delta=None):
    u = w / 1000
    n = np.array([np.ones_like(w, complex), np.full_like(w, 1.41, dtype=complex),
        np.full_like(w, 1.5+.05j, dtype=complex), (1.55+.005/u**2).astype(complex),
        (2.4+.02/u**2).astype(complex), np.full_like(w, 1.1+2.5j, dtype=complex)])
    if delta is not None:
        n[1:5] = n[1:5].real * (1+np.asarray(delta)[:, None]) + 1j*n[1:5].imag
    return n

class DiagnosticModel:
    """Exact parallel scalar TMM reflection + inherited source/QE/full ILS.

    Reference entrance medium n=1.5 is an explicit idealized low-reflectance
    boundary (4%), not claimed to be measured fused silica. All beams normal
    in this parallel limiting case. Wedge uses the local-gap approximation.
    """
    def __init__(self, config, step=.002):
        self.reported = np.linspace(200, 600, 20001)
        self.w = np.arange(199.8, 600.2+step/2, step)
        self.step = step
        self.n = material_n(self.w)
        self.a = .2
        self.k2 = 4*np.pi/self.w
        src = np.interp(self.w, config["EQ99X_WAVELENGTH_NM"], config["EQ99X_SOURCE_SHAPE"])
        s = config["SPECTROMETER"]
        half = max(s["QE_CENTER_NM"]-200, 600-s["QE_CENTER_NM"])
        x = np.clip((self.w-s["QE_CENTER_NM"])/half, -1, 1)
        qe = s["QE_EDGE"] + (s["QE_PEAK"]-s["QE_EDGE"])*(1-x*x)
        self.weight = src*qe*self.w
        self.sigma_grid = .02/2.3548200450309493/step
        self.ref = self.filter(self.weight)

    def filter(self, x):
        return gaussian_filter1d(x, self.sigma_grid, axis=-1, mode="nearest", truncate=4)

    def sample(self, x, curve=None):
        c = self.reported if curve is None else self.reported-curve
        if x.ndim == 1: return np.interp(c, self.w, x)
        return np.array([np.interp(c, self.w, v) for v in x])

    def film_amplitude(self, films, delta=None, jac=False):
        n = self.n if delta is None else material_n(self.w, delta)
        r = (n[4]-n[5])/(n[4]+n[5])
        dr = np.zeros((4, len(self.w)), complex) if jac else None
        for j in range(3, -1, -1):
            a = (n[j]-n[j+1])/(n[j]+n[j+1])
            e = np.exp(1j*self.k2*n[j+1]*films[j])
            z = r*e
            den = 1+a*z
            if jac:
                dr *= e
                dr[j] += z*(1j*self.k2*n[j+1])
                dr *= (1-a*a)/den**2
            r = (a+z)/den
        return r, dr

    def raw(self, p, delta=None, jac=False, beta=0., width_um=100., window="uniform", centroid_um=0.):
        b, db = self.film_amplitude(p[1:], delta, jac)
        if beta:
            if jac: raise ValueError("wedge Jacobian is evaluated separately")
            slope = np.tan(np.deg2rad(beta))
            z = -self.a*b*np.exp(1j*self.k2*(p[0]+1000*centroid_um*slope))
            fac = (1-self.a**2)*(1-np.abs(b)**2)/(1-np.abs(self.a*b)**2)
            accum = np.ones_like(self.w)
            power = np.ones_like(z)
            for harmonic in range(1, 17):
                power *= z
                if window == "uniform":
                    moment = np.sinc(2*harmonic*width_um*1000*slope/self.w)
                elif window == "gaussian_equal_variance":
                    moment = np.exp(-.5*(harmonic*self.k2*width_um*1000/np.sqrt(12)*slope)**2)
                else: raise ValueError(window)
                accum += 2*np.real(power)*moment
            return 1-fac*accum, None
        z = b*np.exp(1j*self.k2*p[0])
        den = 1+self.a*z
        r = (self.a+z)/den
        R = np.abs(r)**2
        if not jac: return R, None
        factor = (1-self.a**2)/den**2
        derivative = np.empty((5, len(self.w)), float)
        derivative[0] = 2*np.real(np.conj(r)*factor*z*1j*self.k2)
        derivative[1:] = 2*np.real(np.conj(r)*factor*np.exp(1j*self.k2*p[0])*db)
        return R, derivative

    def internal(self, p, delta=None, **kwargs):
        r, _ = self.raw(p, delta, **kwargs)
        return self.filter(self.weight*r)

    def predict(self, p, curve=None, delta=None, jac=False, **kwargs):
        r, j = self.raw(p, delta, jac, **kwargs)
        denominator = self.sample(self.ref, curve)
        signal = self.sample(self.filter(self.weight*r), curve)/denominator
        if not jac: return signal
        return signal, (self.sample(self.filter(self.weight*j), curve)/denominator).T

def model_checks(model, config):
    path = ROOT/"work/02_analysis_code/tmm_joint_inversion_v10.py"
    spec = importlib.util.spec_from_file_location("_validation_frozen_v10", path)
    module = importlib.util.module_from_spec(spec); sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    p = np.array([100037., 27.3, 12.4, 38.7, 42.1])
    n = np.vstack([np.full_like(model.w, 1.5, complex), model.n])
    formal = module.tmm_reflectance(model.w/1000, np.r_[p[0]/1000, p[1:], 0.], n_matrix=n)
    exact, _ = model.raw(p)
    signal, j = model.predict(p, jac=True)
    checks = {"recursive_vs_formal_TMM_max_abs": float(np.max(np.abs(formal-exact)))}
    errs = []
    for col in range(5):
        h = .01
        plus=p.copy(); minus=p.copy(); plus[col]+=h; minus[col]-=h
        fd=(model.predict(plus)-model.predict(minus))/(2*h)
        errs.append(float(np.linalg.norm(fd-j[:,col])/np.linalg.norm(fd)))
    checks["analytic_jacobian_relative_errors"] = errs
    finer = DiagnosticModel(config, .001)
    diff = finer.predict(p)-signal
    equivalent = np.linalg.lstsq(j, diff, rcond=None)[0]
    checks["half_grid_spectral_RMSE"] = float(np.sqrt(np.mean(diff**2)))
    checks["half_grid_equivalent_parameter_shift_nm"] = equivalent
    checks["pass"] = checks["recursive_vs_formal_TMM_max_abs"]<1e-10 and max(errs)<2e-5 and max(np.abs(equivalent))<.02
    if not checks["pass"]: raise RuntimeError(checks)
    return checks

def wedge_analysis(model, out):
    rows=[]
    for width in [100., 200.]:
        for beta in [.001, .003, .01, .03, .1]:
            slope=np.tan(np.deg2rad(beta)); spread=width*1000*slope
            row={"width_um":width,"relative_tilt_deg":beta,"gap_range_nm":spread,
                 "height_bias_per_1um_centroid_shift_nm":1000*slope,
                 "angle_sigma_0p01deg_error_at_50um_lever_nm":50000/np.cos(np.deg2rad(beta))**2*np.deg2rad(.01)}
            for w in [200.,400.,600.]:
                row[f"signed_uniform_visibility_{int(w)}nm"]=float(np.sinc(2*spread/w))
                row[f"gaussian_visibility_{int(w)}nm"]=float(np.exp(-.5*(4*np.pi*spread/np.sqrt(12)/w)**2))
            rows.append(row)
    table(out/"wedge_visibility.csv", rows)
    # Quadrature independently checks spatial averaging, including phase reversals.
    x=np.linspace(-50000,50000,20001); w=np.linspace(200,600,201)
    z=np.exp(4j*np.pi*x[:,None]*np.tan(np.deg2rad(.1))/w)
    quad=np.trapz(z,x,axis=0)/100000
    expected=np.sinc(200000*np.tan(np.deg2rad(.1))/w)
    checks={"quadrature_max_abs":float(np.max(np.abs(quad-expected))),
            "first_visibility_zero_nm_W100_beta0p1":200000*np.tan(np.deg2rad(.1)),
            "beta_limit_deg_uniform_V_ge_0p9_at_200nm_W100":float(np.rad2deg(np.arctan(brentq(lambda v:np.sinc(v)-.9,.001,.99)*200/200000))),
            "centroid_sigma_limit_um_for_0p3nm_at_beta0p1":.3/(1000*np.tan(np.deg2rad(.1))),
            "assumption":"local-gap, incoherent spatial sum of intensities; all returned contributions collected; no ray walk-off/pupil model"}
    # Finite-area model must tend to the parallel result for vanishing slope.
    checks["zero_slope_harmonic_closure"] = float(np.max(np.abs(model.predict(P0,beta=1e-9)-model.predict(P0))))
    assert checks["quadrature_max_abs"]<2e-8 and checks["zero_slope_harmonic_closure"]<1e-10
    spectra={"wavelength_nm":model.reported,"parallel":model.predict(P0)}
    for beta in [.01,.03,.1]: spectra[f"tilt_{beta}"]=model.predict(P0,beta=beta)
    np.savez_compressed(out/"wedge_spectra.npz",**spectra)
    fig,axs=plt.subplots(2,2,figsize=(12,7))
    for width in [100,200]:
        for beta in [.01,.03,.1]:
            axs[0,0].plot(w,np.sinc(2*width*1000*np.tan(np.deg2rad(beta))/w),label=f"W={width} um, tilt={beta} deg")
    axs[0,0].axhline(0,color="k",lw=.5);axs[0,0].set(xlabel="Wavelength (nm)",ylabel="Signed fundamental visibility")
    axs[0,0].legend(fontsize=7)
    for b in [.003,.01,.03,.1]:
        xc=np.linspace(0,10,100);axs[0,1].plot(xc,1000*xc*np.tan(np.deg2rad(b)),label=f"{b} deg")
    axs[0,1].set(xlabel="ROI centroid displacement (um)",ylabel="Apparent height change (nm)");axs[0,1].legend()
    for ax,band in zip(axs[1],[(245,248),(545,550)]):
        mask=(model.reported>=band[0])&(model.reported<=band[1])
        for label,y in spectra.items():
            if label!="wavelength_nm":ax.plot(model.reported[mask],y[mask],label=label)
        ax.set(xlabel="Wavelength (nm)",ylabel="Normalized intensity");ax.legend(fontsize=7)
    fig.tight_layout();fig.savefig(out/"wedge_diagnostics.png",dpi=170);plt.close(fig)
    return checks

def environment_analysis(out):
    # 550 nm lies inside both Ciddor and the original N2 measurement range.
    # No gas formula is silently extrapolated across the 200--300 nm band.
    w=.55; inv=w**-2
    air15=1e-8*(5792105/(238.0185-inv)+167917/(57.362-inv))
    nitrogen15=1e-8*(6497.378+3073864.9/(144-inv))
    air20=air15*288.15/293.15; nitrogen20=nitrogen15*288.15/293.15
    rows=[]
    for name,refractivity,p in [("dry_air_20C",air20,101325),("nitrogen_20C",nitrogen20,101325),
                                ("air_equivalent_residual_100Pa",air20,100),("air_equivalent_residual_10Pa",air20,10),
                                ("air_equivalent_residual_1Pa",air20,1),("ideal_vacuum",0,0)]:
        dn=refractivity*p/101325
        rows.append({"scenario":name,"wavelength_nm":550,"pressure_Pa":p,"n_minus_1":dn,"bias_if_n1_nm_at_100um":dn*100000})
    table(out/"environment_budget.csv",rows)
    return {"temperature_change_0p1K_air_bias_nm":100000*air20*.1/293.15,
            "pressure_change_10Pa_air_bias_nm":100000*air20*10/101325,
            "nitrogen_as_air_bias_nm":100000*(nitrogen20-air20),
            "density_scaling":"first-order ideal-gas refractivity scaling, not full humid-air or scanner gas model",
            "sources":["https://emtoolbox.nist.gov/wavelength/documentation.asp","https://doi.org/10.1364/JOSA.56.001059"]}

class ReferenceCalibration:
    def __init__(self,model,known_parameters):
        self.m=model
        self.knots=np.arange(200.,601.,20.)
        self.B=CubicSpline(self.knots,np.eye(len(self.knots)),axis=0)(model.reported)
        self.spectra=[model.internal(p) for p in known_parameters]
        self.derivatives=[np.gradient(f,model.step) for f in self.spectra]
        self.dref=np.gradient(model.ref,model.step)

    def evaluate(self,c,which):
        curve=self.B@c; den=self.m.sample(self.m.ref,curve)
        sig=self.m.sample(self.spectra[which],curve)
        ds=self.m.sample(self.derivatives[which],curve)
        dd=self.m.sample(self.dref,curve)
        return sig/den, ((-ds*den+sig*dd)/den**2)[:,None]*self.B

    def fit(self, observations, iterations=12):
        c=np.zeros(len(self.knots))
        history=[]
        for it in range(iterations):
            parts=[self.evaluate(c,j) for j in range(len(observations))]
            residual=np.concatenate([v[0]-y for v,y in zip(parts,observations)])
            jac=np.vstack([v[1] for v in parts])
            step=np.linalg.lstsq(jac,-residual,rcond=1e-11)[0]
            cost=float(residual@residual);history.append(cost)
            accepted=False
            for factor in [1.,.5,.25,.125,.0625]:
                trial=c+factor*step
                if np.max(np.abs(self.B@trial))>.05:continue
                trial_cost=sum(float(np.sum((self.evaluate(trial,j)[0]-y)**2)) for j,y in enumerate(observations))
                if trial_cost<=cost:
                    c=trial;accepted=True;break
            if not accepted or np.max(np.abs(factor*step))<1e-8:break
        return self.B@c,{"iterations":it+1,"cost_history":history,"calibration_RMSE":float(np.sqrt(history[-1]/(len(observations)*len(self.m.reported))))}

def fit_structure(model, observed, curve, starts, material_delta=None):
    candidates=[]
    for start in starts:
        cached={}
        def evaluate(p):
            if "p" not in cached or not np.array_equal(p,cached["p"]):
                y,j=model.predict(p,curve,delta=material_delta,jac=True)
                cached.update(p=p.copy(),y=y,j=j)
            return cached
        fit=least_squares(lambda p:(evaluate(p)["y"]-observed)/SIGMA_R,start,
            jac=lambda p:evaluate(p)["j"]/SIGMA_R,
            bounds=([95000,20,1,30,30],[105000,40,20,50,50]),
            x_scale=[50,10,10,10,10],ftol=1e-9,xtol=1e-9,gtol=1e-7,max_nfev=70)
        candidates.append({"parameters_nm":fit.x,"cost":float(fit.cost),"nfev":fit.nfev,"success":bool(fit.success),
                           "optimality":float(fit.optimality),"spectral_RMSE":float(np.sqrt(2*fit.cost/len(observed))*SIGMA_R)})
    best=min(candidates,key=lambda x:x["cost"])
    best["candidate_parameter_spread_nm"]=np.ptp(np.array([c["parameters_nm"] for c in candidates]),axis=0)
    return best

def summarize(rows):
    out={}
    for mode in sorted(set(r["mode"] for r in rows)):
        data=[r for r in rows if r["mode"]==mode]
        errors=np.array([r["error_nm"] for r in data])
        out[mode]={"count":len(data),"Air_MAE_nm":float(np.mean(np.abs(errors[:,0]))),
            "Air_bias_nm":float(np.mean(errors[:,0])),"Air_P95_abs_nm":float(np.quantile(np.abs(errors[:,0]),.95)),
            "film_MAE_nm":float(np.mean(np.abs(errors[:,1:]))),"per_film_MAE_nm":np.mean(np.abs(errors[:,1:]),axis=0),
            "mean_spectral_RMSE":float(np.mean([r["spectral_RMSE"] for r in data])),
            "terminated":sum(r["success"] for r in data),"boundary_cases":sum(r["boundary"] for r in data)}
    return out

def calibration_analysis(model,out,paths,count):
    calibrator=ReferenceCalibration(model,STANDARDS)
    one=ReferenceCalibration(model,STANDARDS[:1])
    gap_wrong=[p.copy() for p in STANDARDS]; gap_wrong[0][0]+=1;gap_wrong[1][0]+=1
    biased_gap=ReferenceCalibration(model,gap_wrong)
    film_wrong=[p.copy() for p in STANDARDS];film_wrong[0][1]+=1;film_wrong[1][1]+=1
    biased_film=ReferenceCalibration(model,film_wrong)
    third=np.array([105000.,32.,9.,42.,38.]);third_internal=model.internal(third)
    rows=[];calrows=[];curves=[];truths=[]
    rng=np.random.default_rng(2026091401)
    # Different sample structures; all guesses generated independently of truth.
    truth_design=qmc.LatinHypercube(5,seed=2026091402).random(count)
    truths_array=P0+(truth_design-.5)*np.array([40,8,4,8,8])
    init_design=qmc.LatinHypercube(5,seed=2026091403).random(2*count).reshape(count,2,5)
    for i,path in enumerate(paths[:count]):
        with np.load(path,allow_pickle=False) as d:
            true_curve=np.asarray(d["spectrometer_axis_error_total_nm"])
        ptrue=truths_array[i]
        target=model.predict(ptrue,true_curve)+rng.normal(0,SIGMA_R,len(model.reported))
        obs=[model.sample(f,true_curve)/model.sample(model.ref,true_curve)+rng.normal(0,SIGMA_R,len(model.reported)) for f in calibrator.spectra]
        corrections={"baseline":np.zeros_like(true_curve)}
        for name,cal,data in [("one_known_standard",one,obs[:1]),("two_known_standards",calibrator,obs),
                             ("standard_gaps_plus_1nm",biased_gap,obs),("standard_HSQ_plus_1nm",biased_film,obs)]:
            correction,audit=cal.fit(data);corrections[name]=correction
            heldout_observed=model.sample(third_internal,true_curve)/model.sample(model.ref,true_curve)
            heldout_pred=model.sample(third_internal,correction)/model.sample(model.ref,correction)
            calrows.append({"realization":i,"mode":name,"wavelength_RMSE_pm":float(np.sqrt(np.mean((correction-true_curve)**2))*1000),
                "wavelength_max_abs_pm":float(np.max(np.abs(correction-true_curve))*1000),
                "heldout_reference_RMSE":float(np.sqrt(np.mean((heldout_pred-heldout_observed)**2))),
                "calibration_RMSE":audit["calibration_RMSE"]})
        starts=np.array([99935,22,3,32,32])+init_design[i]*np.array([130,16,15,16,16])
        # Ordinary modes completed before the explicit oracle diagnostic.
        modes=["baseline","one_known_standard","two_known_standards"]
        if i<10:modes += ["standard_gaps_plus_1nm","standard_HSQ_plus_1nm"]
        for name in modes+["oracle_wavelength"]:
            curve=true_curve if name=="oracle_wavelength" else corrections[name]
            fit=fit_structure(model,target,curve,starts)
            err=np.asarray(fit["parameters_nm"])-ptrue
            boundary=bool(np.any(np.minimum(np.asarray(fit["parameters_nm"])-[95000,20,1,30,30],
                                           [105000,40,20,50,50]-np.asarray(fit["parameters_nm"]))<1e-4))
            rows.append({"realization":i,"mode":name,**fit,"error_nm":err,"boundary":boundary})
        curves.append(np.vstack([true_curve,corrections["one_known_standard"],corrections["two_known_standards"]]));truths.append(ptrue)
        dump(out/"calibration_fit_cases.json",rows);table(out/"calibration_curve_metrics.csv",calrows)
        print(f"calibration {i+1}/{count}: "+str({r['mode']:round(float(r['error_nm'][0]),4) for r in rows if r['realization']==i}),flush=True)
    np.savez_compressed(out/"calibration_curves.npz",wavelength_nm=model.reported,curves=np.array(curves),truth_parameters_nm=np.array(truths))
    summary=summarize(rows)
    # Finite calibration uncertainty, not a zero-noise oracle, is evaluated here.
    summary["curve_metrics"]={mode:{"count":len([r for r in calrows if r["mode"]==mode]),
        "mean_wavelength_RMSE_pm":float(np.mean([r["wavelength_RMSE_pm"] for r in calrows if r["mode"]==mode])),
        "mean_heldout_reference_RMSE":float(np.mean([r["heldout_reference_RMSE"] for r in calrows if r["mode"]==mode]))} for mode in set(r["mode"] for r in calrows)}
    dump(out/"calibration_summary.json",summary)
    return summary

def identifiability_analysis(model,out):
    cal=ReferenceCalibration(model,STANDARDS)
    # Scale columns: wavelength controls in pm, geometric length in nm.
    mats=[]
    for j,p in enumerate(STANDARDS):
        _,jq=cal.evaluate(np.zeros(len(cal.knots)),j)
        _,jp=model.predict(p,jac=True)
        gap=np.zeros((len(model.reported),len(STANDARDS)));gap[:,j]=jp[:,0]
        mats.append((jq*.001,gap))
    known=np.vstack([v[0] for v in mats]);unknown=np.vstack([np.hstack(v) for v in mats])
    sk=np.linalg.svd(known,compute_uv=False);su=np.linalg.svd(unknown,compute_uv=False)
    samplecal=ReferenceCalibration(model,[P0])
    _,jqs=samplecal.evaluate(np.zeros(len(cal.knots)),0)
    _,jps=model.predict(P0,jac=True)
    transfer=np.linalg.pinv(jps)@(jqs*.001)
    uncertainties={}
    for name,matrix in [("known_standard_gaps",known),("unknown_standard_gaps",unknown)]:
        _,s,vt=np.linalg.svd(matrix,full_matrices=False)
        covariance=(vt.T/s**2)@vt*SIGMA_R**2
        qcov=covariance[:len(cal.knots),:len(cal.knots)]
        uncertainties[name]=np.sqrt(np.maximum(np.diag(transfer@qcov@transfer.T),0))
    # Exact scale gauge for ideal phase-only references, independent of noise assumptions.
    x=np.linspace(200,600,20001);epsilon=1e-5
    phases=4*np.pi*100000/x
    transformed=4*np.pi*(100000*(1+epsilon))/(x*(1+epsilon))
    result={"known_gap_singular_values":sk,"unknown_gaps_singular_values":su,
            "known_gap_condition":float(sk[0]/sk[-1]),"unknown_gaps_condition":float(su[0]/su[-1]),
            "phase_only_scale_gauge_max_rad":float(np.max(np.abs(transformed-phases))),
            "gauge_10ppm_Air_change_nm":1.,
            "calibration_only_parameter_standard_uncertainty_nm":uncertainties,
            "note":"Known film dispersion weakly breaks ideal gauge; model errors can dominate that weak constraint. Column scaling explicitly declared."}
    dump(out/"reference_identifiability.json",result);return result

def calibration_plots(out):
    summary=json.loads((out/"calibration_summary.json").read_text(encoding="utf-8"))
    modes=["baseline","one_known_standard","two_known_standards","oracle_wavelength"]
    labels=["Uncalibrated","1 known standard","2 known standards","Oracle wavelength"]
    fig,axs=plt.subplots(1,3,figsize=(13,4))
    for ax,key,label in [(axs[0],"Air_MAE_nm","Air MAE (nm)"),(axs[1],"film_MAE_nm","Film MAE (nm)")]:
        ax.bar(np.arange(4),[summary[m][key] for m in modes]);ax.set_xticks(range(4),labels,rotation=25,ha="right");ax.set_ylabel(label);ax.set_yscale("log")
    with np.load(out/"calibration_curves.npz",allow_pickle=False) as d:
        x=d["wavelength_nm"];a=d["curves"][0]
        for j,label in enumerate(["Injected wavelength error","1 standard estimate","2 standards estimate"]):axs[2].plot(x,a[j]*1000,label=label,lw=1)
    axs[2].set(xlabel="Wavelength (nm)",ylabel="Reported - true (pm)");axs[2].legend(fontsize=7)
    fig.suptitle("Conditional calibration test: simplified materials; sigma_R=0.002; parallel limit")
    fig.tight_layout();fig.savefig(out/"calibration_diagnostics.png",dpi=170);plt.close(fig)

def material_analysis(model,out,count=50):
    # Local sensitivity study: this is not a nonlinear production inversion.
    h=1e-4
    sample,js=model.predict(P0,jac=True)
    def jmaterial(p):
        cols=[]
        for j in range(4):
            d=np.zeros(4);d[j]=h
            cols.append((model.predict(p,delta=d)-model.predict(p,delta=-d))/(2*h))
        return np.array(cols).T
    ns=jmaterial(P0); nr=[jmaterial(p) for p in STANDARDS]
    norms=np.linalg.norm(ns,axis=0)
    g=np.linalg.pinv(js)
    rng=np.random.default_rng(2026091404);rows=[]
    for i in range(count):
        dn=rng.choice([-1.,1.],4)*rng.uniform(.004,.005,4)
        errors=[rng.normal(0,SIGMA_R,len(sample)) for _ in range(3)]
        ysample=model.predict(P0,delta=dn)-sample+errors[0]
        yrefs=[model.predict(p,delta=dn)-model.predict(p)+e for p,e in zip(STANDARDS,errors[1:])]
        d1=np.linalg.lstsq(nr[0],yrefs[0],rcond=1e-10)[0]
        d2=np.linalg.lstsq(np.vstack(nr),np.concatenate(yrefs),rcond=1e-10)[0]
        film_bias=model.predict(STANDARDS[0]+np.array([0,1,0,0,0]))-model.predict(STANDARDS[0])
        dbad=np.linalg.lstsq(nr[0],yrefs[0]-film_bias,rcond=1e-10)[0]
        # A material shape change absent in both standards, present only in the target.
        for mode,estimate in [("uncalibrated",np.zeros(4)),("one_standard_material_cal",d1),
                              ("two_standards_material_cal",d2),("standard_HSQ_wrong_1nm",dbad),("oracle_material",dn)]:
            corrected=ysample-(model.predict(P0,delta=estimate)-sample)
            dp=g@corrected
            rows.append({"realization":i,"mode":mode,"linearized_error_nm":dp,"true_delta_n_relative":dn,
                         "estimated_delta_n_relative":estimate})
    summary={}
    for mode in sorted(set(r["mode"] for r in rows)):
        e=np.array([r["linearized_error_nm"] for r in rows if r["mode"]==mode])
        summary[mode]={"Air_MAE_nm":float(np.mean(np.abs(e[:,0]))),"film_MAE_nm":float(np.mean(np.abs(e[:,1:]))),
                       "per_film_MAE_nm":np.mean(np.abs(e[:,1:]),axis=0)}
    summary["scope"]="50 paired local-linear estimates; 0.4-0.5% n-real error stress (not in_spec); correct wavelength; certified gap and films; same material discrepancy shared by standards and target. Not global fits."
    dump(out/"material_calibration_cases.json",rows);dump(out/"material_calibration_summary.json",summary)
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--count",type=int,default=50)
    parser.add_argument("--skip-calibration",action="store_true")
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    started=time.time();paths=sorted(DATA.glob("*.npz"))
    if not 1<=args.count<=len(paths):raise ValueError("count outside available paired curves")
    with np.load(paths[0],allow_pickle=False) as d:config=json.loads(str(d["config_json"]))
    frozen=[ROOT/"work/01_simulation_models/01_Lumerical_Workflow/main_v10.py",ROOT/"work/02_analysis_code/tmm_joint_inversion_v10.py",BASELINE]
    before={str(p.relative_to(ROOT)):digest(p) for p in frozen}
    model=DiagnosticModel(config)
    checks=model_checks(model,config);dump(out/"numerical_checks.json",checks);print("numerical checks PASS",flush=True)
    wedge=wedge_analysis(model,out);dump(out/"wedge_checks.json",wedge);print("wedge checks PASS",flush=True)
    env=environment_analysis(out);dump(out/"environment_summary.json",env)
    ident=identifiability_analysis(model,out);print("reference identifiability complete",flush=True)
    if not args.skip_calibration:
        calibration_analysis(model,out,paths,args.count)
        calibration_plots(out)
    material_analysis(model,out,args.count);print("material sensitivity complete",flush=True)
    after={str(p.relative_to(ROOT)):digest(p) for p in frozen};assert before==after
    manifest={"version":"metrology_diagnostics_20260914","status":"complete","runtime_s":time.time()-started,
        "source_sha256":digest(__file__),"baseline_and_formal_hashes":before,"formal_sources_unchanged":True,
        "input_curves":[{"path":str(p.relative_to(ROOT)),"sha256":digest(p)} for p in paths[:args.count]],
        "config":{"band_nm":[200,600],"reported_step_nm":.02,"internal_step_nm":.002,"ILS_FWHM_nm":.02,
                  "reference_n":1.5,"reference_R":.04,"sample_noise_sigma_R":SIGMA_R,"count":args.count},
        "scope":"Local CPU diagnostic; exact parallel low-reference TMM with simplified inherited film materials; separate local-gap wedge model; NOT StackRT-generated new production data; NOT V18 combined_in_spec performance.",
        "truth_isolation":"True sample structure never used for starts, ranking, stopping; true wavelength curves used only for synthetic acquisition and last oracle diagnostic. Ordinary corrections use independent noisy reference spectra. Material sensitivity explicitly uses design-point Jacobians.",
        "outputs":[{"name":p.name,"sha256":digest(p),"bytes":p.stat().st_size} for p in sorted(out.iterdir()) if p.is_file()]}
    dump(out/"manifest.json",manifest);print(json.dumps({"status":"complete","output":str(out),"runtime_s":manifest["runtime_s"]}),flush=True)

if __name__=="__main__":main()
