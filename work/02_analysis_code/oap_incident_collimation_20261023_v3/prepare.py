"""Explicit immutable allowlist, bounded SSH, receipts and one nohup launch."""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import tarfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
REMOTE = '/mnt/stack_simu_data/STACK_simu/'+HERE.name
SSH = ['ssh', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes',
       '-o', 'ConnectTimeout=10', '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'GPU-cloud4090']


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(4*1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd, label, timeout=30):
    start = time.monotonic()
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    record = dict(command=cmd, returncode=p.returncode, seconds=time.monotonic()-start,
                  stdout=p.stdout.decode('utf-8', errors='replace'), stderr=p.stderr.decode('utf-8', errors='replace'),
                  time=datetime.datetime.now().astimezone().isoformat())
    with (OUT/(label+'.json')).open('x', encoding='utf-8') as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
    print(json.dumps(record, ensure_ascii=False), flush=True)
    if p.returncode:
        raise RuntimeError('Operation failed; preserve receipt, no implicit resubmit')
    return record


def deploy():
    OUT.mkdir(exist_ok=False)
    snap = OUT/'source_snapshot'
    snap.mkdir()
    for name in ('config.json', 'diagnostic.py', 'launch.sh', 'prepare.py'):
        shutil.copy2(HERE/name, snap/name)
    reader = ROOT/'work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1/native_zbf_reader.py'
    shutil.copy2(reader, snap/'native_zbf_reader.py')
    freeze = ''.join(sha(snap/p)+'  code/'+p+'\n' for p in ('config.json', 'diagnostic.py', 'launch.sh', 'native_zbf_reader.py'))
    (OUT/'code.sha256').write_text(freeze, encoding='utf-8', newline='\n')
    old = ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
    native = ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06'
    files = [(old/f'field_{w:.6f}.{ext}', f'field_{w:.6f}.{ext}') for w in (200, 400, 600) for ext in ('npz', 'json')]
    files += [(native/f'w400_x_n{n}/at_rf.zbf', f'native400_x_{n}.zbf') for n in (1024, 2048)]
    manifest = [dict(local=str(p), name=name, sha256=sha(p), bytes=p.stat().st_size) for p, name in files]
    (OUT/'input_manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
    checks = ''.join(row['sha256']+'  inputs/'+row['name']+'\n' for row in manifest)
    (OUT/'inputs.sha256').write_text(checks, encoding='utf-8', newline='\n')
    package = OUT/'upload.tar.gz'
    with tarfile.open(package, 'w:gz') as tar:
        for p in snap.iterdir():
            tar.add(p, 'code/'+p.name)
        for name in ('code.sha256', 'inputs.sha256', 'input_manifest.json'):
            tar.add(OUT/name, name)
    run(SSH+[f'test ! -e {REMOTE} && mkdir {REMOTE}'], 'deploy_mkdir')
    run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
         str(package), 'GPU-cloud4090:'+REMOTE+'/upload.tar.gz'], 'deploy_upload', timeout=180)
    oldremote = '/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data'
    links = ' && '.join(f'ln -s {oldremote}/{name} inputs/{name}' for _, name in files[:6])
    links += ' && ' + ' && '.join(f'ln -s /mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v1/inputs/{name} inputs/{name}' for _, name in files[-2:])
    run(SSH+[f'cd {REMOTE} && test "$(sha256sum upload.tar.gz | cut -d\" \" -f1)" = {sha(package)} && '
             f'tar -xzf upload.tar.gz && mkdir inputs && {links} && sha256sum -c code.sha256 && sha256sum -c inputs.sha256'], 'deploy_verify')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['deploy', 'launch', 'status', 'collect'])
    args = parser.parse_args()
    if args.action == 'deploy':
        deploy()
    elif args.action == 'launch':
        run(SSH+[f'cd {REMOTE} && test ! -e started.txt && test ! -e launch_receipt.txt && '
                 'nohup bash code/launch.sh > launch.stdout 2> launch.stderr < /dev/null &'], 'launch_01')
    elif args.action == 'status':
        run(SSH+[f'cd {REMOTE}; date -Is; test ! -f exit_code.txt || cat exit_code.txt; '
                 'test ! -f stderr.log || tail -20 stderr.log; test ! -f stdout.log || tail -8 stdout.log; '
                 'nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader'],
            'status_'+datetime.datetime.now().strftime('%H%M%S'))
    else:
        run(SSH+[f'cd {REMOTE} && test "$(cat exit_code.txt)" = 0 && test ! -e collection.tar.gz && '
                 'tar -czf collection.tar.gz output source_verification.log input_verification.log '
                 'stdout.log stderr.log started.txt finished.txt exit_code.txt code.sha256 inputs.sha256 && sha256sum collection.tar.gz'], 'collect_pack', 90)
        run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
             'GPU-cloud4090:'+REMOTE+'/collection.tar.gz', str(OUT/'collection.tar.gz')], 'collect_download', 180)
        expected = json.loads((OUT/'collect_pack.json').read_text(encoding='utf-8'))['stdout'].split()[0]
        assert sha(OUT/'collection.tar.gz') == expected
        dest = OUT/'collection_01'
        dest.mkdir(exist_ok=False)
        with tarfile.open(OUT/'collection.tar.gz') as tar:
            for member in tar.getmembers():
                path = (dest/member.name).resolve()
                assert path.is_relative_to(dest.resolve()) and not member.issym() and not member.islnk()
            tar.extractall(dest)
        (OUT/'collection_verified.json').write_text(json.dumps(dict(sha256=expected, passed=True), indent=2))


if __name__ == '__main__':
    main()
