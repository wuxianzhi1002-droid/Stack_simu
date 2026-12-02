"""Verify archived arrays/source hashes and retain final read-only host inventory."""
import hashlib
import json
from pathlib import Path
import numpy as np
from prepare_joint import HERE, ROOT, OUT, query

previous = ROOT/'work/04_results_and_datasets/na_incidence_validation_20261021_v2'
scored = json.loads((OUT/'local_verification.json').read_text())
assert scored['complete'] and scored['runtime_exit']=='0' and scored['completed_fits']==8
assert all(r['local_success'] for r in scored['results'])
assert json.loads((previous/'local_verification.json').read_text())['complete']
checks = {}
for base in [OUT, previous]:
    manifest = json.loads((base/'bundle/manifest.json').read_text())
    for relative, digest in manifest.items():
        path = base/'bundle'/relative
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    archive = base/'results.tar.gz'
    checks[str(archive.relative_to(ROOT))] = hashlib.sha256(archive.read_bytes()).hexdigest()
    for path in (base/'unpacked/output').glob('*.npz'):
        with np.load(path, allow_pickle=False) as data:
            for key in data.files:
                value = data[key]
                if value.dtype.kind in 'fc':
                    assert np.all(np.isfinite(value)), (path.name, key)
        checks[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    for path in base.rglob('*.csv'):
        checks[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for name in ['na_incidence_validation_20261021_v1', 'na_incidence_validation_20261021_v2', HERE.name]:
    source = HERE.parent/name
    for path in source.glob('*'):
        if path.is_file() and path.suffix in ['.py', '.json', '.sh']:
            checks[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for name in ['wiki/04_Experiments/NA_Incidence_Validation_Results_20261021.md',
             'wiki/05_CodeNotes/NA_Incidence_Validation_Reproduction_20261021.md',
             'wiki/05_CodeNotes/Analysis_Code_Function_Index.md', 'wiki/sources.md', 'wiki/log.md']:
    checks[name] = hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
query('final_readonly_inventory', 'date -Is\nnvidia-smi --query-gpu=name,uuid,memory.used,utilization.gpu --format=csv,noheader\n'
    'nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader\n'
    'printf "validation_exit="; cat /mnt/stack_simu_data/na_incidence_validation_20261021_v2/run.exit\n'
    'printf "joint_exit="; cat /mnt/stack_simu_data/na_incidence_joint_inverse_20261021_v1/run.exit\n')
with (OUT/'delivery_manifest.json').open('x', encoding='utf-8') as stream:
    json.dump(dict(passed=True, hashes=checks,
        claimed='36 full spectra; 12 known-film gap fits; 8 five-parameter fits; collected and locally checked',
        not_claimed='experimental precision; noise/calibration budget; actual receiver; unknown chief; unique inverse'), stream, indent=2)
print('DELIVERY_SEALED', len(checks), 'source/array/archive/doc hashes')
