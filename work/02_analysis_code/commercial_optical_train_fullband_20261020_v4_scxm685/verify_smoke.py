"""Local full-array readback gate; no optical model or GPU calculation here."""
import argparse
import json
from pathlib import Path
import numpy as np
from build import ROOT, sha, save

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--collection', type=Path, required=True)
    parser.add_argument('--job', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    folder = args.collection / ('output/job_' + args.job)
    cpu = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/cpu_smoke_01/reference.npz'
    gpu = folder / 'GPU_reference.npz'
    report = json.loads((folder / 'smoke.json').read_text())
    device = json.loads((folder / 'device.json').read_text())
    with np.load(cpu, allow_pickle=False) as reference, np.load(gpu, allow_pickle=False) as actual:
        assert set(actual.files) == set(reference.files)
        records = {}
        for key in actual.files:
            a, b = actual[key], reference[key]
            assert a.shape == b.shape and a.dtype == b.dtype, key
            assert np.isfinite(a).all() and np.isfinite(b).all(), key
            records[key] = {'shape': list(a.shape), 'dtype': str(a.dtype), 'max_abs_difference': float(np.max(abs(a - b)))}
        assert actual['gram'].shape == (5, 13, 13) and actual['ratio'].shape == (5,)
        assert np.all(actual['reference'] > 0) and np.all(actual['sample'] >= 0)
        ratio_error = float(np.max(abs(actual['ratio'] - reference['ratio'])))
        gram_error = float(np.max(abs(actual['gram'] / actual['reference'][:, None, None]
                                      - reference['gram'] / reference['reference'][:, None, None])))
        power_closure = float(np.max(abs(actual['ratio'] - actual['sample'] / actual['reference'])))
        algebra_closure = float(abs(actual['closure']))
    checks = {'array_schema_finiteness_pass': True,
              'CPU_GPU_ratio_max_abs': ratio_error, 'CPU_GPU_normalized_Gram_max_abs': gram_error,
              'power_ratio_closure': power_closure, 'algebra_closure': algebra_closure,
              'detector_unit_closure': report['detector_unit_closure'],
              'CPU_reference_sha256': sha(cpu), 'GPU_reference_sha256': sha(gpu),
              'device': device, 'arrays': records, 'job_id': args.job,
              'fullband_qualification': False, 'apparatus_accuracy_qualification': False}
    checks['pass'] = (max(ratio_error, gram_error) < 1e-8 and power_closure < 1e-10
                      and algebra_closure < 1e-10 and report['detector_unit_closure'] < 1e-9
                      and ratio_error == report['CPU_GPU_ratio_max_abs']
                      and gram_error == report['CPU_GPU_normalized_Gram_max_abs']
                      and device['visible_devices'] == 1 and device['passed']
                      and device['job_id'] == args.job)
    save(args.output, checks)
    print(json.dumps(checks), flush=True)
    if not checks['pass']:
        raise SystemExit('Readback failed; preserve outputs and thresholds')
