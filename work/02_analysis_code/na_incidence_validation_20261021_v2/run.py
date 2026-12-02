"""One-hour checkpointed independent NA experiment; no existing system imports mutated."""
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys
import time
import traceback
import numpy as np
import cupy as cp
from angular_model import AngularModel, directions, read_instrument
from prepare_instrument import prepare
from inverse import fit_gap

HERE = Path(__file__).resolve().parent
OUT = HERE/'output'


def save(name, value):
    path = OUT/name
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)


def smoke(config, instrument, films):
    small = dict(instrument)
    # CPU oracle uses full strict grid, not a coarsened wavelength surrogate.
    cpu = AngularModel(config, small, films, .005, .1, 4, np)
    gpu = AngularModel(config, small, films, .005, .1, 4, cp)
    a = cpu.predict([100.1, 100.3]); b = gpu.host(gpu.predict([100.1, 100.3]))
    assert np.all(np.isfinite(a)) and np.all(np.isfinite(b))
    closure = float(np.max(abs(a-b)))
    zero = AngularModel(config, instrument, films, 0, 0, 4, cp)
    sp = float(cp.max(abs(zero.raw([100.1], 's')-zero.raw([100.1], 'p'))).item())
    # Independently replay p-polarized finite return series against frozen exact rt.
    eq = zero.eq
    r0, rb, td, tu, rw, cosine = eq['cavity_terms'](zero.w, films, gap_angle_deg=0.)
    phase = cp.exp(4j*cp.pi*100100*zero.w**-1)
    direct = r0.copy()
    for j in range(config['returns']):
        direct += td*tu*rw*phase*(rb*rw*phase)**j
    finite = zero.raw([100.1], 'p')[0]
    path = float(cp.max(abs(finite-abs(direct)**2)).item())
    vectors, weights = directions(.1, .1, 0, 8, 16)
    direction = float(np.max(abs(np.linalg.norm(vectors, axis=1)-1)))
    weight_error = float(abs(weights.sum()-1))
    # Full strict instrument: GPU vs original CPU convolution/reference ratio.
    from prepare_instrument import FROZEN
    sys.path.insert(0, str(FROZEN/'work/02_analysis_code/gpu_acc/v16_optimizer'))
    from eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend
    meta = json.loads((HERE/'data/instrument.json').read_text())
    original = Eq99xNumpyStrictSpectrometerBackend(instrument['axis_nm']/1000,
        meta['original_config'], (instrument['axis_nm'][0]-instrument['internal_nm'][0])).model
    raw = .3+.1*np.sin(instrument['internal_nm']*.2)
    expected = original.exposure_ratio*original._convolve_and_sample(original.electron_weight*raw)/original.reference_sampled
    actual = gpu.host(gpu.instrument['exposure_ratio']*gpu.apply(cp.asarray(raw))/gpu.reference)
    detector = float(np.max(abs(actual-expected)))
    report = dict(cpu_gpu_full_grid_max=closure, normal_sp_max=sp, finite_path_max=path,
        unit_direction_max=direction, weight_sum_error=weight_error, detector_original_max=detector,
        passed=max(closure, sp, path, detector)<config['closure_tolerance'] and direction<1e-12 and weight_error<1e-12)
    save('smoke.json', report)
    if not report['passed']:
        raise RuntimeError('CPU/GPU/finite-path/response closure failed')
    del cpu, gpu, zero
    cp.get_default_memory_pool().free_all_blocks()


def main():
    OUT.mkdir(exist_ok=False)
    started = time.monotonic()
    config = json.loads((HERE/'config.json').read_text())
    truth = json.loads((HERE/'generator_truth.json').read_text())
    environment = dict(python=sys.version, platform=platform.platform(),
        packages={x: importlib.metadata.version(x) for x in ['numpy', 'scipy', 'cupy-cuda12x']},
        device=cp.cuda.runtime.getDeviceProperties(0)['name'].decode(),
        source_hashes={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in HERE.rglob('*') if p.is_file() and p.suffix in ['.py', '.json', '.sh']},
        scope=config['scope'])
    save('environment.json', environment)
    prepare()
    instrument = read_instrument()
    smoke(config, instrument, truth['films_nm'])
    print('SMOKE_PASSED', flush=True)
    spectra, rows, accepted = {}, [], {}
    baseline = None
    with (OUT/'forward.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['na', 'chief_deg', 'radial_order', 'phi_order',
            'convergence_max', 'converged', 'max_vs_zero', 'rms_vs_zero', 'seconds'])
        writer.writeheader()
        for na in config['na_values']:
            for chief in config['chief_angles_deg']:
                if time.monotonic()-started > config['runtime_limit_seconds']-240:
                    save('budget_stop.json', dict(stage='forward', elapsed=time.monotonic()-started))
                    return
                timer = time.monotonic(); previous = None; converged = na == 0; delta = 0.
                orders = [4] if na == 0 else config['angular_radial_orders']
                for order in orders:
                    model = AngularModel(config, instrument, truth['films_nm'], na, chief, order, cp)
                    observed = model.host(model.predict([truth['gap_um']]))[0]
                    if previous is not None:
                        delta = float(np.max(abs(observed-previous)))
                        converged = delta < config['spectral_tolerance']
                    del model
                    cp.get_default_memory_pool().free_all_blocks()
                    if converged:
                        break
                    previous = observed
                # Separate azimuth refinement, otherwise radial convergence alone is insufficient.
                phi_delta = 0.
                if na > 0 and converged:
                    refined = dict(config, azimuth_order=2*config['azimuth_order'])
                    model = AngularModel(refined, instrument, truth['films_nm'], na, chief, order, cp)
                    final = model.host(model.predict([truth['gap_um']]))[0]
                    phi_delta = float(np.max(abs(final-observed)))
                    converged = phi_delta < config['spectral_tolerance']
                    del model
                    cp.get_default_memory_pool().free_all_blocks()
                    observed = final
                if baseline is None:
                    assert na == 0 and chief == 0
                    baseline = observed.copy()
                key = f'na{na:g}_chief{chief:g}'
                spectra[key] = observed
                accepted[(na, chief)] = (order, converged)
                row = dict(na=na, chief_deg=chief, radial_order=order,
                    phi_order=32 if na else 1, convergence_max=max(delta, phi_delta), converged=converged,
                    max_vs_zero=float(np.max(abs(observed-baseline))),
                    rms_vs_zero=float(np.sqrt(np.mean((observed-baseline)**2))), seconds=time.monotonic()-timer)
                rows.append(row); writer.writerow(row); stream.flush()
                np.savez_compressed(OUT/(key+'.npz'), wavelength_nm=instrument['axis_nm'], ratio=observed,
                    na=na, chief_deg=chief, radial_order=order, convergence_max=max(delta, phi_delta))
                print('FORWARD', json.dumps(row), flush=True)
    save('forward_summary.json', rows)
    save('forward_complete.json', dict(cases=len(rows), converged=sum(r['converged'] for r in rows)))
    fits = []
    # Film inputs are calibrated constants for this explicitly known-film diagnostic.
    # The inverse routine receives no truth gap or generator record.
    for na in config['fit_na_values']:
        for chief in config['fit_chief_angles_deg']:
            order, passed = accepted[(na, chief)]
            if not passed:
                continue
            observed = spectra[f'na{na:g}_chief{chief:g}']
            for mode in ['single_angle', 'matched']:
                if time.monotonic()-started > config['runtime_limit_seconds']-150:
                    save('budget_stop.json', dict(stage='inverse', fits=len(fits), elapsed=time.monotonic()-started))
                    save('fits_partial.json', fits)
                    return
                # For NA0 these are identical models but independent deterministic populations.
                fit_config = dict(config, azimuth_order=32)
                model = AngularModel(fit_config, instrument, truth['films_nm'],
                    0 if mode == 'single_angle' else na, chief, order, cp, cache=True)
                result = fit_gap(model, observed, config, config['fit_seed']+len(fits))
                result.update(na=na, chief_deg=chief, model=mode,
                    gap_error_nm=(result['gap_um']-truth['gap_um'])*1000,
                    unknowns=['gap_um'], known_films_nm=truth['films_nm'], noiseless=True)
                fits.append(result)
                save(f'fit_{len(fits):02}.json', result)
                print('FIT', json.dumps(result), flush=True)
                del model
                cp.get_default_memory_pool().free_all_blocks()
    save('fits.json', fits)
    save('complete.json', dict(forward_cases=len(rows), fits=len(fits), elapsed=time.monotonic()-started,
        full_system_pass=False, unknown_film_pass=False, scope=config['scope']))


if __name__ == '__main__':
    try:
        main()
    except BaseException as error:
        OUT.mkdir(exist_ok=True)
        name = 'failure_'+str(time.time_ns())+'.json'
        save(name, dict(type=type(error).__name__, error=str(error), traceback=traceback.format_exc()))
        raise
