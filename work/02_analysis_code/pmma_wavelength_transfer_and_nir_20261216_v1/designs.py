"""M0/A1 checkpoints and B wavelength designs using scaled, eight-parameter Fisher matrices."""
from __future__ import annotations
import csv
from itertools import combinations, product

from pmma_baseline import (
    OUT, Model, NOMINAL, PARAMS, RECIPES, WINDOWS, WL_FWHM, base, detector, exact_cavity,
    radiometry, compute_complex_jacobians_8p, nk, tabulation, glass_ii, devore,
)
from freeze import save
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from lineshape_and_forward_v3 import demodulate_mstep_gls

SCALE = base.SCALE_8P
UNIT = base.UNIT_TO_REPORT_8P
TOL = base.STRICT_LIMITS_8P
K = 10
DT = 1. / (4*K)
CRITERIA = ("D", "E")
CONTROL = "frozen_HSQ_K10"
BASE_PMMA = "PMMA_on_frozen_K10"
SIOPT = "A2_nominal_D"
ROBUST = "A2_worst_E"
FIXED = np.asarray(base.get_v3_target_configs()["Opt250_Dopt_K10"], float)

def csv_table(path, rows):
    if not rows:
        raise ValueError(path)
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def quadrature_jacobian(w, theta, material, sensitivity=None):
    if sensitivity is not None:
        return compute_complex_jacobians_8p(Model(w, material=material, sensitivity=sensitivity), theta)
    def evaluate(t):
        z = exact_cavity(w, t, material)
        return np.concatenate((z.real.T,z.imag.T), axis=-1)
    differences = []
    for step in (1e-4, 0.5e-4):
        shifts = np.diag(SCALE*step)
        differences.append(np.stack([(evaluate(theta+d)-evaluate(theta-d))/(2*step) for d in shifts], axis=-1))
    j, j2 = differences
    norms = np.linalg.norm(j.reshape(-1,8),axis=0)
    check = float(np.max(np.linalg.norm((j-j2).reshape(-1,8), axis=0)/norms))
    if check > 1e-6:
        raise ValueError(f"Jacobian step-halving: {check}")
    return {"j_scaled": j, "j_phys": j/(SCALE*UNIT), "max_rel_diff": check}

def noise_variance(w, theta, material, *, wide=False, sensitivity=None, detector_fn=detector):
    model = Model(w, material=material, sensitivity=sensitivity)
    pa, pb, cross = radiometry().channel_powers_W(w, budget_mode="equal_total_power", filter_bw_nm=WL_FWHM)
    if wide:
        response, dark, rsh, cj = detector_fn(w, material)
    else:
        response = base.responsivity_a_per_w(w, base.uv_si_qe(w))
        dark, rsh, cj = np.full(len(w), 10e-12), np.full(len(w), np.inf), np.full(len(w), 30e-12)
    dc = response * (pa * model.evaluate_dc(theta) + pb)
    ac = response * np.abs(cross*model.evaluate_complex(theta, linewidth_fwhm_nm=WL_FWHM))
    peak = 1.15 * np.max(dc+ac, axis=0)
    # For the historical control the same shared gain covers the entire wavelength subset.
    tia = {}
    for capacitance, current in set(zip(cj, dark)):
        mask = (cj == capacitance) & (dark == current)
        tia[(capacitance, current)] = base.detector_circuit_params(
            "step", DT, 1., 24, float(peak[mask].max()), i_dark_A=float(current), c_j_F=float(capacitance))
    var_e = np.maximum(dc, 0.) * DT / base.Q_E
    var_e += dark * DT / base.Q_E
    var_e += 4*base.K_B*298.15/rsh/(2*DT)*(DT/base.Q_E)**2
    var_e += np.array([tia[c,d]["sigma_tia_e"]**2 + tia[c,d]["sigma_adc_quant_e"]**2 for c,d in zip(cj,dark)])
    cross_e = np.abs(cross) * response * DT / base.Q_E
    var = .5 * var_e / np.maximum(cross_e**2, 1e-60)
    return np.concatenate((var.T,var.T),axis=-1)

def inputs(w, theta, material, *, exact=False, wide=False, sensitivity=None):
    model = Model(w, material=material, sensitivity=sensitivity)
    jac = (quadrature_jacobian(w, theta, material, sensitivity) if exact
           else compute_complex_jacobians_8p(model, theta))
    var = noise_variance(w, theta, material, wide=wide, sensitivity=sensitivity)
    whitened = jac["j_phys"] / np.sqrt(var)[..., None]
    fisher = np.einsum("wmi,wmj->wij", whitened, whitened)
    return fisher, whitened, jac["j_scaled"], jac["max_rel_diff"]

def stats(w, theta, material, *, exact=False, wide=False, sensitivity=None):
    f, white, scaled, step = inputs(w, theta, material, exact=exact, wide=wide, sensitivity=sensitivity)
    wj = white.reshape(-1,8)
    normalized_j = wj*TOL
    _, sv_f, vh = np.linalg.svd(normalized_j, full_matrices=False)
    s = np.linalg.svd(scaled.reshape(-1,8), compute_uv=False)
    tol_rank = max(wj.shape)*np.finfo(float).eps*sv_f[0]
    rank = int(np.count_nonzero(sv_f > tol_rank))
    result = {"wavelengths_nm": w.tolist(), "rank": rank,
              "kappa_s_8": float(s[0]/s[-1]) if s[-1] > max(wj.shape)*np.finfo(float).eps*s[0] else None,
              "tol_fisher_min_eigenvalue": float(sv_f[-1]**2),
              "tol_fisher_logdet": float(2*np.sum(np.log(sv_f))) if rank == 8 else None,
              "jacobian_step_halving": step}
    if rank < 8:
        result |= {"crlb_1sigma": [None]*8, "film_correlation": None, "correlation": None}
    else:
        transform = (vh.T/sv_f)*TOL[:, None]
        cov = transform @ transform.T
        sigma = np.sqrt(np.diag(cov))
        corr = cov/np.outer(sigma,sigma)
        result |= {"crlb_1sigma": sigma.tolist(), "film_correlation": corr[3:7,3:7].tolist(),
                   "correlation": corr.tolist()}
    return result

def select(fisher, criterion):
    """Vectorized frozen greedy + three 1-swap sweeps; robust mode takes the minimum across recipes."""
    batch = fisher if fisher.ndim == 4 else fisher[None]
    batch = batch * (TOL[:, None] * TOL[None, :])
    reg = 1e-12*np.eye(8)
    current = np.zeros_like(batch[:,0])
    possible = np.arange(batch.shape[1])
    chosen = []
    def score(m):
        value = np.linalg.slogdet(m + reg)[1] if criterion == "D" else np.linalg.eigvalsh(m + reg)[..., 0]
        return value.min(axis=0)
    for _ in range(K):
        remaining = np.setdiff1d(possible, chosen)
        best = int(remaining[np.argmax(score(current[:,None] + batch[:,remaining]))])
        chosen.append(best)
        current += batch[:,best]
    for _ in range(3):
        improved = False
        for i, old in enumerate(chosen):
            remaining = np.setdiff1d(possible, chosen)
            stripped = current - batch[:,old]
            values = score(stripped[:,None] + batch[:,remaining])
            best = int(np.argmax(values))
            if values[best] > score(current) + 1e-11:
                chosen[i] = int(remaining[best])
                current = stripped + batch[:,chosen[i]]
                improved = True
        if not improved:
            break
    return sorted(chosen)

def closure(w, theta, material):
    raw = exact_cavity(w, theta, material)
    opd = w[:,None] * np.arange(4)/4
    z_ref = np.full(raw.shape, .8 + .05j)
    frames = 1.5 + (z_ref[:,:,None]*raw[:,:,None]*np.exp(-2j*np.pi*opd/w[:,None])).real
    demod = demodulate_mstep_gls(frames, opd, w, z_ref)
    bump = np.array([.005, .0003, -.0002, .3, -.15, .2, .1, -.005])
    def residual(s):
        error = exact_cavity(w, s*SCALE, material)-demod
        return np.r_[error.real.ravel(),error.imag.ravel()]
    solution = least_squares(residual, (theta+bump)/SCALE, xtol=1e-14,gtol=1e-14,ftol=1e-14)
    err = abs((solution.x*SCALE-theta)*UNIT)
    dm = float(np.max(abs(demod-raw)))
    return {"demod_max_abs": dm, "local_abs_error": err.tolist(), "local_bump_native": bump.tolist(),
            "threshold_pass": bool(dm < 1e-12 and err[0] < 1e-3 and max(err[3:7]) < 1e-4),
            "local_solver_success": bool(solution.success), "local_rms": float(np.sqrt(np.mean(solution.fun**2)))}

def flattened(row):
    return {key: value for key,value in row.items() if key not in ("correlation","film_correlation","crlb_1sigma")} | {
        f"sigma_{key}": value for key,value in zip(PARAMS,row["crlb_1sigma"])}

def run_a():
    grid = np.arange(250.,601.)
    designs, f_all, recipes, crosses = {}, [], [], []
    for i, recipe in enumerate(RECIPES):
        theta = NOMINAL.copy()
        theta[3:7] = recipe
        f = inputs(grid, theta, "I", exact=True)[0]
        f_all.append(f)
        for criterion in CRITERIA:
            w = grid[select(f, criterion)]
            tag = f"R{i+1}_{criterion}"
            designs[tag] = w.tolist()
            recipes.append({"recipe": i+1, "criterion": criterion, "film_nm": recipe.tolist(),
                            **stats(w, theta, "I", exact=True)})
    robust = grid[select(np.stack(f_all), "E")]
    designs[SIOPT], designs[ROBUST] = designs["R1_D"], robust.tolist()
    pairwise = []
    edges = [250,300,350,400,450,500,550,601]
    for name_a, name_b in combinations((k for k in designs if k.startswith("R")),2):
        a,b = set(designs[name_a]),set(designs[name_b])
        ha = np.histogram(list(a), bins=edges)[0]
        hb = np.histogram(list(b), bins=edges)[0]
        pairwise.append({"source":name_a,"target":name_b,"intersection":len(a&b),"union":len(a|b),
                         "jaccard":len(a&b)/len(a|b),"overlap_bin_count":int(np.minimum(ha,hb).sum()),
                         "subband_jaccard":float(np.minimum(ha,hb).sum()/np.maximum(ha,hb).sum()),
                         **{f"overlap_{left}_{right-1}":int(n) for left,right,n in zip(edges[:-1],edges[1:],np.minimum(ha,hb))}})
    self_data = {(r["recipe"],r["criterion"]):r for r in recipes}
    for criterion, source, target in product(CRITERIA,range(1,7),range(1,7)):
        theta = NOMINAL.copy()
        theta[3:7] = RECIPES[target-1]
        w = np.asarray(designs[f"R{source}_{criterion}"])
        a = stats(w,theta,"I",exact=True)
        target_base = self_data[target,criterion]
        row = {"source_recipe":source,"target_recipe":target,"criterion":criterion,**flattened(a)}
        row["kappa_ratio"] = a["kappa_s_8"]/target_base["kappa_s_8"] if a["kappa_s_8"] and target_base["kappa_s_8"] else None
        for key, value, best in zip(PARAMS,a["crlb_1sigma"],target_base["crlb_1sigma"],strict=True):
            row[f"sigma_ratio_{key}"] = value/best if value is not None and best else None
        crosses.append(row)
    robust_rows = []
    for i, recipe in enumerate(RECIPES,1):
        theta = NOMINAL.copy()
        theta[3:7] = recipe
        for name in (SIOPT,ROBUST):
            robust_rows.append({"recipe":i,"design":name,**stats(np.asarray(designs[name]),theta,"I",exact=True)})
    controls = {}
    for tag,w,material,theta in (
        (CONTROL,FIXED,"HSQ",NOMINAL), (BASE_PMMA,FIXED,"I",NOMINAL),
        ("PMMA_reselected_D",np.asarray(designs["R1_D"]),"I",NOMINAL),
        ("PMMA_reselected_E",np.asarray(designs["R1_E"]),"I",NOMINAL),
        ("archived_HSQ_operating_point",FIXED,"HSQ",np.r_[base.load_frozen_bundle()["theta_opt"],0.])):
        controls[tag] = {"frozen_definition":stats(w,theta,material), "quadrature":stats(w,theta,material,exact=True),
                         "local_closure":closure(w,theta,material), "theta_native":theta.tolist()}
    save(OUT/"m0.json",controls)
    save(OUT/"design_a.json",{"wavelengths_nm":designs,"metrics":recipes,"robust_metrics":robust_rows})
    csv_table(OUT/"a1_designs.csv",[flattened(r) for r in recipes])
    csv_table(OUT/"a1_jaccard.csv",pairwise)
    csv_table(OUT/"a1_directed_transfer.csv",crosses)
    csv_table(OUT/"a2_design_metrics.csv",[flattened(r) for r in robust_rows])
    print("M0/A1 finished",designs,flush=True)

def run_b():
    rows, designs, endpoints = [], {}, []
    sensitivity_rows = []
    for material, (window,(lo,hi)) in product(("I","II"), WINDOWS.items()):
        w = np.arange(float(lo),float(hi)+1)
        f = inputs(w,NOMINAL,material,exact=True,wide=True)[0]
        for criterion in CRITERIA:
            subset = w[select(f,criterion)]
            tag = f"B_{material}_{window}_{criterion}"
            designs[tag] = subset.tolist()
            rows.append({"design":tag,"material":material,"window":window,"criterion":criterion,
                         **stats(subset,NOMINAL,material,exact=True,wide=True)})
            if material == "II":
                for scenario in ("proxy_low","proxy_high","Cu_linear","rutile_o","rutile_e","PMMA_extrap"):
                    sensitivity_rows.append({"design":tag, "scenario":scenario,
                        **stats(subset,NOMINAL,material,wide=True,sensitivity=scenario)})
        for endpoint in (lo,hi):
            rr,dark,rsh,cj = detector([endpoint],material)
            endpoints.append({"material":material,"window":window,"nm":endpoint,"responsivity_A_W":rr[0],
                              "dark_current_A":dark[0],"shunt_ohm":rsh[0] if np.isfinite(rsh[0]) else None,"capacitance_F":cj[0]})
    save(OUT/"design_b.json",{"wavelengths_nm":designs,"metrics":rows,"sensitivity":sensitivity_rows})
    csv_table(OUT/"b_designs.csv",[flattened(r) for r in rows])
    csv_table(OUT/"b_proxy_sensitivity.csv",[flattened(r) for r in sensitivity_rows])
    csv_table(OUT/"b_detector_endpoints.csv",endpoints)
    tab = tabulation("cu_johnson.yml")
    x,y = tab[:,0],tab[:,1:]
    loo = []
    for i in np.flatnonzero((x>=250)&(x<=1700)):
        select_i = np.arange(len(x)) != i
        estimate = PchipInterpolator(x[select_i],y[select_i])(x[i])
        loo.append({"wavelength_nm":x[i],"dn":estimate[0]-y[i,0],"dk":estimate[1]-y[i,1]})
    interval = np.arange(250.,1701.)
    pchip = nk("cu_johnson.yml",interval)
    linear = nk("cu_johnson.yml",interval,linear=True)
    original = nk("cu_johnson.yml",x)
    cn = np.array([253.728,632.990,1128.950,1530.,2326.050])
    validation = {"Cu_domain_nm":[x[0],x[-1]], "Cu_max_knot_error":float(max(abs(original-(y[:,0]+1j*y[:,1])))),
                  "Cu_pchip_linear_max_dn":float(max(abs((pchip-linear).real))),
                  "Cu_pchip_linear_max_dk":float(max(abs((pchip-linear).imag))),
                  "Cu_held_knot_rmse_dn":float(np.sqrt(np.mean([k["dn"]**2 for k in loo]))),
                  "Cu_held_knot_rmse_dk":float(np.sqrt(np.mean([k["dk"]**2 for k in loo]))),
                  "C7980_22C_max_data_error":float(max(abs(glass_ii(cn)-[1.505585,1.457077,1.448930,1.444337,1.433027]))),
                  "rutile_633_o_e":[float(devore([633],"o")[0]),float(devore([633],"e")[0])]}
    save(OUT/"b_material_validation.json",validation)
    csv_table(OUT/"b_cu_interpolation_loo.csv",loo)
    print("B designs finished",flush=True)

if __name__ == "__main__":
    import sys
    {"a":run_a,"b":run_b}[sys.argv[1]]()

