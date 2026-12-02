"""Stage the already-audited 93 native fields; never regenerate optical inputs."""
import argparse
import json
import subprocess
import tarfile
from pathlib import Path
from build import ROOT, OUT, REMOTE, ALIAS, sha, save
from preflight import query

def build():
    original = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2'
    audit = original / 'preparation_audit_01/all_fields_manifest.json'
    records = json.loads(audit.read_text())['records']
    if len(records) != 93: raise ValueError('Expected exactly 93 prepared wavelengths')
    plan = OUT / 'inputs_initial_01.json'
    save(plan, {'records': records, 'orders': [3, 5], 'version': 'unchanged-v2-native-inputs-v4-run01',
                'GH7_at_anchors_automatic_in_frozen_runner': True, 'source_manifest_sha256': sha(audit),
                'field_interpolation': False, 'conditional_nominal_source_not_measured_ensemble': True})
    files = {'data/inputs_initial_01.json': plan}
    for row in records:
        for filename, expected in ((row['file'], row['sha256']), (row['metadata'], row['metadata_sha256'])):
            path = original / 'packed_initial_01' / filename
            if sha(path) != expected: raise ValueError('Prepared input changed: ' + filename)
            files['data/' + filename] = path
    for name in ('instrument.npz', 'instrument.json'):
        files['data/' + name] = original / 'instrument_01' / name
    hashes = {name: {'local': str(path), 'sha256': sha(path)} for name, path in files.items()}
    checksum = OUT / 'full_input_01.sha256'
    with checksum.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(''.join(row['sha256'] + '  ' + name + '\n' for name, row in hashes.items()))
    bundle = OUT / 'full_inputs_01.tar'
    with tarfile.open(bundle, 'x') as archive:
        for name, path in files.items(): archive.add(path, arcname=name, recursive=False)
        archive.add(checksum, arcname=checksum.name, recursive=False)
    save(OUT / 'input_deployment_01.json', {'files': hashes, 'bundle_sha256': sha(bundle),
         'records': len(records), 'orders': [3, 5], 'source': str(audit), 'new_optical_calculations': 0})
    print(json.dumps({'files': len(files), 'wavelengths': len(records), 'bytes': bundle.stat().st_size}), flush=True)

def deploy():
    bundle = OUT / 'full_inputs_01.tar'
    record = json.loads((OUT / 'input_deployment_01.json').read_text())
    if sha(bundle) != record['bundle_sha256']: raise ValueError('Input archive changed')
    query(f'cd {REMOTE} && test ! -e full_input_01.sha256', 'full_inputs_absent')
    with (OUT / 'full_inputs_upload.stdout').open('xb') as stdout, (OUT / 'full_inputs_upload.stderr').open('xb') as stderr:
        result = subprocess.run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
                   '-o', 'ConnectTimeout=8', str(bundle), ALIAS + ':' + REMOTE + '/full_inputs_01.tar'],
                   stdout=stdout, stderr=stderr, timeout=300)
    save(OUT / 'full_inputs_upload.json', {'returncode': result.returncode, 'bytes': bundle.stat().st_size,
                                          'sha256': record['bundle_sha256']})
    if result.returncode: raise RuntimeError('Input upload failed; no batch submission')
    query(f'cd {REMOTE} && test ! -e full_input_01.sha256 && '
          f'echo "{record["bundle_sha256"]}  full_inputs_01.tar" | sha256sum -c - && '
          'tar -xf full_inputs_01.tar && sha256sum -c full_input_01.sha256', 'full_inputs_verified', 120)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('build', 'deploy'))
    args = parser.parse_args()
    {'build': build, 'deploy': deploy}[args.action]()
