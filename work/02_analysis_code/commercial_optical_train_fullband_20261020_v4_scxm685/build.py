"""Independent scxm685 deployment; science bytes unchanged from qualified v3."""
import hashlib
import json
import shutil
import tarfile
from pathlib import Path
from preflight import HERE, ROOT, OUT, ALIAS, SSH

REMOTE = '/data/run01/scxm685/' + HERE.name
V3 = ROOT / 'work/02_analysis_code/commercial_optical_train_fullband_20261020_v3_scvk030'
V3_OUT = ROOT / 'work/04_results_and_datasets' / V3.name
SCIENCE = ('config.json', 'initial_plan.json', 'model.py', 'gpu_smoke.py', 'gpu_batch.py',
           'gpu_finalize.py', 'gpu_runtime.py', 'requirements_runtime.txt')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)


if __name__ == '__main__':
    prior = json.loads((V3_OUT / 'deployment.json').read_text())['files']
    wheel_info = json.loads((V3_OUT / 'wheel_download.json').read_text())
    if wheel_info['returncode'] != 0:
        raise ValueError('Previous offline wheel acquisition incomplete')
    for name in SCIENCE:
        source = V3 / name
        if sha(source) != prior['code/' + name]['sha256']:
            raise ValueError('Previously qualified science changed: ' + name)
        if (HERE / name).exists():
            raise FileExistsError(name)
        shutil.copy2(source, HERE / name)
    selected = {rel: Path(info['local']) for rel, info in prior.items()
                if rel.startswith(('frozen_snapshot/', 'data/'))
                or rel in ('code/receiver_port.py', 'code/power_contract.py', 'code/device_probe.py')}
    for rel, source in selected.items():
        if sha(source) != prior[rel]['sha256']:
            raise ValueError('Frozen dependency/input changed: ' + rel)
    local_freeze = OUT / 'frozen_dependencies_01'
    local_freeze.mkdir(exist_ok=False)
    for rel, source in list(selected.items()):
        if rel.startswith('frozen_snapshot/'):
            target = local_freeze / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            selected[rel] = target
    for name, expected in wheel_info['wheels'].items():
        source = V3_OUT / 'linux_wheels_01' / name
        if sha(source) != expected:
            raise ValueError('Linux wheel changed')
        selected['linux_wheels_01/' + name] = source
    selected.update({'code/' + path.name: path for path in HERE.iterdir()
                     if path.is_file() and path.suffix in ('.py', '.json', '.sh', '.sbatch', '.txt')})
    records = {rel: {'local': str(path), 'sha256': sha(path)} for rel, path in selected.items()}
    for filename, prefix in (('code.sha256', ('code/', 'frozen_snapshot/')),
                             ('smoke_data.sha256', ('data/',)),
                             ('offline_wheels.sha256', ('linux_wheels_01/',))):
        path = OUT / filename
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(''.join(row['sha256'] + '  ' + rel + '\n' for rel, row in records.items()
                                 if rel.startswith(prefix)))
    save(OUT / 'deployment.json', {'alias': ALIAS, 'remote': REMOTE, 'partition': 'gpu_5090',
         'account': 'scxm685', 'science_byte_identical_to_qualified_v3': {name: sha(HERE / name) for name in SCIENCE},
         'module': 'miniforge3/25.11.0-1 cuda/12.8', 'base_python_verified': '3.12.12',
         'permission_basis': 'User 2026-10-20: use actual cluster resources; four bounded test-only results saved',
         'files': records})
    with tarfile.open(OUT / 'deployment.tar', 'x') as archive:
        for rel, path in selected.items():
            archive.add(path, arcname=rel, recursive=False)
        for name in ('code.sha256', 'smoke_data.sha256', 'offline_wheels.sha256'):
            archive.add(OUT / name, arcname=name, recursive=False)
    print(json.dumps({'files': len(records), 'bytes': (OUT / 'deployment.tar').stat().st_size,
                      'science_byte_identical': True, 'remote': REMOTE}), flush=True)
