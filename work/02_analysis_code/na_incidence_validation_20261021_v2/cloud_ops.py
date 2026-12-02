"""Explicit allowlist, immutable local bundle, exclusive cloud root and shared GPU lock."""
import argparse
import ast
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
REMOTE = '/mnt/stack_simu_data/'+HERE.name
OLD = '/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1'
spec = importlib.util.spec_from_file_location('existing_cloud_transport', HERE.parent/'system_realism_stage2_cloud_20261020_v1/cloud_ops.py')
transport = importlib.util.module_from_spec(spec); spec.loader.exec_module(transport)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2)


def query(label, script, timeout=55):
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target = OUT/(label+'_'+stamp); target.mkdir(parents=True)
    data = script.encode()
    (target/'request.sh').write_bytes(data)
    command = transport.ssh()+['bash', '-s']
    result = subprocess.run(command, input=data, capture_output=True, timeout=timeout)
    (target/'stdout.txt').write_bytes(result.stdout); (target/'stderr.txt').write_bytes(result.stderr)
    record(target/'record.json', dict(command=command, returncode=result.returncode,
        request_sha256=hashlib.sha256(data).hexdigest(), timestamp=stamp))
    print(result.stdout.decode(errors='replace'), flush=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')+'; see '+str(target))
    return result.stdout


def deploy():
    OUT.mkdir(parents=True, exist_ok=True)
    bundle = OUT/'bundle'
    bundle.mkdir(exist_ok=False)
    (bundle/'frozen').mkdir()
    names = ['config.json', 'generator_truth.json', 'angular_model.py', 'inverse.py',
        'prepare_instrument.py', 'run.py', 'cloud_ops.py', 'run_cloud.sh', 'readback.py']
    for name in names:
        if name.endswith('.py'):
            ast.parse((HERE/name).read_text(encoding='utf-8'))
        shutil.copy2(HERE/name, bundle/name)
    for source, name in [('open_optics_validation_20261002/interfaces.py', 'interfaces.py'),
                         ('multi_roi_gpu_20261010/source_bridge.py', 'source_bridge.py')]:
        shutil.copy2(HERE.parent/source, bundle/'frozen'/name)
    files = {str(p.relative_to(bundle)).replace('\\', '/'): digest(p)
        for p in bundle.rglob('*') if p.is_file()}
    record(bundle/'manifest.json', files)
    archive = OUT/'bundle.tar.gz'
    with tarfile.open(archive, 'x:gz') as tar:
        for p in bundle.rglob('*'):
            if p.is_file():
                tar.add(p, arcname=str(p.relative_to(bundle)))
    query('inventory', 'set -e\nhostname\nnvidia-smi --query-gpu=name,uuid,memory.used,utilization.gpu --format=csv,noheader\n'
        'test "$(findmnt -no UUID -T /mnt/stack_simu_data)" = f6a39a1f-2c71-43c1-af42-23c865183f5d\n'
        'test ! -e '+REMOTE+'\nsudo -n mkdir '+REMOTE+'\nsudo -n chown ubuntu:ubuntu '+REMOTE+'\n')
    command = transport.ssh()+['set -e; set -C; cat > '+REMOTE+'/bundle.tar.gz']
    with archive.open('rb') as stream:
        result = subprocess.run(command, stdin=stream, capture_output=True, timeout=120)
    record(OUT/'upload.json', dict(command=command, bytes=archive.stat().st_size,
        sha256=digest(archive), returncode=result.returncode,
        stderr=result.stderr.decode(errors='replace')))
    if result.returncode:
        raise RuntimeError('Upload failed; reconcile existing remote root, do not blind redeploy')
    query('unpack', 'set -e\ncd '+REMOTE+'\nprintf "%s  %s\\n" '+digest(archive)+' bundle.tar.gz | sha256sum -c -\n'
        'tar -xzf bundle.tar.gz\n'+OLD+'/environment/bin/python - <<\'PY\'\n'
        'import json,hashlib,pathlib\np=pathlib.Path(".")\nm=json.loads((p/"manifest.json").read_text())\n'
        'assert all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in m.items())\nprint("ALL_FILES_VERIFIED",len(m))\nPY\n')


def launch():
    receipt = OUT/'launch_receipt.json'
    if receipt.exists() or (OUT/'launch_intent.json').exists():
        raise RuntimeError('Existing launch receipt/intent: status/reconcile only')
    record(OUT/'launch_intent.json', dict(remote=REMOTE, timestamp=dt.datetime.now(dt.timezone.utc).isoformat()))
    result = query('launch', 'set -e\ncd '+REMOTE+'\ntest ! -e LAUNCH_INTENT\n'
        'set -C; printf "%s\\n" "$(date -Is)" > LAUNCH_INTENT\n'
        'nohup bash run_cloud.sh > run.stdout 2> run.stderr < /dev/null &\npid=$!\nprintf "%s\\n" "$pid" > run.pid\n'
        'printf "PID=%s\\n" "$pid"\n')
    record(receipt, dict(remote=REMOTE, stdout=result.decode(), bundle_sha256=digest(OUT/'bundle.tar.gz')))


def status():
    query('status', 'cd '+REMOTE+'\ndate -Is\ncat run.pid\nif test -f run.exit; then printf "EXIT="; cat run.exit; fi\n'
        'tail -8 run.stdout\ntail -12 run.stderr\nnvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader\n')


def collect():
    query('archive', 'set -e\ncd '+REMOTE+'\ntest -f run.exit\ntest ! -e results.tar.gz\n'
        'tar -czf results.tar.gz output data run.stdout run.stderr run.exit run.pid manifest.json\nsha256sum results.tar.gz\n')
    target = OUT/'results.tar.gz'
    command = transport.ssh()+['cat '+REMOTE+'/results.tar.gz']
    with target.open('xb') as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.PIPE, timeout=180)
    record(OUT/'collection.json', dict(command=command, bytes=target.stat().st_size,
        sha256=digest(target), returncode=result.returncode, stderr=result.stderr.decode(errors='replace')))
    if result.returncode:
        raise RuntimeError('Incomplete collection')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['deploy', 'launch', 'status', 'collect'])
    globals()[parser.parse_args().action]()
