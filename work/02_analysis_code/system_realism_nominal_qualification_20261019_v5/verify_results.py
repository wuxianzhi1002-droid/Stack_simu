"""Local readback of collected NPZ, comparisons, and complete exact-input cache.

Does not run a forward model. --snapshot is a safely unpacked archive directory.
Incomplete tasks are reported, never treated as qualified.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
def local(path):
    resolved = path.resolve()
    return Path('\\\\?\\' + str(resolved)) if os.name == 'nt' else resolved


REFERENCE = local(ROOT / 'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1/unpacked_20261018_073503/output')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshot', type=Path, required=True)
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location('nominal_audit_definitions', HERE / 'audit.py')
    definitions = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(definitions)  # definitions only; no GPU imports/evaluation
    out = local(args.snapshot) / 'output'
    report = local(args.snapshot) / 'local_verification'
    assert not report.exists(), 'Do not overwrite prior readback'
    rows = []
    for task in definitions.TASKS:
        key = task.replace(':', '_')
        path = out / (key + '.json')
        if not path.exists():
            continue
        meta = json.loads(path.read_text(encoding='utf-8'))
        assert max(meta['details']['streaming_closure'].values()) <= 1e-9
        closure = meta['details']['transform_batch_closure']
        if closure is not None:
            assert max(closure.values()) <= 1e-9
        case, variant = task.split(':')
        npz = out / (key + '.npz')
        with np.load(REFERENCE / (case + '_3072.npz'), allow_pickle=False) as reference, np.load(npz, allow_pickle=False) as data:
            assert set(['wavelength_nm', 'baseline']).issubset(data.files)
            axis = data['wavelength_nm']
            assert axis.shape == (20001,) and np.array_equal(axis, reference['wavelength_nm'])
            assert np.array_equal(data['baseline'], reference['spectra'])
            assert all(data[k].shape == (5, 20001) and np.isfinite(data[k]).all() for k in data.files if k != 'wavelength_nm')
            if variant == 'instrument':
                previous = data['baseline']
                instrument_rows = []
                for step in [.001, .0005, .00025]:
                    current = data['step_' + str(step).replace('.', '_')]
                    instrument_rows.append(definitions.compare(current, previous, axis))
                    previous = current
                check = definitions.compare(previous, data['baseline'], axis)
                assert all(a['max_abs'] == b['max_abs'] for a, b in zip(instrument_rows, meta['details']['rows']))
                passed = check['passed'] and all(r['passed'] for r in instrument_rows) and meta['details']['replay_max_abs'] <= 1e-9
                cache_verified = 'historical read-only cache; checked in compute worker; prior fullgrid local readback retained'
            else:
                check = definitions.compare(data['variant'], data['baseline'], axis)
                holdouts = meta['details']['spectral_holdouts']
                assert len(holdouts) == 17 and np.isfinite(holdouts).all()
                passed = check['passed'] and max(holdouts) <= 2e-5
                if variant == 'returns':
                    closure = meta['details']['raw_normalized_closure']
                    assert len(closure) == 3 and np.isfinite(closure).all()
                    passed = passed and max(closure) <= 1e-9
                p = meta['configuration']
                digest = hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()
                cache = out / ('checkpoints_' + key) / digest
                # Use reference cache node wavelengths rather than guessing ILS guard bounds.
                reference_cache = list((REFERENCE / ('checkpoints_' + case + '_3072')).glob('*/node_*.npz'))
                assert len(reference_cache) == 643
                nodes = sorted(cache.glob('node_*.npz'))
                assert len(nodes) == 643
                cache_hashes = {}
                paths = 17 if variant == 'returns' else 13
                for node, refnode in zip(nodes, sorted(reference_cache)):
                    with np.load(node, allow_pickle=False) as z, np.load(refnode, allow_pickle=False) as rz:
                        assert np.array_equal(z['parameters'], definitions.CASES[case][:3])
                        assert float(z['wavelength_nm']) == float(rz['wavelength_nm'])
                        assert z['gram'].shape == (5, paths, paths) and np.isfinite(z['gram']).all()
                    cache_hashes[node.name] = hashlib.sha256(node.read_bytes()).hexdigest()
                cache_verified = cache_hashes
            assert check['max_abs'] == meta['check']['max_abs'] and bool(passed) == meta['passed']
        rows.append(dict(task=task, passed=bool(passed), check=check,
                         npz_sha256=hashlib.sha256(npz.read_bytes()).hexdigest(), cache=cache_verified))
    report.mkdir()
    result = dict(rows=rows, completed=len(rows), expected=len(definitions.TASKS),
                  all_numerical_checks_passed=len(rows) == len(definitions.TASKS) and all(r['passed'] for r in rows),
                  material_validation=False, stage0_release=False,
                  scope='Six fixed original-nominal configurations, not all bounds or measured apparatus.')
    (report / 'readback.json').write_text(json.dumps(result, indent=2, allow_nan=False), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, indent=2))


if __name__ == '__main__':
    main()
