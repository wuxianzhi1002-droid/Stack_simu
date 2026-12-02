"""Four fixed controls, known chief and NA, jointly unknown gap/four films."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import time
import traceback
import numpy as np
import cupy as cp
from angular_model import AngularModel, read_instrument
from joint_backend import JointModel
from fit_joint import fit, LOW, HIGH, SCALE, FD

HERE = Path(__file__).resolve().parent
OUT = HERE/'output'


def save(name, data):
    with (OUT/name).open('x', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)


def model(config, instrument, na, chief, xp):
    # Film argument is never used by raw_parameters; no generator films loaded.
    return JointModel(config, instrument, [], na, chief, 4, xp)


def main():
    OUT.mkdir(exist_ok=False)
    start = time.monotonic()
    config = json.loads((HERE/'config.json').read_text())
    instrument = read_instrument()
    save('environment.json', dict(python=sys.version, packages={name: importlib.metadata.version(name)
        for name in ['numpy', 'scipy', 'cupy-cuda12x']},
        hashes={str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in HERE.rglob('*') if p.is_file() and p.suffix in ['.py', '.json', '.sh']},
        unknowns=['gap_um', 'hsq_nm', 'pss_nm', 'soc_nm', 'tio2_nm'],
        bounds=[LOW.tolist(), HIGH.tolist()], source_observations='immutable v2 scan; no truth input'))
    # Non-generation point, full strict spectral axis CPU/GPU population and Jacobian oracle.
    diagnostic = (LOW+HIGH)/2 + np.array([.017, -1.1, .7, -.9, 1.3])
    cpu = model(config, instrument, 0, .1, np)
    gpu = model(config, instrument, 0, .1, cp)
    batch = np.repeat(diagnostic[None], 11, axis=0)
    for j in range(5):
        batch[1+2*j, j] += FD[j]; batch[2+2*j, j] -= FD[j]
    a = cpu.predict_parameters(batch); b = gpu.host(gpu.predict_parameters(batch))
    ja = np.stack([(a[1+2*j]-a[2+2*j])/(2*FD[j]) for j in range(5)], axis=-1)
    jb = np.stack([(b[1+2*j]-b[2+2*j])/(2*FD[j]) for j in range(5)], axis=-1)
    relative_jac = float(np.linalg.norm(ja-jb)/np.linalg.norm(ja))
    oracle = AngularModel(config, instrument, diagnostic[1:], 0, .1, 4, cp)
    reduction = float(np.max(abs(b[0]-oracle.host(oracle.predict([diagnostic[0]]))[0])))
    report = dict(population_max=float(np.max(abs(a-b))), jacobian_relative=relative_jac,
        fixed_film_reduction_max=reduction,
        passed=float(np.max(abs(a-b)))<1e-9 and relative_jac<1e-6 and reduction<1e-9)
    # Quadrature compression only permitted after full-grid validation at independent bound points.
    quad = []
    for fraction in [.13, .53, .89]:
        p = LOW+fraction*(HIGH-LOW)
        low = model(config, instrument, .005, .1, cp)
        finer = dict(config, azimuth_order=16)
        high = JointModel(finer, instrument, [], .005, .1, 8, cp)
        error = float(cp.max(abs(low.predict_parameters([p])-high.predict_parameters([p]))).item())
        quad.append(error)
        del low, high; cp.get_default_memory_pool().free_all_blocks()
    report['angular_bound_point_max'] = max(quad)
    report['passed'] = report['passed'] and max(quad)<config['spectral_tolerance']
    save('qualification.json', report)
    if not report['passed']:
        raise RuntimeError('Joint backend/FD/quadrature qualification failed')
    print('QUALIFICATION', json.dumps(report), flush=True)
    del cpu, gpu, oracle
    cp.get_default_memory_pool().free_all_blocks()
    results = []
    for na, chief in [(0., 0.), (.005, 0.), (0., .1), (.005, .1)]:
        with np.load(HERE/f'data/na{na:g}_chief{chief:g}.npz', allow_pickle=False) as data:
            observed = data['ratio'].copy()
        for kind in ['single_angle', 'matched']:
            if time.monotonic()-start > 2400:
                save('budget_stop.json', dict(completed=len(results), elapsed=time.monotonic()-start))
                return
            current = model(config, instrument, 0 if kind=='single_angle' else na, chief, cp)
            outcome = fit(current, observed, 2026102100+len(results))
            outcome.update(na=na, chief_deg=chief, model=kind)
            results.append(outcome)
            save(f'fit_{len(results):02}.json', outcome)
            np.savez_compressed(OUT/f'residual_{len(results):02}.npz', wavelength_nm=instrument['axis_nm'],
                observed=observed, predicted=current.host(current.predict_parameters([outcome['best']['parameters']]))[0])
            print('FIT', json.dumps(outcome), flush=True)
            del current; cp.get_default_memory_pool().free_all_blocks()
    save('complete.json', dict(fits=len(results), elapsed=time.monotonic()-start,
        scope='uniform parallel sample, ideal collection, known chief and NA, no noise',
        experimental_accuracy_pass=False, uniqueness_certified=False))


if __name__ == '__main__':
    try:
        main()
    except BaseException as error:
        OUT.mkdir(exist_ok=True)
        save('failure_'+str(time.time_ns())+'.json', dict(error=str(error), traceback=traceback.format_exc()))
        raise
