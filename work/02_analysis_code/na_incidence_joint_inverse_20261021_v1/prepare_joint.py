"""Local immutable allowlist, no truth gap/films or old inverse solution uploaded."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
PREVIOUS = ROOT/'work/04_results_and_datasets/na_incidence_validation_20261021_v2'
SOURCE = HERE.parent/'na_incidence_validation_20261021_v2'
import sys
sys.path.insert(0, str(SOURCE))
import cloud_ops as previous_ops
REMOTE = '/mnt/stack_simu_data/'+HERE.name
OLD = previous_ops.OLD


def query(label, script, timeout=55):
    import datetime as dt
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target = OUT/(label+'_'+stamp); target.mkdir(parents=True)
    (target/'request.sh').write_text(script, encoding='utf-8')
    result = subprocess.run(previous_ops.transport.ssh()+['bash', '-s'],
        input=script.encode(), capture_output=True, timeout=timeout)
    (target/'stdout.txt').write_bytes(result.stdout); (target/'stderr.txt').write_bytes(result.stderr)
    (target/'record.json').write_text(json.dumps(dict(returncode=result.returncode, timestamp=stamp)))
    print(result.stdout.decode(errors='replace'), flush=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace'))
    return result.stdout


def deploy():
    OUT.mkdir(exist_ok=False)
    bundle = OUT/'bundle'; bundle.mkdir(); (bundle/'frozen').mkdir(); (bundle/'data').mkdir()
    for name in ['joint_backend.py', 'fit_joint.py', 'run_joint.py', 'prepare_joint.py', 'readback_joint.py']:
        ast.parse((HERE/name).read_text()); shutil.copy2(HERE/name, bundle/name)
    shutil.copy2(SOURCE/'angular_model.py', bundle/'angular_model.py')
    for name in ['interfaces.py', 'source_bridge.py']:
        shutil.copy2(PREVIOUS/'bundle/frozen'/name, bundle/'frozen'/name)
    for name in ['instrument.json', 'instrument.npz', 'na0_chief0.npz', 'na0.005_chief0.npz',
                 'na0_chief0.1.npz', 'na0.005_chief0.1.npz']:
        source = PREVIOUS/('unpacked/data' if name.startswith('instrument') else 'unpacked/output')/name
        shutil.copy2(source, bundle/'data'/name)
    config = json.loads((SOURCE/'config.json').read_text())
    for key in ['fit_unknowns', 'fit_known', 'fit_bounds_gap_um', 'fit_seed', 'fit_de_popsize',
                'fit_de_maxiter', 'fit_local_max_nfev', 'fit_fd_gap_um', 'qualification_boundary']:
        config.pop(key, None)
    config.update(version=HERE.name, azimuth_order=8, unknowns=['gap_um','hsq_nm','pss_nm','soc_nm','tio2_nm'],
        known='illumination NA, chief direction, nominal materials and instrument',
        inverse='bounds-only priors, fresh GPU DE popsize8/16 generations and 2 local starts/50nfev',
        quadrature='q4 phi8 only after q8 phi16 independent bound-point full-axis gate')
    (bundle/'config.json').write_text(json.dumps(config, indent=2))
    script = (SOURCE/'run_cloud.sh').read_text().replace('na_incidence_validation_20261021_v2', HERE.name)
    script = script.replace('3540s', '2800s').replace(' run.py', ' run_joint.py')
    (bundle/'run_cloud.sh').write_text(script, newline='\n')
    files = {str(p.relative_to(bundle)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in bundle.rglob('*') if p.is_file()}
    (bundle/'manifest.json').write_text(json.dumps(files, indent=2))
    archive = OUT/'bundle.tar.gz'
    with tarfile.open(archive, 'x:gz') as tar:
        for p in bundle.rglob('*'):
            if p.is_file(): tar.add(p, arcname=str(p.relative_to(bundle)))
    query('deploy_directory', 'set -e\ntest ! -e '+REMOTE+'\nsudo -n mkdir '+REMOTE+'\nsudo -n chown ubuntu:ubuntu '+REMOTE+'\n')
    with archive.open('rb') as stream:
        result = subprocess.run(previous_ops.transport.ssh()+['set -C; cat > '+REMOTE+'/bundle.tar.gz'],
            stdin=stream, capture_output=True, timeout=120)
    if result.returncode: raise RuntimeError('Upload failed; reconcile before retry')
    query('verify', 'set -e\ncd '+REMOTE+'\nprintf "%s  %s\\n" '+hashlib.sha256(archive.read_bytes()).hexdigest()+
        ' bundle.tar.gz | sha256sum -c -\ntar -xzf bundle.tar.gz\n'+OLD+'/environment/bin/python - <<\'PY\'\n'
        'import json,pathlib,hashlib\np=pathlib.Path(".");m=json.loads((p/"manifest.json").read_text())\n'
        'assert all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in m.items())\nprint("VERIFIED",len(m))\nPY\n')
    # Prior job must be terminal. No new worker if a previous launch is uncertain.
    result = query('launch', 'set -e\ntest "$(cat /mnt/stack_simu_data/na_incidence_validation_20261021_v2/run.exit)" = 0\n'
        'cd '+REMOTE+'\ntest ! -e LAUNCH_INTENT\nset -C; date -Is > LAUNCH_INTENT\n'
        'nohup bash run_cloud.sh > run.stdout 2> run.stderr < /dev/null &\npid=$!\necho "$pid" > run.pid\necho "PID=$pid"\n')
    (OUT/'launch_receipt.json').write_text(json.dumps(dict(remote=REMOTE, stdout=result.decode(),
        bundle_sha256=hashlib.sha256(archive.read_bytes()).hexdigest()), indent=2))


def status():
    query('status', 'cd '+REMOTE+'\ndate -Is\ncat run.pid\nif test -f run.exit; then echo EXIT; cat run.exit; fi\n'
        'tail -5 run.stdout\ntail -10 run.stderr\nnvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader\n')


def collect():
    query('archive', 'set -e\ncd '+REMOTE+'\ntest -f run.exit\ntest ! -e results.tar.gz\n'
        'tar -czf results.tar.gz output run.stdout run.stderr run.exit run.pid manifest.json\nsha256sum results.tar.gz\n')
    target = OUT/'results.tar.gz'
    with target.open('xb') as stream:
        result = subprocess.run(previous_ops.transport.ssh()+['cat '+REMOTE+'/results.tar.gz'],
            stdout=stream, stderr=subprocess.PIPE, timeout=120)
    assert result.returncode == 0
    (OUT/'collection.json').write_text(json.dumps(dict(bytes=target.stat().st_size,
        sha256=hashlib.sha256(target.read_bytes()).hexdigest()), indent=2))


if __name__ == '__main__':
    globals()[sys.argv[1]]()
