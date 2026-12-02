"""Independent GPU runner. Never writes into or resumes the active CPU output."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from source_bridge import ROOT, availability, verify_sources, gpu_source_hashes


def fingerprint(config):
    # Geometry unknowns are excluded; the complete physical/numeric setup stays bound.
    return hashlib.sha256(json.dumps({k:v for k,v in config.items() if k not in
        ('gap_um', 'beta_x_deg', 'beta_y_deg')}, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['inspect', 'simulate', 'invert'])
    parser.add_argument('--config', type=Path)
    parser.add_argument('--parameters', nargs=3, type=float, default=[100., 0., 0.])
    parser.add_argument('--observations', type=Path)
    parser.add_argument('--qualification', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--device', type=int, default=0)
    parser.add_argument('--checkpoint-dir',type=Path,help='Independent exact-input GPU checkpoint directory')
    args = parser.parse_args()
    sources = verify_sources(); status = availability()
    if args.command == 'inspect':
        print(json.dumps(dict(cuda=status, frozen_sources=sources), indent=2)); return
    if not status['available']: raise RuntimeError(status['reason'])
    from backend import SpatialBackend
    from inverse import search, refine, fit_proxy
    config = json.loads(args.config.read_text(encoding='utf-8')) if args.config else {}
    backend = SpatialBackend(config, device_id=args.device)
    if args.qualification is None: raise RuntimeError('First run validate_gpu.py qualify; production requires its gate')
    gate = json.loads(args.qualification.read_text(encoding='utf-8'))
    if not (gate.get('gpu_qualified') is True and gate.get('config_sha256') == fingerprint(backend.p)
            and gate.get('sources') == sources and gate.get('runtime') == status
            and gate.get('gpu_sources') == gpu_source_hashes()):
        raise RuntimeError('Missing/mismatched CPU-GPU numerical qualification; refusing production')
    if args.command == 'invert' and gate.get('inverse_qualified') is not True:
        raise RuntimeError('GPU inverse callback/optimizer smoke gate has not passed')
    output = args.output or ROOT/'work/04_results_and_datasets'/('multi_roi_gpu_'+time.strftime('%Y%m%dT%H%M%S'))
    if output.exists(): raise RuntimeError('Output already exists; select a fresh directory')
    output.mkdir(parents=True)
    if args.checkpoint_dir is not None:
        checkpoint_root=args.checkpoint_dir.resolve()
        cpu_root=(ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01').resolve()
        if checkpoint_root==cpu_root or cpu_root in checkpoint_root.parents:
            raise ValueError('Never write GPU checkpoints into active CPU results')
        checkpoint_root.mkdir(parents=True,exist_ok=True)
        lock=checkpoint_root/'contract.json'
        contract=dict(config_sha256=fingerprint(backend.p),sources=sources,runtime=status,gpu_sources=gpu_source_hashes())
        if lock.exists() and json.loads(lock.read_text())!=contract: raise ValueError('Checkpoint contract changed')
        if not lock.exists(): lock.write_text(json.dumps(contract,indent=2),encoding='utf-8')
        backend.checkpoint_directory=checkpoint_root
    began = time.perf_counter()
    def notify(label, *values):
        row = dict(stage=label, values=list(values), elapsed_seconds=time.perf_counter()-began)
        (output/'progress.json').write_text(json.dumps(row), encoding='utf-8')
        print(json.dumps(row), flush=True)
    manifest = dict(configuration=backend.p, sources=sources, runtime=status,gpu_sources=gpu_source_hashes(),
                    qualification=str(args.qualification), cpu_algorithm='501-point proxy grid + 14 starts + defect correction',
                    precision='float64/complex128', spatial_candidate_chunk=1, wavelength_block=2048)
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    pointers = backend.resident_pointers()
    try:
        if args.command == 'simulate':
            result = backend.predict_device(args.parameters, lambda a,b,c: notify('spatial_nodes',a,b,c))
            backend.synchronize()
            np.savez_compressed(output/'spectrum.npz', wavelength_nm=backend.axis, spectra=backend.host(result),
                                parameters=args.parameters)
            summary = dict(points_per_ROI=len(backend.axis), ROI_count=len(result))
        else:
            if args.observations is None: raise ValueError('Explicit observations NPZ required; no generated truth used in search')
            with np.load(args.observations, allow_pickle=False) as data:
                if not np.array_equal(data['wavelength_nm'], backend.axis): raise ValueError('Observed wavelength axis mismatch')
                backend.set_observations(data['spectra'])
            candidates, rows, grid, cost = search(backend, notify)
            np.savez_compressed(output/'global_profile.npz', L_um=grid, proxy_MSE=cost)
            (output/'search.json').write_text(json.dumps(dict(rows=rows,candidates=[c.tolist() for c in candidates]),indent=2))
            joint = refine(backend, candidates[0], 'joint', output, notify=notify)
            coarse = float(grid[np.argmin(cost)])
            start, _ = fit_proxy(backend, [coarse,0.,0.], coarse)
            fixed = refine(backend, start, 'fixed_coarse_L', output, coarse,3,notify)
            rivals = []
            for i, u in enumerate(candidates[1:3]):
                result = backend.predict_device(u, lambda a,b,c: notify('rival',a,b,c)); residual=result-backend.observed
                rivals.append(dict(parameters=u.tolist(), RMSE=float(backend.xp.sqrt(backend.xp.mean(residual**2)))))
                np.savez_compressed(output/f'rival_{i}.npz', wavelength_nm=backend.axis,
                                    predicted=backend.host(result),residual=backend.host(residual))
            summary = dict(joint=joint, fixed_coarse_L=fixed, competing_candidates=rivals,
                           oracle='Not performed: real observation runner has no truth input',
                           scope='Finite proxy candidate search; not global uniqueness or statistical precision')
        backend.synchronize(); summary.update(elapsed_seconds=time.perf_counter()-began,
                            resident_pointers_unchanged=pointers == backend.resident_pointers())
        verify_sources()
        (output/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        notify('completed')
    except Exception as exc:
        notify('failed', type(exc).__name__, str(exc)); raise


if __name__ == '__main__': main()
