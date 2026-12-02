"""Missing full-band controls, frozen nominal materials; no inverse initializers.

Historical fullgrid is read-only. Every variant has a separate exact-input cache.
All physical evaluation runs on a Slurm GPU, never the login node.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import subprocess
import sys
import time
import numpy as np

OLD = Path('/data/run01/scxl838/system_realism_stage01_20261017_v2')
FULL = Path('/data/run01/scxl838/system_realism_stage0_fullgrid_20261017_v1/output')
SNAPSHOT = OLD / 'frozen_snapshot'
for name in ['multi_roi_gpu_20261010', 'multi_roi_stage3_stable_sampling_20261012']:
    sys.path.insert(0, str(SNAPSHOT / 'work/02_analysis_code' / name))
CASES = {
    'interior_A': [100.24, .0013, -.0009, 23, 17, 47, 33],
    'zero_tilt': [101.16, 0, 0, 26, 13, 44, 36],
    'large_tilt': [100.37, .0045, -.0043, 34, 6, 46, 32],
    'upper_edge': [104.94, .0037, -.0031, 39.8, 1.2, 49.8, 30.2],
    'interior_B': [99.87, -.002, .003, 37, 4, 32, 48],
    'lower_edge': [95.06, -.0035, .0027, 20.2, 19.8, 30.2, 49.8],
}
VARIANTS = {
    'pupil': dict(pupil_radial=1024, pupil_azimuthal=4096),
    'roi': dict(roi_radial=192, roi_azimuthal=768),
    'window': dict(grid=4608, window_mm=2.4),
    'returns': dict(audit_returns=16),
    'instrument': {},
}
TASKS = [c + ':' + v for c in CASES for v in VARIANTS if (c, v) not in [('interior_A', 'pupil'), ('interior_A', 'roi')]]
THRESHOLD = 2e-5


def save(path, obj):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj, indent=2, allow_nan=False), encoding='utf-8')
    temp.replace(path)


def compare(a, b, axis):
    delta = np.abs(a - b)
    idx = np.unravel_index(delta.argmax(), delta.shape)
    return dict(max_abs=float(delta.max()), worst_roi=int(idx[0]),
                worst_wavelength_nm=float(axis[idx[1]]), passed=bool(delta.max() <= THRESHOLD))


def backend(config):
    from stable_backend import StableSpatialBackend

    class ReturnBackend(StableSpatialBackend):
        def node(self, wavelength_nm, u, normalized=True):
            # Reclaim unreachable prior-node fields, not any live numerical input.
            import gc
            gc.collect()
            self.xp.get_default_memory_pool().free_all_blocks()
            return super().node(wavelength_nm, u, normalized)

        def normalization_factors(self, w):
            xp = self.xp
            s = self.elementary_scales(w)
            n = self.p.get('audit_returns', 12)
            a = xp.empty((len(w), n + 1), dtype=xp.complex128)
            a[:, 0] = s['r0']
            a[:, 1:] = (s['td'] * s['tu'] * s['rw'])[:, None] * (s['rb'] * s['rw'])[:, None] ** xp.arange(n)
            return a[:, :, None] * a[:, None, :].conj()

        def paths_for_node(self, c, normalized=True):
            if normalized:
                s = self.elementary_scales(self.xp.asarray([c.w]))
                c.J = c.J / s['rw'][0]
                for name in ('r0', 'rb', 'td', 'tu'):
                    for pol in ('p', 's'):
                        c.boundary[name][pol] = c.boundary[name][pol] / s[name][0]
            return c.paths(returns=self.p.get('audit_returns', 12))

    b = ReturnBackend(config)
    # Preserve every coefficient/target and eps; batch ONLY independent transforms.
    # v1 failed in cuFINUFFT setpts after node 1; resource cause not assumed proven.
    original = b.eq.gram_many.__globals__['finufft']
    b.transform_batch_closure = None
    class BoundedTransforms:
        def __getattr__(self, name):
            return getattr(original, name)
        def nufft2d3(self, x, y, data, s, t, **kwargs):
            if b.transform_batch_closure is None:
                xp = b.xp
                ii = xp.linspace(0, len(x) - 1, 45).astype(xp.int64)
                jj = xp.linspace(0, len(s) - 1, 31).astype(xp.int64)
                xx, yy = xp.ascontiguousarray(x[ii]), xp.ascontiguousarray(y[ii])
                ss, tt = xp.ascontiguousarray(s[jj]), xp.ascontiguousarray(t[jj])
                coeff = xp.ascontiguousarray(data[:3, ii])
                direct = coeff @ xp.exp(1j * kwargs['isign'] * (xx[:, None] * ss + yy[:, None] * tt))
                unsplit = original.nufft2d3(xx, yy, coeff, ss, tt, **kwargs)
                split = xp.concatenate([original.nufft2d3(xx, yy, coeff[i:i + 2], ss, tt, **kwargs) for i in range(0, 3, 2)])
                scale = max(float(xp.max(xp.abs(direct))), 1.)
                b.transform_batch_closure = dict(
                    direct_relative=float(xp.max(xp.abs(split - direct))) / scale,
                    batching_relative=float(xp.max(xp.abs(split - unsplit))) / scale)
                print(json.dumps(dict(transform_batch_closure=b.transform_batch_closure)), flush=True)
                assert max(b.transform_batch_closure.values()) <= 1e-9
            result = b.xp.empty((len(data), len(s)), dtype=b.xp.complex128)
            for first in range(0, len(data), 2):
                b.xp.get_default_memory_pool().free_all_blocks()
                result[first:first + 2] = original.nufft2d3(
                    x, y, data[first:first + 2], s, t, **kwargs)
                b.synchronize()
            return result
    b.eq.gram_many.__globals__['finufft'] = BoundedTransforms()
    from streaming import install
    install(b)
    print(json.dumps(dict(streaming_closure=b.streaming_closure)), flush=True)
    return b


def instrument(b, u, step):
    xp = b.xp
    config = copy.deepcopy(b.model.generator_config)
    config['INTERNAL_WAVELENGTH_STEP_NM'] = step
    model = b.web.Eq99xNumpyStrictSpectrometerBackend(b.axis / 1000, config, b.model.internal_margin_nm).model
    grid = xp.asarray(model.internal_nm, dtype=xp.float64)
    signal = xp.empty((5, len(grid)), dtype=xp.float64)
    for first in range(0, len(grid), 2048):
        signal[:, first:first + 2048] = b.raw_at(grid[first:first + 2048], u).T
    filtered = b.filter(signal * xp.asarray(model.electron_weight),
                        sigma=model.ils_sigma_nm / model.internal_step_nm,
                        axis=-1, mode='nearest', truncate=model.ils_truncate_sigma)
    left = np.clip(np.searchsorted(model.internal_nm, b.axis, side='left'), 1, len(model.internal_nm) - 1) - 1
    alpha = xp.asarray((b.axis - model.internal_nm[left]) / (model.internal_nm[left + 1] - model.internal_nm[left]))
    left = xp.asarray(left)
    return b.host(model.exposure_ratio * (filtered[:, left] + alpha * (filtered[:, left + 1] - filtered[:, left])) / xp.asarray(model.reference_sampled))


def worker(task, out):
    from source_bridge import verify_sources, availability
    verify_sources()
    runtime = availability()
    assert runtime['available'], runtime
    case, variant = task.split(':')
    key = task.replace(':', '_')
    config = json.loads((SNAPSHOT / 'work/02_analysis_code/multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json').read_text())['configuration']
    config.update(dict(zip(['gap_um', 'beta_x_deg', 'beta_y_deg', 'hsq_nm', 'pss_nm', 'soc_nm', 'tio2_nm'], CASES[case])))
    b = backend(config)
    b.p.update(grid=3072, pupil_radial=512, pupil_azimuthal=2048, roi_radial=96, roi_azimuthal=384)
    u = CASES[case][:3]
    start = time.perf_counter()
    with np.load(FULL / f'{case}_3072.npz', allow_pickle=False) as z:
        axis, baseline = z['wavelength_nm'].copy(), z['spectra'].copy()
    assert np.array_equal(axis, b.axis) and baseline.shape == (5, 20001) and np.isfinite(baseline).all()
    arrays = dict(wavelength_nm=axis, baseline=baseline)
    details = {}
    if variant == 'instrument':
        digest = hashlib.sha256(json.dumps(b.configuration(u), sort_keys=True).encode()).hexdigest()
        cache = FULL / f'checkpoints_{case}_3072' / digest
        assert all((cache / f'node_{i:04d}.npz').is_file() for i in range(len(b.knots_host))), 'Missing read-only cache'
        # No checkpoint_directory is assigned: do not write to historical output.
        from stable_backend import NotAKnotSpline
        grams = []
        for i, w in enumerate(b.knots_host):
            with np.load(cache / f'node_{i:04d}.npz', allow_pickle=False) as z:
                assert np.array_equal(z['parameters'], u) and float(z['wavelength_nm']) == float(w)
                assert z['gram'].shape == (5, 13, 13) and np.isfinite(z['gram']).all()
                grams.append(b.xp.asarray(z['gram']))
        b.geometry_spline = NotAKnotSpline(b.xp, b.knots, b.xp.stack(grams))
        replay = instrument(b, u, .002)
        details['replay_max_abs'] = float(np.abs(replay - baseline).max())
        assert details['replay_max_abs'] <= 1e-9
        previous = baseline
        rows = []
        for step in [.001, .0005, .00025]:
            current = instrument(b, u, step)
            assert current.shape == (5, 20001) and np.isfinite(current).all()
            rows.append(dict(step_nm=step, **compare(current, previous, axis)))
            arrays['step_' + str(step).replace('.', '_')] = current
            previous = current
            save(out / (key + '.progress.json'), dict(task=task, rows=rows))
        details.update(rows=rows, cumulative=compare(previous, baseline, axis))
        check = details['cumulative']
        passed = check['passed'] and all(r['passed'] for r in rows)
    else:
        b.p.update(VARIANTS[variant])
        b.p['audit_version'] = 'nominal_qualification_20261019_v5'
        b.factors_dense = b.normalization_factors(b.w)
        b.factors_nodes = b.normalization_factors(b.knots)
        assert np.sqrt(2) * max(b.knots_host) * 1e-9 / (2 * b.p['window_mm'] * 1e-3 / b.p['grid']) < 1
        save(out / (key + '.inputs.json'), dict(task=task, configuration=b.configuration(u)))
        b.checkpoint_directory = out / ('checkpoints_' + key)
        def progress(i, n, w):
            save(out / (key + '.progress.json'), dict(task=task, node=int(i), total=int(n), wavelength_nm=float(w)))
        prediction = b.host(b.predict_device(u, progress))
        assert prediction.shape == (5, 20001) and np.isfinite(prediction).all()
        arrays['variant'] = prediction
        check = compare(prediction, baseline, axis)
        holdouts = []
        for w in np.linspace(200.137, 599.731, 17):
            wave = b.xp.asarray([w])
            direct = b.eq.reconstruct_current(b.node(w, u)[None] * b.normalization_factors(wave)[:, None], wave, b.p)[0]
            holdouts.append(float(np.abs(b.host(direct - b.raw_at([w], u)[0])).max()))
        details['spectral_holdouts'] = holdouts
        passed = check['passed'] and max(holdouts) <= THRESHOLD
        if variant == 'returns':
            # Explicit raw-vs-normalized 17-path semantic closure, separate from truncation.
            closures = []
            for w in [200., 400., 600.]:
                wave = b.xp.asarray([w])
                raw = b.eq.reconstruct_current(b.node(w, u, normalized=False)[None], wave, b.p)
                normalized = b.eq.reconstruct_current(b.node(w, u)[None] * b.normalization_factors(wave)[:, None], wave, b.p)
                closures.append(float(np.abs(b.host(raw - normalized)).max()))
            details['raw_normalized_closure'] = closures
            passed = passed and max(closures) <= 1e-9
    temp = out / (key + '.npz.tmp')
    with temp.open('wb') as f:
        np.savez_compressed(f, **arrays)
    temp.replace(out / (key + '.npz'))
    details['transform_batch_closure'] = b.transform_batch_closure
    details['streaming_closure'] = b.streaming_closure
    save(out / (key + '.json'), dict(task=task, configuration=b.configuration(u), runtime=runtime,
         seconds=time.perf_counter() - start, check=check, details=details, passed=bool(passed),
         threshold=THRESHOLD, materials='original nominal settings; material upgrade waived by user',
         stage0_release=False, limits='Six fixed nominal cases only; no real-material or apparatus qualification.'))


def summary(out):
    done = [t for t in TASKS if (out / (t.replace(':', '_') + '.json')).exists()]
    failed = [t for t in done if not json.loads((out / (t.replace(':', '_') + '.json')).read_text())['passed']]
    save(out / 'continuation.json', dict(done=done, pending=[t for t in TASKS if t not in done], failed=failed,
         numerical_checks_complete=len(done) == len(TASKS) and not failed, stage0_pass=False,
         limits='Local full-NPZ/cache verification and explicit scope review required before release.'))
    return failed


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + 3100
    if summary(out):
        raise RuntimeError('Preserved scientific failure; investigate before continuation')
    for task in TASKS:
        key = task.replace(':', '_')
        if (out / (key + '.json')).exists():
            continue
        if time.monotonic() >= deadline:
            break
        with (out / (key + '.stdout.log')).open('a') as log, (out / (key + '.stderr.log')).open('a') as err:
            try:
                r = subprocess.run([sys.executable, __file__, '--worker', task, '--output', str(out)],
                                   stdout=log, stderr=err, timeout=max(1, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                save(out / 'chunk_timeout.json', dict(task=task))
                break
        if r.returncode:
            save(out / (key + '.failure.json'), dict(task=task, returncode=r.returncode))
            raise RuntimeError('Execution failure preserved; fix in a new version')
        if summary(out):
            break
    summary(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--worker', choices=TASKS)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if args.worker:
        worker(args.worker, args.output)
    else:
        main(args.output)
