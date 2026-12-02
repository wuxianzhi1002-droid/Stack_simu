"""Explicit single continuation from a verified snapshot; no recurring scheduler."""
from pathlib import Path
import argparse
import datetime as dt
import json
import os
import re
import cloud_ops as ops


def paths(sequence):
    assert re.fullmatch(r'[0-9]{3}',sequence)
    return (ops.OUT/f'resume_{sequence}_manifest.json',
            ops.OUT/f'launch_authority_{sequence}.json',
            ops.OUT/f'cloud_run_{sequence}.receipt.json')


def prepare(sequence,snapshot_path,wait_anchor):
    manifest,authority,receipt=paths(sequence)
    assert not manifest.exists() and not authority.exists() and not receipt.exists()
    anchor=dt.datetime.fromisoformat(wait_anchor)
    assert anchor.tzinfo is not None
    assert 0<=(dt.datetime.now(dt.timezone.utc)-anchor).total_seconds()<3600
    ordinary=Path(snapshot_path).resolve()
    assert ordinary.is_relative_to(ops.OUT.resolve())
    snapshot=Path('\\\\?\\'+str(ordinary)) if os.name=='nt' else ordinary
    readback=json.loads((snapshot/'migration_readback.json').read_text())
    previous=readback['job_id'];assert previous.isdigit()
    assert readback['passed'] and readback['completed_groups']<150
    assert not readback['continuation']['failed_sampled_convergence']
    for name in [f'cloud_finished_{previous}.json',f'cloud_cpu_gpu_{previous}.json']:
        assert json.loads((snapshot/'output'/name).read_text())['passed']
    array_readback=json.loads((snapshot/'mode_readback.json').read_text())
    assert array_readback['all_shapes_inputs_hash_verified'] and array_readback['no_uninvestigated_execution_failure']
    assert array_readback['mode_cache_entries']==readback['mode_cache_entries']
    original=json.loads((ops.OUT/'cloud_manifest.json').read_text())
    files={'payload/'+name:digest for name,digest in original['files'].items()
           if name not in ('output/progress.json','output/continuation.json')}
    for path in (snapshot/'output').rglob('*'):
        if path.is_file():files['payload/output/'+path.relative_to(snapshot/'output').as_posix()]=ops.sha(path)
    for name in ['environment.freeze.txt','cuda_layout.json','cloud_manifest.json','seed_verified.json']:
        files[name]=ops.sha(snapshot/'cloud_metadata'/name)
    for name in ['run_cloud.sh','cloud_entry.py','cpu_gpu_control.py','resume_guard_v3.sh']:
        files[name]=ops.sha(ops.HERE/name)
    ops.save(manifest,dict(sequence=sequence,previous_run=previous,previous_verified=True,
        completed_groups=readback['completed_groups'],mode_cache_entries=readback['mode_cache_entries'],
        files=files,snapshot=str(ordinary),
        readback_sha256=ops.sha(snapshot/'migration_readback.json'),
        array_readback_sha256=ops.sha(snapshot/'mode_readback.json'),
        scientific_config_sha256=original['unchanged_scientific_config_sha256'],
        scientific_inputs_unchanged=True,precision='float64/complex128',
        maximum_runtime_seconds=3560,maximum_wait_seconds=3600,
        wait_authority_anchor_utc=anchor.isoformat(),automatic_next_chunk=False))
    print('VERIFIED_CONTINUATION_READY',readback['completed_groups'],readback['mode_cache_entries'],len(files),flush=True)


def launch(sequence):
    manifest,authority,receipt=paths(sequence)
    assert not authority.exists() and not receipt.exists(),'Reconcile persistent intent; do not retry blindly'
    m=json.loads(manifest.read_text());assert m['previous_verified']
    # Reuse an existing identical guard; never overwrite remote source.
    digest=ops.sha(ops.HERE/'resume_guard_v3.sh')
    exists=ops.query('resume_guard_v3_presence',f'cd {ops.REMOTE}\nif test -f resume_guard_v3.sh; then sha256sum resume_guard_v3.sh; fi\n').strip()
    if exists:assert exists.split()[0]==digest
    else:ops.upload(ops.HERE/'resume_guard_v3.sh','resume_guard_v3.sh')
    ops.upload(manifest,manifest.name)
    run=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H%M%S')
    ops.save(authority,dict(sequence=sequence,run_id=run,previous_run=m['previous_run'],
        status='INTENT_BEFORE_SSH',manifest_sha256=ops.sha(manifest),host=ops.HOST,root=ops.REMOTE,
        maximum_runtime_seconds=3560,maximum_wait_seconds=3600,
        wait_authority_anchor_utc=m['wait_authority_anchor_utc'],scheduler='none'))
    result=ops.query('launch_cloud_resume_'+sequence,f'''set -euo pipefail
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
test ! -e SCIENCE_LAUNCH_INTENT_{sequence}
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
flock -n /mnt/stack_simu_data/.stack_simu_gpu.lock true
bash -n resume_guard_v3.sh
(set -C; printf '%s\\n' '{run}' > SCIENCE_LAUNCH_INTENT_{sequence})
nohup bash resume_guard_v3.sh {run} {manifest.name} > run_{run}.stdout 2> run_{run}.stderr < /dev/null &
pid=$!
python3 -c 'import json,socket,time;json.dump(dict(run_id="{run}",pid=int("'"$pid"'"),host=socket.gethostname(),started_epoch=time.time(),scheduler="none",sequence="{sequence}",previous_run="{m['previous_run']}",shared_gpu_lock=True),open("run_{run}.receipt.json","x"),indent=2)'
cat run_{run}.receipt.json
''')
    ops.save(receipt,json.loads(result));print(result,flush=True)


def status(sequence):
    _,authority,receipt=paths(sequence)
    run=json.loads((receipt if receipt.exists() else authority).read_text())['run_id']
    print(ops.query('cloud_resume_'+sequence+'_status',f'''set -eu
cd {ops.REMOTE}
date -Is
cat run_{run}.receipt.json
for name in guard_{run}.exit run_{run}.exit; do if test -f "$name"; then echo "$name"; cat "$name"; fi; done
nvidia-smi --query-gpu=uuid,utilization.gpu,memory.used --format=csv,noheader
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
tail -n 5 run_{run}.stdout
tail -n 5 run_{run}.stderr
python3 - <<'PY'
from pathlib import Path
import json
out=Path('payload/output')
for name in ['cloud_cpu_gpu_{run}.json','migration_control_{run}.json','cloud_finished_{run}.json','cloud_failure_{run}.json','progress.json']:
    p=out/name
    if p.exists():print(name,p.read_text())
print('CLOSED_GROUPS',len(list((out/'groups').glob('*.json'))))
print('COMPLETE_CACHE',len(list((out/'mode_cache').glob('*/result.json'))))
PY
'''))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','launch','status'])
    p.add_argument('--sequence',required=True);p.add_argument('--snapshot');p.add_argument('--wait-anchor')
    a=p.parse_args()
    if a.action=='prepare':assert a.snapshot and a.wait_anchor;prepare(a.sequence,a.snapshot,a.wait_anchor)
    elif a.action=='launch':launch(a.sequence)
    else:status(a.sequence)
