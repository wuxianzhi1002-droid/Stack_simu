"""Dimensioned v4 blind inversion with complete retained candidate evidence."""
from physics import *

PROFILE_EDITS = [
    ('    n_L: int = 1600,', '    scale: np.ndarray,\n    trace: dict,\n    n_L: int = 1600,'),
    ('upper[7]', 'upper[-1]'), ('lower[7]', 'lower[-1]'),
    ('    for arr in (all_raw, all_ctr):',
     '    trace.update(films=films.tolist(), gap_grid_count=n_L, dz_grid_count=n_dz,\n'
     '                 gap_evaluations=len(films)*n_L, gap_selected=[], tilt_selected=[])\n'
     '    for channel, arr in (("raw", all_raw), ("centered", all_ctr)):'),
    ('            chosen.append((float(gaps[idx]), films[fi], all_paths[fi], all_rc[fi][idx]))',
     '            chosen.append((float(gaps[idx]), films[fi], all_paths[fi], all_rc[fi][idx]))\n'
     '            trace["gap_selected"].append((channel, int(fi), float(gaps[idx]), float(pc[idx])))'),
    ('    betas_x = np.linspace',
     '    trace["dz_evaluations"] = len(chosen)*n_dz\n'
     '    trace["dz_selected"] = [(e, g, f.tolist(), d) for e,g,f,_,d in cand_Ldz]\n'
     '    betas_x = np.linspace'),
    ('        seeds.append((e0, p0 / SCALE_8P))',
     '        trace["tilt_selected"].append({"theta":p0.tolist(), "cost":e0,\n'
     '                                      "x_cost": float(err_x.min()), "y_cost":float(err_y.min())})\n'
     '        seeds.append((e0, p0 / scale))'),
    ('    seeds.sort(key=lambda x: x[0])',
     '    trace["tilt_evaluations"] = 2*201*len(seeds)\n'
     '    seeds.sort(key=lambda x: x[0])'),
]
profile = adapt(v4._roi0_and_tilt_scan_seeds, PROFILE_EDITS, {})


def fit_observation(wave, r_hat, sigma_r, geometry, plan, prior=None):
    from scipy.optimize import differential_evolution, least_squares
    from scipy.stats import qmc
    from time import perf_counter
    start = perf_counter()
    stack = plan['stack']
    nominal, lower, upper, scale = dimensions(stack)
    lower[[0,-1]] = [90.,-10.]
    upper[[0,-1]] = [110.,10.]
    bounds = lower / scale, upper / scale
    model = Cavity(wave, geometry, stack=stack)
    inv_std = 1. / np.maximum(sigma_r,1e-12)
    norm = inv_std / np.median(inv_std)
    floor = 1. / np.hypot(sigma_r,.01)
    trace = {'profile':{},'local':{}}

    def residual(x, weight, prior_center=None, forward=model):
        p = x*scale
        diff = (forward.evaluate_complex(p,linewidth_fwhm_nm=.05)-r_hat)*weight
        re_im = np.concatenate((diff.real.ravel(),diff.imag.ravel()))
        if prior_center is not None:
            re_im = np.concatenate((re_im,(p[3:-1]-prior_center)/.5))
        return re_im

    def energy(x):
        r = residual(x,norm)
        return float(np.mean(r**2))

    def local(label, starts, weight, prior_center=None, forward=model):
        runs = []
        for source,x in starts:
            result = least_squares(residual,x,args=(weight,prior_center,forward),bounds=bounds,
                                   max_nfev=250,ftol=1e-10,xtol=1e-10,gtol=1e-10)
            runs.append(dict(source=source,start=(x*scale).tolist(),parameters=(result.x*scale).tolist(),
                             rmse=float(np.sqrt(np.mean(result.fun**2))),chi2=float(np.sum(result.fun**2)),
                             success=bool(result.success),status=int(result.status),message=str(result.message),
                             nfev=result.nfev,njev=result.njev,active_mask=result.active_mask.tolist()))
        best,fallback = v4._select_best_converged(runs,'chi2')
        trace['local'][label] = runs
        return {**best,'fallback':fallback}, sorted(runs,key=lambda r:r['rmse'])

    films = qmc.scale(qmc.LatinHypercube(d=len(nominal)-4,seed=v4.DE_SEED).random(64),
                      lower[3:-1],upper[3:-1])
    profile_rank = profile(model,r_hat,norm,lower,upper,films,np.asarray(.05),'Gaussian',
                           scale=scale,trace=trace['profile'])
    seeds = [x for _,x in profile_rank]
    pop = np.random.default_rng(v4.DE_SEED).uniform(*bounds,(v4.DE_POP,len(nominal)))
    n_injected = min(len(seeds),v4.DE_POP//2)
    pop[:n_injected] = seeds[:n_injected]
    history=[]
    def generation(intermediate_result):
        history.append(dict(cost=float(intermediate_result.fun),
                            theta=(intermediate_result.x*scale).tolist()))
    de = differential_evolution(energy,list(zip(*bounds)),init=pop,seed=v4.DE_SEED,
                                maxiter=v4.DE_GEN,tol=1e-8,atol=0,
                                updating='deferred',polish=False,callback=generation)
    trace['de'] = dict(seed=v4.DE_SEED,nfev=de.nfev,nit=de.nit,maxiter=v4.DE_GEN,
                       initial_population=(pop*scale).tolist(),
                       final_population=(de.population*scale).tolist(),
                       final_population_energy=de.population_energies.tolist(),message=str(de.message),
                       history=history)
    order = np.argsort(de.population_energies,kind='stable')[:10]
    candidates = [('DE',x) for x in de.population[order]]+[('profile',x) for x in seeds[:14]]
    ranked = sorted(candidates,key=lambda item:energy(item[1]))
    diverse = [next(item for item in ranked if item[0]==source) for source in ('DE','profile')]
    selected=[]
    seen=set()
    for source,x in [*diverse,*ranked]:
        key = tuple(np.round((x*scale)[[0,-1]],2))
        if key in seen and not (len(selected)==1 and source=='profile'):
            continue
        seen.add(key)
        selected.append((source,x))
        if len(selected)==v4.LOCAL_LIMIT:
            break
    best,wls = local('A00',selected,norm)
    results={'A00':best}
    wls_starts = [('WLS',np.asarray(r['parameters'])/scale) for r in wls[:4]]
    if plan['stage']=='M2':
        # Retain the same DE and all TRF candidates; fit the exact demodulation at every well.
        exact=IntegratedCavity(wave,geometry,stack)
        exact_starts=[('WLS-integral',np.asarray(r['parameters'])/scale) for r in wls]
        results['integrated'],_ = local('integrated',exact_starts,norm,forward=exact)
    if 'A01' in plan['variants']:
        ols,_ = local('OLS',wls_starts,1.)
        starts = [*wls_starts,('OLS',np.asarray(ols['parameters'])/scale)]
        results['A01'],_ = local('A01',starts,floor)
    if 'A11' in plan['variants']:
        center = np.asarray(prior)
        clipped = np.clip(center,lower[3:-1]+.01,upper[3:-1]-.01)
        x_prior = np.asarray(best['parameters'])
        x_prior[3:-1] = clipped
        trace['prior_profile']={}
        prior_rank = profile(model,r_hat,norm,lower,upper,clipped[None,:],
                             np.asarray(.05),'Gaussian',scale=scale,trace=trace['prior_profile'],
                             n_pick_L=10,n_tilt_eval=6)
        starts = [*wls_starts[:3],('WLS+prior',x_prior/scale),
                  *[('prior_profile',x) for _,x in prior_rank[:2]]]
        results['A11'],_ = local('A11',starts,floor,center)
    return dict(results=results,trace=trace,seconds=perf_counter()-start,
                budget=dict(lhs_frames=64,gap_steps=1600,dz_steps=1600,de_population=v4.DE_POP,
                            de_generations=v4.DE_GEN,local_max_starts=v4.LOCAL_LIMIT,local_max_nfev=250))
