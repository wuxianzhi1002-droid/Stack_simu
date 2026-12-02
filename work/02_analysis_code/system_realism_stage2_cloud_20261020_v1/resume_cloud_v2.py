"""One explicit continuation, after terminal array readback; never creates a timer."""
from pathlib import Path
import argparse
import datetime as dt
import importlib.util
import json
import os
import shlex
import cloud_ops as ops

PREVIOUS = '20261020124417'
SNAPSHOT = ops.OUT/'collection_20261020124417_20261020T143827Z/unpacked'
MANIFEST = ops.OUT/'resume_002_manifest.json'
RECEIPT = ops.OUT/'cloud_run_002.receipt.json'


def prepare():
    snapshot=Path('\\\\?\\'+str(SNAPSHOT.resolve())) if os.name=='nt' else SNAPSHOT
    readback=json.loads((snapshot/'migration_readback.json').read_text())
    assert readback['passed'] and readback['job_id']==PREVIOUS
    assert (readback['completed_groups'],readback['mode_cache_entries'])==(112,4098)
    assert not readback['continuation']['failed_sampled_convergence']
    assert json.loads((snapshot/'output'/f'cloud_finished_{PREVIOUS}.json').read_text())['passed']
    assert json.loads((snapshot/'output'/f'cloud_cpu_gpu_{PREVIOUS}.json').read_text())['passed']
    # Export actual 560 ROI rows using the unchanged original physical analysis.
    analysis=ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py'
    if not (snapshot/'physical_results').exists():
        spec=importlib.util.spec_from_file_location('original_terminal_analysis',analysis)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        groups=[json.loads(p.read_text()) for p in sorted((snapshot/'output/groups').glob('*.json'))]
        assert len(groups)==112
        module.analyze(snapshot,groups,readback)
    original=json.loads((ops.OUT/'cloud_manifest.json').read_text())
    files={'payload/'+name:digest for name,digest in original['files'].items()
           if name not in ('output/progress.json','output/continuation.json')}
    # The verified terminal snapshot supersedes old output hashes, never inputs.
    for path in (snapshot/'output').rglob('*'):
        if path.is_file():files['payload/output/'+path.relative_to(snapshot/'output').as_posix()]=ops.sha(path)
    for name in ['environment.freeze.txt','cuda_layout.json','cloud_manifest.json','seed_verified.json']:
        files[name]=ops.sha(snapshot/'cloud_metadata'/name)
    for name in ['run_cloud.sh','cloud_entry.py','cpu_gpu_control.py']:
        files[name]=ops.sha(ops.HERE/name)
    files['resume_guard_v2.sh']=ops.sha(ops.HERE/'resume_guard_v2.sh')
    ops.save(MANIFEST,dict(previous_run=PREVIOUS,previous_verified=True,completed_groups=112,
        mode_cache_entries=4098,files=files,snapshot=str(SNAPSHOT),
        readback_sha256=ops.sha(snapshot/'migration_readback.json'),
        original_array_verifier_sha256=ops.sha(ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/verify_modes.py'),
        physical_analysis_sha256=ops.sha(analysis),precision='float64/complex128',
        scientific_inputs_unchanged=True,maximum_runtime_seconds=3560,maximum_wait_seconds=3600,
        wait_authority_anchor_utc='2026-10-20T14:37:57+00:00',automatic_next_chunk=False))
    print('LOCAL_TERMINAL_112_GROUPS_READY',len(files),flush=True)


def launch():
    authority=ops.OUT/'launch_authority_002.json'
    assert not authority.exists() and not RECEIPT.exists(),'Reconcile existing intent; no blind retries'
    manifest=json.loads(MANIFEST.read_text());assert manifest['previous_verified']
    ops.upload(ops.HERE/'resume_guard_v2.sh','resume_guard_v2.sh')
    ops.upload(MANIFEST,'resume_002_manifest.json')
    run=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H%M%S')
    ops.save(authority,dict(run_id=run,previous_run=PREVIOUS,status='INTENT_BEFORE_SSH',
        manifest_sha256=ops.sha(MANIFEST),host=ops.HOST,root=ops.REMOTE,scheduler='none',
        maximum_runtime_seconds=3560,maximum_wait_seconds=3600,
        wait_authority_anchor_utc=manifest['wait_authority_anchor_utc']))
    result=ops.query('launch_cloud_resume_002',f'''set -euo pipefail
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
test ! -e SCIENCE_LAUNCH_INTENT_002
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
flock -n /mnt/stack_simu_data/.stack_simu_gpu.lock true
bash -n resume_guard_v2.sh
(set -C; printf '%s\\n' '{run}' > SCIENCE_LAUNCH_INTENT_002)
nohup bash resume_guard_v2.sh {run} resume_002_manifest.json > run_{run}.stdout 2> run_{run}.stderr < /dev/null &
pid=$!
python3 -c 'import json,socket,time;json.dump(dict(run_id="{run}",pid=int("'"$pid"'"),host=socket.gethostname(),started_epoch=time.time(),scheduler="none",previous_run="{PREVIOUS}",shared_gpu_lock=True),open("run_{run}.receipt.json","x"),indent=2)'
cat run_{run}.receipt.json
''')
    ops.save(RECEIPT,json.loads(result));print(result,flush=True)


def status():
    # If SSH launch returned UNKNOWN, read the persisted intent before any retry.
    source=RECEIPT if RECEIPT.exists() else ops.OUT/'launch_authority_002.json'
    run=json.loads(source.read_text())['run_id']
    print(ops.query('cloud_resume_002_status',f'''set -eu
cd {ops.REMOTE}
date -Is
cat run_{run}.receipt.json
for name in guard_{run}.exit run_{run}.exit; do if test -f "$name"; then echo "$name"; cat "$name"; fi; done
nvidia-smi --query-gpu=uuid,utilization.gpu,memory.used --format=csv,noheader
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
tail -n 6 run_{run}.stdout
tail -n 8 run_{run}.stderr
python3 - <<'PY'
from pathlib import Path
import json
out=Path('payload/output')
for name in ['cloud_cpu_gpu_{run}.json','migration_control_{run}.json','cloud_finished_{run}.json','cloud_failure_{run}.json','progress.json','continuation.json']:
    p=out/name
    if p.exists():print(name,p.read_text())
print('CLOSED_GROUPS',len(list((out/'groups').glob('*.json'))))
print('COMPLETE_CACHE',len(list((out/'mode_cache').glob('*/result.json'))))
PY
'''))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','launch','status'])
    {'prepare':prepare,'launch':launch,'status':status}[parser.parse_args().action]()
