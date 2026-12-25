"""M1 optical constants, numerical derivatives, and wavelength design."""
from physics import *
import csv
from time import perf_counter

GRID = np.arange(250., 601.)
W_SPOTS = [250, 266, 280, 300, 325, 350, 375, 400, 425, 450, 500, 550, 600]


def csv_rows(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open('w', newline='', encoding='utf-8-sig') as file:
        table = csv.DictWriter(file, fieldnames=fields)
        table.writeheader()
        table.writerows(rows)


def jacobian(model, p, scale, step):
    basis = np.eye(len(p)) * scale * step
    values = [(model.evaluate_complex(p + dp, linewidth_fwhm_nm=.05)
               - model.evaluate_complex(p - dp, linewidth_fwhm_nm=.05)).T /
              (2.0 * step) for dp in basis]
    z = np.stack(values, axis=-1)
    return np.concatenate((z.real, z.imag), axis=1)


def metric(indices, j, sigma, scale, names, limits):
    idx = np.asarray(indices)
    js = j[idx].reshape(-1, len(names))
    s = np.linalg.svd(js, compute_uv=False)
    jw = (j[idx] / sigma[idx, :, None]).reshape(-1, len(names))
    _, sv, vt = np.linalg.svd(jw, full_matrices=False)
    rank = int(np.linalg.matrix_rank(jw))
    cov = (vt.T / sv**2) @ vt if rank == len(names) else None
    crlb = np.sqrt(np.diag(cov)) if cov is not None else None
    corr = cov / crlb / crlb[:, None] if cov is not None else None
    svtol = np.linalg.svd(jw * limits / scale, compute_uv=False)
    return dict(wave_nm=GRID[idx].tolist(), kappa_scaled=float(s[0]/s[-1]), rank=rank,
                singular_values_scaled=s.tolist(), tolerance_fisher_min_eigenvalue=float(svtol[-1]**2),
                tolerance_fisher_logdet=float(2*np.log(svtol).sum()),
                crlb=dict(zip(names, (crlb * scale).tolist())) if crlb is not None else None,
                film_correlations=dict(zip(names[3:-1], [
                    dict(zip(names[3:-1], v)) for v in corr[3:-1, 3:-1].tolist()
                ])) if corr is not None else None)


def select(f, count, criterion):
    """Frozen greedy plus at most three 1-swap passes, batched over alternatives."""
    reg = 1e-12 * np.eye(f.shape[1])

    def score(a):
        if criterion == 'D':
            return np.linalg.slogdet(a + reg)[1]
        return np.linalg.eigvalsh(a + reg)[:, 0]

    picked = []
    rest = np.ones(len(f), dtype=bool)
    total = np.zeros_like(reg)
    for _ in range(count):
        ix = np.flatnonzero(rest)
        chosen = int(ix[np.argmax(score(total + f[ix]))])
        rest[chosen] = False
        picked.append(chosen)
        total += f[chosen]
    for _ in range(3):
        improved = False
        for pos, old in enumerate(picked):
            ix = np.flatnonzero(rest)
            vals = score(total - f[old] + f[ix])
            best = int(np.argmax(vals))
            if vals[best] > score(total[None, :, :])[0] + 1e-11:
                chosen = int(ix[best])
                total += f[chosen] - f[old]
                rest[chosen] = False
                rest[old] = True
                picked[pos] = chosen
                improved = True
        if not improved:
            break
    return sorted(picked)


def main():
    started = perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    verify_upstream(OUT / 'frozen_input_hashes.json', before=True)
    bundle, rad = initialize()
    geometry = bundle['geometry']
    # Peak normalization power is global within each set in the frozen radiometry.
    # For design use a common 351-point spectral-workpoint normalization, with dt at target K.
    pa, pb, cross = rad.channel_powers_W(GRID)
    resp = cb.responsivity_a_per_w(GRID, cb.uv_si_qe(GRID))
    all_rows, results, derivative_check, dcache, data = [], {}, [], {}, {}
    for stack in ('four', 'five', 'transparent'):
        nominal, _, _, scale_native = dimensions(stack)
        names = ['L0_nm', 'beta_x_deg', 'beta_y_deg',
                 *[x + '_nm' for x in LAYERS if stack != 'four' or x != 'BARC'], 'dz_arm_nm']
        units = np.ones(len(nominal))
        units[[0, -1]] = 1e3
        scale = scale_native * units
        limits = np.array([1., .002, .002, *([.5]*(len(nominal)-4)), 1.])
        model = Cavity(GRID, geometry, stack=stack)
        exact = IntegratedCavity(GRID, geometry, stack)
        h = 2.5e-5
        j_h = jacobian(exact, nominal, scale_native, h)
        j_half = jacobian(exact, nominal, scale_native, h/2)
        norms = np.linalg.norm(j_h.reshape(-1, len(nominal)), axis=0)
        diff = np.linalg.norm((j_h-j_half).reshape(-1, len(nominal)), axis=0)
        derivative_check.extend(dict(stack=stack, parameter=n, h_scaled=h, native_step=h*s,
                                     norm_jh=v, norm_jhalf=u, norm_difference=d, relative=d/v)
                                for n,s,v,u,d in zip(names,scale_native,norms,
                                np.linalg.norm(j_half.reshape(-1,len(nominal)),axis=0),diff))
        if not np.max(diff/norms) < 1e-6:
            raise ValueError(f'{stack} Jacobian convergence failed: {diff/norms}')
        dc = resp[None, :] * (pa * model.evaluate_dc(nominal) + pb)
        ac = np.abs(cross * exact.evaluate_complex(nominal)) * resp[None, :]
        r_stack = model.rt(GRID, model.n[1:], nominal[3:-1], model.transverse)[0]
        if np.any(np.abs(r_stack)>1.000000001) or np.any(model.n.imag < 0):
            raise ValueError('Failed passive stack check')
        dcache[stack] = (j_half, names, scale, limits, dc, ac)
        data[stack] = (model, j_half/scale, r_stack)
        results[stack] = {}

    def noise(dc, ac, k, indices=None):
        pa_use, pb_use, cross_use = pa, pb, cross
        if indices is not None:
            pa_i,pb_i,cross_i = rad.channel_powers_W(GRID[indices])
            mult = float(np.mean(np.abs(cross_i)) / np.mean(np.abs(cross[:, indices])))
            dc, ac = dc[:, indices]*mult, ac[:, indices]*mult
            cross_use, resp_use = cross_i, resp[indices]
        else:
            resp_use = resp
        dt = 1./(4*k)
        circuit = cb.detector_circuit_params('step', dt, 1., 24, 1.15*float(np.max(dc + ac)))
        var = (dc+10e-12)*dt/cb.Q_E + circuit['sigma_tia_e']**2 + circuit['sigma_adc_quant_e']**2
        zr = np.abs(cross_use)*resp_use[None,:]*dt/cb.Q_E
        sigma = (np.sqrt(.5 * var)/zr).T
        return np.concatenate((sigma,sigma), axis=1)

    def evaluate(stack, idx):
        j, names, scale, limits, dc, ac = dcache[stack]
        subset_noise = np.ones((len(GRID),10))
        subset_noise[idx] = noise(dc,ac,len(idx),idx)
        return metric(idx,j,subset_noise,scale,names,limits)

    for stack in ('five','four'):
        j, names, scale, limits, dc, ac = dcache[stack]
        for k in (10,12,15):
            js = j / noise(dc, ac, k)[:, :, None] * (limits/scale)
            per = np.einsum('wmp,wmq->wpq',js,js)
            for criterion in ('D','E'):
                idx = select(per,k,criterion)
                row = evaluate(stack, idx)
                results[stack][f'{criterion}{k}'] = row
                all_rows.append({'stack':stack,'design':f'{criterion}{k}',
                                **{key:value for key,value in row.items() if key not in
                                   ('crlb','film_correlations','singular_values_scaled')},**row['crlb']})
    selected = {str(k): max((f'D{k}',f'E{k}'), key=lambda key:
                            results['five'][key]['tolerance_fisher_min_eigenvalue']) for k in (10,15)}
    for key in ('D10','E10'):
        idx = np.searchsorted(GRID,results['four'][key]['wave_nm'])
        results['five'][f'from_four_{key}'] = evaluate('five',idx)
    for key in selected.values():
        idx = np.searchsorted(GRID,results['five'][key]['wave_nm'])
        results['four'][f'from_five_{key}'] = evaluate('four',idx)
        results['transparent'][f'from_five_{key}'] = evaluate('transparent',idx)
        j,names,scale,limits,dc,ac = dcache['five']
        idx_noise = np.ones((len(GRID),10))
        idx_noise[idx] = noise(dc,ac,len(idx),idx)
        drop = np.arange(len(names))!=4
        results['five'][f'fixed_BARC_{key}'] = metric(
            idx,j[:,:,drop],idx_noise,scale[drop],np.asarray(names)[drop],limits[drop])

    barc = barc_index(GRID)
    alpha = 4*np.pi*barc.imag / GRID
    optical_rows = []
    for i,w in enumerate(GRID):
        cosbarc = np.sqrt(1-(data['five'][0].transverse[i]/barc[i])**2)
        depth = 4*np.pi*(barc[i]*cosbarc).imag*50/w
        row = dict(wavelength_nm=w, PMMA_n=pmma_index(w), PMMA_k=0.,
                   BARC_n=barc[i].real, BARC_k=barc[i].imag,
                   normal_alpha_per_nm=alpha[i], single_pass_power=np.exp(-depth),
                   double_pass_power=np.exp(-2*depth))
        for label,(model,j,r) in data.items():
            row[f'{label}_stack_R'] = abs(r[i])**2
            for n in ('L0','PSS','SOC','TiO2'):
                pos = dcache[label][1].index(n+'_nm')
                row[f'{label}_{n}_obs_dnorm_per_nm'] = np.linalg.norm(j[i,:,pos])
        optical_rows.append(row)
    for stack in ('four','five','transparent'):
        for row in optical_rows:
            if not 0 <= row['single_pass_power'] <= 1:
                raise ValueError('Invalid optical depth')

    w_test = np.array([250.,266.,400.,532.,600.])
    control = Cavity(w_test, geometry, stack='four')
    frozen_ref = cb.ComplexCavityModel8P(w_test, geometry)
    frozen_ref.n[2] = pmma_index(w_test)
    five = Cavity(w_test, geometry)
    p4 = dimensions('four')[0]
    p0 = NOMINAL.copy()
    p0[4] = 0.
    checks = {}
    for name,args in [('evaluate_complex', {'linewidth_fwhm_nm':.05}),('evaluate_dc',{})]:
        ref = getattr(frozen_ref,name)(p4,**args)
        checks[name+'__four_minus_frozen_pmmasub'] = float(np.max(np.abs(getattr(control,name)(p4,**args)-ref)))
        checks[name+'__zero_barc_minus_four'] = float(np.max(np.abs(getattr(five,name)(p0,**args)-ref)))
    assert max(checks.values()) < 1e-14, checks
    lam16,_ = quadrature_grid(np.array([250.,600.]))
    int16 = IntegratedCavity(w_test,geometry,'five')
    int32 = IntegratedCavity(w_test,geometry,'five',order=32)
    acq = acquire(w_test,NOMINAL,geometry,rad,zero_noise=True,include_rf_top=False)
    max_rf_grids = [v4.lineshape_quadrature_grid(w,.05,max_opd_nm=2*float(
                    cb.c79_group_index(np.array([w]))[0])*3e6)[0] for w in [250.,600.]]
    exact16 = int16.evaluate_complex(NOMINAL)
    checks.update(gauss_hermite_16_vs_32_max_abs=float(np.max(np.abs(exact16-int32.evaluate_complex(NOMINAL)))),
                  gauss_hermite_16_vs_frozen_integral_max_abs=float(np.max(np.abs(exact16-acq['r_hat']))),
                  gauss_hermite_lam_support_nm=[float(lam16.min()),float(lam16.max())],
                  frozen_line_integral_support_nm=[float(max_rf_grids[0][0]),float(max_rf_grids[-1][-1])],
                  radiometry_center_support_nm=rad.wave_all[[0,-1]].tolist())
    assert checks['gauss_hermite_16_vs_frozen_integral_max_abs'] < 1e-10, checks
    write(OUT/'m1_design.json',dict(selected=selected,metrics=results,checks=checks,
          optical_coefficients=dict(eps_inf=BARC_EPS_INF,oscillators=BARC_OSC.tolist()),
          seconds=perf_counter()-started,nominal=NOMINAL.tolist(),
          derivative_norm='Euclidean norm over all 351 x 10 real/imag coordinates; denominator norm at h'))
    csv_rows(OUT/'m1_design.csv',all_rows)
    csv_rows(OUT/'m1_derivative_check.csv',derivative_check)
    csv_rows(OUT/'m1_optical.csv',optical_rows)
    print('M1 seconds', perf_counter()-started, 'selected', selected, 'checks', checks, flush=True)


if __name__ == '__main__':
    main()
