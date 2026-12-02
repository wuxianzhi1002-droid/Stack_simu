"""Read back collected job 277248 arrays; do not rerun a forward model."""
import datetime
import hashlib
import json
from pathlib import Path
import numpy as np
from preflight import ROOT, OUT

if __name__ == '__main__':
    old = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v3_scvk030'
    folder = old / 'smoke_job_277248/output/job_277248'
    cpu = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/cpu_smoke_01/reference.npz'
    report = json.loads((folder / 'smoke.json').read_text())
    device = json.loads((folder / 'device.json').read_text())
    records = {}
    with np.load(cpu, allow_pickle=False) as reference, np.load(folder / 'GPU_reference.npz', allow_pickle=False) as actual:
        if set(actual.files) != set(reference.files):
            raise ValueError('CPU/GPU array schema mismatch')
        for key in actual.files:
            a, b = actual[key], reference[key]
            if a.shape != b.shape or a.dtype != b.dtype or not np.isfinite(a).all() or not np.isfinite(b).all():
                raise ValueError('Array shape/dtype/finiteness failed: ' + key)
            records[key] = {'shape': list(a.shape), 'dtype': str(a.dtype),
                            'max_abs_difference': float(np.max(np.abs(a - b)))}
        if np.any(actual['reference'] <= 0):
            raise ValueError('Nonpositive reference power')
        ratio_error = float(np.max(np.abs(actual['ratio'] - reference['ratio'])))
        gram_error = float(np.max(np.abs(actual['gram'] / actual['reference'][:, None, None]
                                         - reference['gram'] / reference['reference'][:, None, None])))
        ratio_closure = float(np.max(np.abs(actual['ratio'] - actual['sample'] / actual['reference'])))
    checks = {'arrays_pass': True, 'ratio_error': ratio_error, 'normalized_gram_error': gram_error,
              'reported_ratio_matches_readback': ratio_error == report['CPU_GPU_ratio_max_abs'],
              'reported_gram_matches_readback': gram_error == report['CPU_GPU_normalized_Gram_max_abs'],
              'power_ratio_closure': ratio_closure, 'detector_unit_closure': report['detector_unit_closure'],
              'single_visible_GPU': device['visible_devices'] == 1 and device['passed'],
              'pass': max(ratio_error, gram_error) < 1e-8 and ratio_closure < 1e-10
                      and report['detector_unit_closure'] < 1e-9 and device['visible_devices'] == 1,
              'arrays': records, 'CPU_reference_sha256': hashlib.sha256(cpu.read_bytes()).hexdigest(),
              'GPU_reference_sha256': hashlib.sha256((folder / 'GPU_reference.npz').read_bytes()).hexdigest(),
              'fullband_pass_not_inferred': True, 'new_account_qualification_not_inferred': True,
              'job_id': '277248', 'queue_seconds': 2350, 'runtime_seconds': 142,
              'timing_source': 'sacct Submit=13:57:01 Start=14:36:11 End=14:38:33 on 2026-10-20 +08:00'}
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    target = OUT / ('previous_smoke_readback_' + stamp + '.json')
    with target.open('x', encoding='utf-8') as stream:
        json.dump(checks, stream, indent=2, allow_nan=False)
    print(json.dumps(checks), flush=True)
    if not checks['pass']:
        raise SystemExit('Previous smoke readback failed')
