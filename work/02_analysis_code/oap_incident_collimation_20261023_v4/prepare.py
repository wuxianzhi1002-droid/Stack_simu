"""Explicit v4 input/code freeze, direct-cloud launch and archival collection."""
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
SSH = ['ssh', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
       '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2', 'GPU-cloud4090']


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def run(command, label, timeout=30):
    start = time.monotonic()
    try:
        p = subprocess.run(command, capture_output=True, timeout=timeout)
        record = dict(command=command, returncode=p.returncode, stdout=p.stdout.decode(errors='replace'),
                      stderr=p.stderr.decode(errors='replace'), seconds=time.monotonic()-start)
    except subprocess.TimeoutExpired as e:
        record = dict(command=command, returncode=None, status='UNKNOWN, do not repeat launch',
                      seconds=time.monotonic()-start, error=str(e))
    with (OUT/(label+'.json')).open('x', encoding='utf-8') as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
    print(json.dumps(record, ensure_ascii=False), flush=True)
    if record['returncode'] != 0:
        raise RuntimeError('Read receipt; no automatic relaunch')
    return record


def deploy():
    OUT.mkdir(exist_ok=False)
    snap = OUT/'source_snapshot'
    snap.mkdir()
    for p in HERE.iterdir():
        if p.is_file():
            shutil.copy2(p, snap/p.name)
    (OUT/'code.sha256').write_text(''.join(sha(p)+'  code/'+p.name+'\n' for p in snap.iterdir() if p.is_file()),
                                  encoding='utf-8', newline='\n')
    orig = ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/fields_06'
    seeds = ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
    files = [(orig/f'w{w}_{pol}_n1024/at_rf.zbf', f'native/w{w}_{pol}.zbf') for w in (200, 400, 600) for pol in ('x', 'y')]
    files += [(seeds/f'field_{w:.6f}.json', f'seed/field_{w:.6f}.json') for w in (200, 400, 600)]
    files.append((seeds/'field_400.000000.npz', 'seed/field_400.000000.npz'))
    manifest = [dict(local=str(p), name=name, sha256=sha(p), bytes=p.stat().st_size) for p, name in files]
    (OUT/'input_manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
    (OUT/'inputs.sha256').write_text(''.join(r['sha256']+'  '+r['name']+'\n' for r in manifest), encoding='utf-8', newline='\n')
    with tarfile.open(OUT/'upload.tar.gz', 'w:gz') as tar:
        for p in snap.iterdir():
            tar.add(p, 'code/'+p.name)
        for name in ('code.sha256', 'inputs.sha256', 'input_manifest.json'):
            tar.add(OUT/name, name)
        # Reuse already verified 400-x native and saved metadata; upload only new explicit native inputs.
        for p, name in files[:6]:
            if name != 'native/w400_x.zbf':
                tar.add(p, name)
    run(SSH+[f'test ! -e {REMOTE} && mkdir {REMOTE}'], 'mkdir_01')
    run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
         str(OUT/'upload.tar.gz'), 'GPU-cloud4090:'+REMOTE+'/upload.tar.gz'], 'upload_01', 180)
    seedremote = '/mnt/stack_simu_data/STACK_simu/oap_corrected_fullband_inverse_20261021_v1/data'
    links = ' && '.join(f'ln -s {seedremote}/{Path(name).name} {name}' for _, name in files[6:])
    run(SSH+[f'cd {REMOTE} && test "$(sha256sum upload.tar.gz | cut -d\" \" -f1)" = {sha(OUT/"upload.tar.gz")} && '
             'tar -xzf upload.tar.gz && mkdir inputs seed && '
             'ln -s /mnt/stack_simu_data/STACK_simu/oap_incident_collimation_20261023_v1/inputs/native400_x_1024.zbf native/w400_x.zbf && '
             +links+' && sha256sum -c code.sha256 && sha256sum -c inputs.sha256'], 'verify_01', 30)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['deploy', 'launch', 'status', 'collect'])
    args = p.parse_args()
    if args.action == 'deploy':
        deploy()
    elif args.action == 'launch':
        run(SSH+[f'''cd {REMOTE} || exit 1
test ! -e started.txt && test ! -e launch_receipt.txt || exit 2
nohup bash code/launch.sh > launch.stdout 2> launch.stderr < /dev/null &
task_pid=$!
printf '%s\n' "$task_pid" > launch_receipt.txt
cat launch_receipt.txt
'''], 'launch_01')
    elif args.action == 'status':
        run(SSH+[f'cd {REMOTE}; date -Is; test ! -e exit_code.txt || cat exit_code.txt; '
                 'test ! -e stderr.log || tail -12 stderr.log; test ! -e stdout.log || tail -8 stdout.log; '
                 'nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader'], 'status_'+datetime.datetime.now().strftime('%H%M%S'))
    else:
        receipt = run(SSH+[f'cd {REMOTE} && test "$(cat exit_code.txt)" = 0 && test ! -e collection.tar.gz && '
                     'tar -czf collection.tar.gz output inputs code code.sha256 inputs.sha256 started.txt finished.txt exit_code.txt '
                     'stdout.log stderr.log input_verification.log source_verification.log launch_receipt.txt && sha256sum collection.tar.gz'], 'collect_pack', 120)
        run(['scp', '-F', 'C:/Users/wuxianzhi/paratera_config', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
             'GPU-cloud4090:'+REMOTE+'/collection.tar.gz', str(OUT/'collection.tar.gz')], 'collect_download', 240)
        assert sha(OUT/'collection.tar.gz') == receipt['stdout'].split()[0]
        dest = OUT/'collection_01'
        dest.mkdir(exist_ok=False)
        with tarfile.open(OUT/'collection.tar.gz') as tar:
            for member in tar.getmembers():
                assert (dest/member.name).resolve().is_relative_to(dest.resolve()) and not member.issym() and not member.islnk()
            tar.extractall(dest)
        (OUT/'collection_verified.json').write_text(json.dumps(dict(sha256=sha(OUT/'collection.tar.gz'), pass_archive=True), indent=2))


if __name__ == '__main__':
    main()
