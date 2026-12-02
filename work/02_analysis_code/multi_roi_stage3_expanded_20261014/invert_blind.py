"""New callback qualification followed by a finite-budget unknown-film pilot.

Only observations.npz enters inversion. No generation.json, previous recovered
parameters or truth initialization. A finite search is NOT global uniqueness.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'multi_roi_unknown_film_20261011'))
from scipy.optimize import differential_evolution, least_squares
from seven_backend import UnknownFilm, LO, HI, SCALE, FD, NAMES
from source_bridge import verify_sources, gpu_source_hashes, availability


def save(path, obj):
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')
    temporary.replace(path)


def qualify(g, output):
    cpu = UnknownFilm(g.b.p, backend='numpy-diagnostic', chunk=1)
    # Independent off-nominal, nonzero-tilt points and zero-tilt control.
    points = np.array([[100.24, .043, -.039, 23., 17., 47., 33.],
                       [99.87, -.049, .047, 37., 4., 32., 48.],
                       [101.16, 0., 0., 26., 13., 44., 36.]])
    errors = []; closure = []
    for u in points:
        gpu = g.b.host(g.predict(u[None])[0])
        cp = cpu.predict(u[None])[0]
        errors.append(float(np.max(abs(gpu-cp))))
        # Compare batched variable-film algebra with the original scalar rt.
        r0, rb, td, tu, rw, _ = cpu.b.eq.cavity_terms(cpu.b.w, u[3:], gap_angle_deg=cpu.b.p['theta_deg'])
        paths = np.empty((len(cpu.b.w), 13), complex); paths[:, 0] = r0
        paths[:, 1:] = (td*tu*rw)[:, None]*(rb*rw)[:, None]**np.arange(12)
        cpu.b.correlations = np.stack([np.sum(paths[:, m:]*paths[:, :13-m].conj(), axis=1) for m in range(13)])
        closure.append(float(np.max(abs(cp-cpu.b.proxy_device(u[:3])))))
    cpu.b.set_observations(g.b.host(g.b.observed))
    ce = cpu.energies(points); ge = g.energies(points)
    x = points[0]/SCALE
    cr, cj = cpu.evaluate_local(x); gr, gj = g.evaluate_local(x)
    jrel = float(np.linalg.norm(cj-gj)/np.linalg.norm(cj))
    result = dict(passed=max(errors)<1e-9 and max(closure)<1e-9 and jrel<1e-6
                  and np.array_equal(np.argsort(ce), np.argsort(ge))
                  and np.allclose(ce, ge, atol=1e-10, rtol=1e-8)
                  and bool(np.isfinite(gj).all()),
                  CPU_GPU_max_abs=errors, scalar_TMM_closure_max_abs=closure,
                  population_CPU=ce.tolist(), population_GPU=ge.tolist(),
                  Jacobian_relative_L2=jrel, physical_steps=FD.tolist(), test_parameters=points.tolist(),
                  limits='Three representative points, not full bounds qualification or spatial-model certification')
    save(output/'qualification.json', result)
    if not result['passed']:
        raise RuntimeError('Unknown-film callback qualification failed: '+json.dumps(result))
    return result


def main(args):
    out = args.output
    if out.exists():
        raise ValueError('Choose fresh output; preserve previous results')
    out.mkdir(parents=True)
    begin = time.perf_counter()
    def notify(stage, **fields):
        obj = dict(stage=stage, elapsed_seconds=time.perf_counter()-begin, **fields)
        save(out/'progress.json', obj); print(json.dumps(obj), flush=True)
    try:
        notify('initializing')
        known=json.loads(args.instrument.read_text()) if args.instrument else {}
        if set(known)&{'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'}: raise ValueError('Unknown parameters forbidden in instrument input')
        g = UnknownFilm(config=known,backend='cuda')
        with np.load(args.observations, allow_pickle=False) as data:
            if not np.array_equal(data['wavelength_nm'], g.b.axis):
                raise ValueError('Observation wavelength mismatch')
            g.b.set_observations(data['spectra'])
        if g.b.observed.shape != (5, 20001) or g.b.axis[0] != 200 or g.b.axis[-1] != 600:
            raise ValueError('This pilot requires five ROIs / continuous 200–600 nm / 20001 points')
        manifest = dict(configuration=g.b.p, parameter_names=NAMES, bounds=[LO.tolist(), HI.tolist()],
                        sources=verify_sources(), gpu_sources=gpu_source_hashes(), runtime=availability(),
                        new_sources={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},
                        observation_sha256=hashlib.sha256(args.observations.read_bytes()).hexdigest(),
                        seed=args.seed, population_size=56, generations=args.generations,
                        known='material n,k; source/QE/ILS; geometry of ROI; incidence angle',
                        unknown='L0, two wedge slopes, four spatially uniform film thicknesses',
                        initialization='Bounds-derived profile and fresh seeded uniform population; no truth or previous fit input',
                        inverse_model='TMM + local wedge + uniform circular ROI average; NO full spatial correction',
                        precision='float64/complex128', batch_chunk=2)
        save(out/'manifest.json', manifest)
        notify('qualifying_new_callbacks')
        qualify(g, out)
        notify('qualified')
        setup = time.perf_counter()-begin
        started = time.perf_counter(); rng = np.random.default_rng(args.seed)
        population = rng.uniform(LO, HI, size=(56, 7))
        # Independent thickness templates (fractional bounds, not truth). Each
        # profile scans all L; zero slopes only serve coarse candidate search.
        grid = np.linspace(95, 105, 501); profiles = []
        templates = [[.2, .8, .7, .3], [.8, .2, .3, .7], [.5, .5, .5, .5]]
        seeds = []
        for k, fraction in enumerate(templates):
            films = LO[3:]+np.array(fraction)*(HI[3:]-LO[3:])
            candidates = np.column_stack([grid, np.zeros((501, 2)), np.tile(films, (501, 1))])
            cost = g.energies(candidates); profiles.append(cost)
            minima = [i for i in range(1, 500) if cost[i]<=cost[i-1] and cost[i]<=cost[i+1]]+[0,500]
            seeds.extend(candidates[i] for i in sorted(minima, key=lambda i: cost[i])[:4])
            notify('coarse_profile', template=k+1, total=3)
        population[:len(seeds)] = np.array(seeds)
        np.savez_compressed(out/'initialization.npz', population=population, profile_L_um=grid, profile_MSE=profiles)
        generation = 0
        def callback(x, convergence):
            nonlocal generation
            generation += 1
            notify('global_DE', generation=generation, total=args.generations, convergence=float(convergence))
        result = differential_evolution(lambda x: g.energies(x.T), list(zip(LO,HI)),
                     init=population, seed=args.seed, maxiter=args.generations, tol=1e-8, atol=0,
                     updating='deferred', vectorized=True, polish=False, callback=callback)
        save(out/'global.json', dict(parameters=result.x.tolist(), MSE=float(result.fun), success=bool(result.success),
                                    message=str(result.message), generations=int(result.nit),
                                    population=result.population.tolist(), population_energies=result.population_energies.tolist()))
        # Retain both independent profile basins and evolved candidates.
        pool = list(result.population[np.argsort(result.population_energies)[:8]])+seeds
        costs = g.energies(pool); chosen = []; chosen_keys = set()
        for i in np.argsort(costs):
            u = np.asarray(pool[i]); key = round(float(u[0]), 2)
            if key not in chosen_keys:
                chosen.append(u); chosen_keys.add(key)
            if len(chosen)==12: break
        rows = []
        for i, start in enumerate(chosen):
            fit = least_squares(lambda x: g.evaluate_local(x)[0], start/SCALE,
                          jac=lambda x: g.evaluate_local(x)[1], bounds=(LO/SCALE, HI/SCALE),
                          max_nfev=args.local_nfev, ftol=1e-11, xtol=1e-11, gtol=1e-10)
            residual, jac = g.evaluate_local(fit.x)
            row = dict(start=start.tolist(), parameters=(fit.x*SCALE).tolist(), success=bool(fit.success),
                       nfev=int(fit.nfev), njev=int(fit.njev), message=fit.message,
                       RMSE=float(np.sqrt(np.mean(residual**2))), max_abs=float(np.max(abs(residual))),
                       scaled_Jacobian_singular_values=np.linalg.svd(jac, compute_uv=False).tolist())
            rows.append(row); save(out/'local_candidates.json', rows)
            notify('local_fit', candidate=i+1, total=len(chosen), RMSE=row['RMSE'], success=row['success'])
        rows.sort(key=lambda r:r['RMSE']); save(out/'local_candidates.json', rows)
        best = rows[0]; pred = g.b.host(g.predict(np.array(best['parameters'])[None])[0])
        obs = g.b.host(g.b.observed)
        np.savez_compressed(out/'joint_spectra.npz', wavelength_nm=g.b.axis, observed=obs, predicted=pred, residual=pred-obs)
        summary = dict(stage='completed', best=best, rows=len(rows), setup_and_qualification_seconds=setup,
                       compute_seconds=time.perf_counter()-started, total_seconds=time.perf_counter()-begin,
                       forward_candidates=g.forward_candidates, spatial_forward_calls=0,
                       observation_shape=list(obs.shape), wavelength_range_nm=[200,600],
                       conclusions_limit='No noise; approximate inverse mismatch; finite-budget search NOT uniqueness or experimental precision')
        save(out/'summary.json', summary); notify('completed', RMSE=best['RMSE'])
    except Exception as exc:
        notify('failed', exception_type=type(exc).__name__, error=str(exc))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--instrument',type=Path)
    parser.add_argument('--observations', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--generations', type=int, default=40)
    parser.add_argument('--local-nfev', type=int, default=100)
    parser.add_argument('--seed', type=int, default=20261011)
    main(parser.parse_args())
