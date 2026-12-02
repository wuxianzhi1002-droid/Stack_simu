"""Pin the same numerical libraries for the verified cloud Python 3.10 ABI."""
import json
import subprocess
import sys
from pathlib import Path
from collect_nodes import HERE, ROOT, OUT, sha, save

if __name__ == '__main__':
    source = ROOT / 'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/requirements_runtime.txt'
    target = HERE / 'requirements_runtime.txt'
    if target.exists(): raise FileExistsError(target)
    target.write_bytes(source.read_bytes())
    wheels = OUT / 'linux_wheels_cp310_01'
    wheels.mkdir(exist_ok=False)
    argv = [sys.executable, '-m', 'pip', 'download', '--only-binary=:all:', '--python-version', '3.10',
            '--implementation', 'cp', '--abi', 'cp310', '--platform', 'manylinux_2_28_x86_64',
            '--platform', 'manylinux2014_x86_64', '--platform', 'manylinux_2_17_x86_64',
            '--dest', str(wheels), '-r', str(target), 'pip==25.0.1']
    with (OUT / 'wheel_download.stdout').open('xb') as stdout, (OUT / 'wheel_download.stderr').open('xb') as stderr:
        result = subprocess.run(argv, stdout=stdout, stderr=stderr, timeout=600)
    record = {'argv': argv, 'returncode': result.returncode, 'requirements_sha256': sha(target),
              'same_scientific_versions_as_v4': sha(source) == sha(target),
              'wheels': {path.name: sha(path) for path in sorted(wheels.glob('*.whl'))}}
    save(OUT / 'wheel_download.json', record)
    print(json.dumps({'returncode': result.returncode, 'wheels': len(record['wheels']),
                      'same_scientific_versions_as_v4': record['same_scientific_versions_as_v4']}), flush=True)
    if result.returncode: raise SystemExit('Cloud ABI wheel download failed; no deployment')
