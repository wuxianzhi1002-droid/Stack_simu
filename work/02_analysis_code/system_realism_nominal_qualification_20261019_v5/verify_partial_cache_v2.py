"""Read every checkpoint in a terminal archive; no forward evaluation or writes to caches."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import numpy as np
from verify_results import local, REFERENCE

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshot', type=Path, required=True)
    args = ap.parse_args()
    out = local(args.snapshot) / 'output'
    target = local(args.snapshot) / 'cache_readback.json'
    assert not target.exists(), 'Preserve existing readback'
    spec = importlib.util.spec_from_file_location('audit_definitions_only', HERE / 'audit.py')
    definition = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(definition)
    # Completed task metadata gives the exact validated defaults without importing a model.
    metas = [json.loads(p.read_text(encoding='utf-8')) for p in out.glob('*.json')]
    metas = [m for m in metas if 'configuration' in m and 'task' in m]
    assert metas, 'No exact configuration evidence yet; inspect rather than guess defaults'
    # Instrument metadata has no variant-cache version; it cannot seed a digest.
    cached_metas = [m for m in metas if 'audit_version' in m['configuration']]
    assert cached_metas, 'No versioned variant-cache configuration evidence'
    template = dict(cached_metas[0]['configuration'])
    template.update(grid=3072, window_mm=1.6, pupil_radial=512, pupil_azimuthal=2048,
                    roi_radial=96, roi_azimuthal=384)
    template.pop('audit_returns', None)
    rows = []
    for case, values in definition.CASES.items():
        reference_nodes = sorted((REFERENCE / ('checkpoints_' + case + '_3072')).glob('*/node_*.npz'))
        assert len(reference_nodes) == 643
        for variant, changes in definition.VARIANTS.items():
            cache_root = out / ('checkpoints_' + case + '_' + variant)
            if not cache_root.exists():
                continue
            config = dict(template)
            for name, value in zip(['gap_um', 'beta_x_deg', 'beta_y_deg', 'hsq_nm', 'pss_nm', 'soc_nm', 'tio2_nm'], values):
                config[name] = type(template[name])(value)
            config.update(changes)
            digest = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
            assert [p.name for p in cache_root.iterdir() if p.is_dir()] == [digest], 'Configuration/cache directory mismatch'
            nodes = sorted((cache_root / digest).glob('node_*.npz'))
            assert len(nodes) <= 643
            hashes = {}
            last = None
            for i, node in enumerate(nodes):
                assert node.name == f'node_{i:04d}.npz', 'Checkpoint gap'
                with np.load(node, allow_pickle=False) as data, np.load(reference_nodes[i], allow_pickle=False) as ref:
                    assert np.array_equal(data['parameters'], values[:3])
                    last = float(data['wavelength_nm'])
                    assert last == float(ref['wavelength_nm'])
                    n = changes.get('audit_returns', 12) + 1
                    assert data['gram'].shape == (5, n, n) and np.isfinite(data['gram']).all()
                    hermitian = float(np.max(np.abs(data['gram'] - data['gram'].conj().transpose(0, 2, 1))))
                    assert hermitian <= 1e-9
                hashes[node.name] = hashlib.sha256(node.read_bytes()).hexdigest()
            rows.append(dict(case=case, variant=variant, nodes=len(nodes), last_wavelength_nm=last,
                             configuration_sha256=digest, hashes=hashes, spectral_qualification=False))
    target.write_text(json.dumps(dict(rows=rows, note='Cache integrity is not completed-spectrum qualification.'), indent=2), encoding='utf-8')
    print(json.dumps([{k: v for k, v in r.items() if k != 'hashes'} for r in rows], indent=2))


if __name__ == '__main__':
    main()
