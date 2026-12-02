"""Explicitly unqualified high-tilt known-film TMM-only inverse exploration.

This runner is isolated per web job. It never changes the pinned spatial
inverse bounds or invokes the full spatial forward model.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.optimize import least_squares

GPU_CODE = Path('/vast/scxl838/multi_roi_gpu_20261010_v01/work/02_analysis_code/multi_roi_gpu_20261010')
sys.path.insert(0, str(GPU_CODE))
from backend import SpatialBackend
from source_bridge import availability, verify_sources, gpu_source_hashes

LO = np.array([95.0, -0.2, -0.2])
HI = np.array([105.0, 0.2, 0.2])
SCALE = np.array([0.1, 0.05, 0.05])


def execute(config, observations, output, qualification):
    gate = json.loads(Path(qualification).read_text())
    if not (gate.get('inverse_qualified') and gate['sources'] == verify_sources()
            and gate['gpu_sources'] == gpu_source_hashes()
            and gate['runtime'] == availability()):
        raise RuntimeError('Pinned inverse core/runtime mismatch')

    out = Path(output)
    if out.exists():
        raise ValueError('Choose fresh output; preserve original results')
    out.mkdir(parents=True)
    began = time.perf_counter()

    def notify(stage, *values):
        row = dict(stage=stage, values=list(values), elapsed_seconds=time.perf_counter()-began)
        (out/'progress.json').write_text(json.dumps(row), encoding='utf-8')
        print(json.dumps(row), flush=True)

    try:
        notify('initializing')
        p = dict(config, gap_um=100.0, beta_x_deg=0.0, beta_y_deg=0.0)
        b = SpatialBackend(p)
        with np.load(observations, allow_pickle=False) as a:
            if not np.array_equal(a['wavelength_nm'], b.axis):
                raise ValueError('Wavelength mismatch; no automatic resampling')
            b.set_observations(a['spectra'])

        # Only the analytic TMM proxy is permitted. The helper below is used
        # for bounds checks by the proxy's batched initializer, so widen only
        # this job-local instance; the shared inverse module remains untouched.
        def high_tilt_configuration(u):
            u = np.asarray(u, dtype=np.float64)
            if u.shape != (3,) or not np.all(np.isfinite(u)) or np.any(u < LO) or np.any(u > HI):
                raise ValueError('TMM exploration point outside [95,105] um and +/-0.2 deg bounds')
            return {**b.p, 'gap_um': float(u[0]), 'beta_x_deg': float(u[1]), 'beta_y_deg': float(u[2])}

        b.configuration = high_tilt_configuration

        def forbidden(*args, **kwargs):
            raise RuntimeError('High-tilt exploration MUST remain TMM-only')
        b.node = forbidden
        b.predict_device = forbidden

        # One CPU/GPU callback point checks arithmetic wiring only, not full
        # configuration accuracy or convergence.
        cpu = SpatialBackend(p, backend='numpy-diagnostic')
        smoke = np.array([100.13, 0.17, -0.16])
        diff = float(np.max(np.abs(b.host(b.proxy_device(smoke))-cpu.proxy_device(smoke))))
        if diff > 1e-9:
            raise RuntimeError('High-tilt TMM CPU/GPU callback smoke failed: '+str(diff))
        del cpu
        b.synchronize()
        setup_seconds = time.perf_counter()-began
        fit_started = time.perf_counter()

        grid = np.linspace(95.0, 105.0, 501)
        profile = np.empty(len(grid), dtype=np.float64)
        for i in range(0, len(grid), 8):
            candidates = np.column_stack((grid[i:i+8], np.zeros(min(8, len(grid)-i)),
                                          np.zeros(min(8, len(grid)-i))))
            pred = b.proxy_batch_device(candidates)
            profile[i:i+len(candidates)] = b.host(b.xp.mean((pred-b.observed[None])**2, axis=(1, 2)))
            if i % 80 == 0:
                notify('L_profile', min(i+len(candidates), len(grid)), len(grid))

        minima = [i for i in range(1, len(grid)-1)
                  if profile[i] <= profile[i-1] and profile[i] <= profile[i+1]]
        minima = sorted(minima, key=lambda i: profile[i])[:3]
        if not minima:
            minima = [int(np.argmin(profile))]
        angle_seeds = list(itertools.product([-0.18, 0.0, 0.18], repeat=2))
        angle_seeds += list(itertools.product([-0.199, 0.199], repeat=2))
        starts = [[grid[i], bx, by] for i in minima[:2] for bx, by in angle_seeds]

        def residual_scaled(x):
            u = np.asarray(x)*SCALE
            return b.host((b.proxy_device(u)-b.observed).ravel())

        rows = []
        for i, start in enumerate(starts):
            fit = least_squares(residual_scaled, np.asarray(start)/SCALE,
                                bounds=(LO/SCALE, HI/SCALE), diff_step=1e-5,
                                max_nfev=65, ftol=1e-11, xtol=1e-11, gtol=1e-10)
            u = fit.x*SCALE
            rows.append(dict(start=list(map(float, start)), parameters=u.tolist(),
                             success=bool(fit.success), nfev=int(fit.nfev),
                             RMSE=float(np.sqrt(np.mean(residual_scaled(fit.x)**2)))))
            notify('high_tilt_local_fit', i+1, len(starts))

        rows.sort(key=lambda r: r['RMSE'])
        u = np.asarray(rows[0]['parameters'])
        predicted = b.proxy_device(u)
        residual = predicted-b.observed
        b.synchronize()
        elapsed = time.perf_counter()-fit_started
        validation = dict(status='unverified_high_tilt_tmm', configuration_qualified=False,
                          convergence_checks_performed=False, noise_model_included=False,
                          cpu_gpu_smoke_max_abs=diff,
                          description='高倾角TMM-only探索；单点CPU/GPU回调一致性通过，但空间模型偏差、收敛、噪声传播及唯一性均未认证')
        summary = dict(joint=dict(parameters=u.tolist(), RMSE=float(b.xp.sqrt(b.xp.mean(residual**2))),
                                  max_abs_R=float(b.xp.max(abs(residual))),
                                  optimizer_success=rows[0]['success'], nfev=rows[0]['nfev']),
                       elapsed_seconds=elapsed, setup_seconds=setup_seconds,
                       total_seconds=time.perf_counter()-began, validation=validation,
                       estimated_parameters=['L_um', 'beta_x_deg', 'beta_y_deg'],
                       profile_points=501, local_starts=len(starts), spatial_forward_calls=0,
                       bounds={'L_um':[95,105], 'beta_x_deg':[-0.2,0.2], 'beta_y_deg':[-0.2,0.2]},
                       scope='Known supplied films/instrument; TMM-only proxy; no noise, spatial convergence, global uniqueness, or experimental-accuracy certification')
        np.savez_compressed(out/'joint_spectra.npz', wavelength_nm=b.axis,
                            observed=b.host(b.observed), predicted=b.host(predicted), residual=b.host(residual))
        np.savez_compressed(out/'global_profile.npz', L_um=grid, proxy_MSE=profile)
        (out/'search.json').write_text(json.dumps(dict(rows=rows), indent=2), encoding='utf-8')
        manifest = dict(configuration=b.p, sources=verify_sources(), gpu_sources=gpu_source_hashes(),
                        runtime=availability(), runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                        observation_sha256=hashlib.sha256(Path(observations).read_bytes()).hexdigest(),
                        initialization='501-point L profile with beta fixed zero, then independent angle lattice starts; supplied geometry is not used as optimizer initialization',
                        precision='float64/complex128', validation=validation)
        (out/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        (out/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        notify('completed')
        return summary
    except Exception as exc:
        notify('failed', type(exc).__name__, str(exc))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ['config', 'observations', 'output', 'qualification']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--checkpoint-dir', type=Path)
    args = parser.parse_args()
    execute(json.loads(args.config.read_text()), args.observations, args.output, args.qualification)
