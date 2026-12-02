#!/usr/bin/env bash
# Scheduling only: unchanged scientific runner and configuration.
set -euo pipefail
cd /mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
RUN=$1
MANIFEST=$2
[[ "$RUN" =~ ^[0-9]{14}$ ]]
[[ "$MANIFEST" =~ ^resume_[0-9]{3}_manifest.json$ ]]
test ! -e "guard_$RUN.exit"
trap 'rc=$?; printf "%s\n" "$rc" > "guard_$RUN.exit"' EXIT
exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9
test "$(findmnt -n -o UUID -T .)" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
python3 - "$MANIFEST" <<'PY'
from pathlib import Path
import hashlib,json,subprocess,sys
root=Path.cwd();m=json.loads(Path(sys.argv[1]).read_text())
assert m['previous_verified'] and m['completed_groups']>=106 and m['mode_cache_entries']>=3530
previous=m['previous_run'];out=root/'payload/output'
assert int((root/f'run_{previous}.exit').read_text().strip())==0
assert int((root/f'guard_{previous}.exit').read_text().strip())==0
assert json.loads((out/f'cloud_finished_{previous}.json').read_text())['passed']
for name,expected in m['files'].items():
    path=root/name
    assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==expected,name
assert not list(out.glob('cloud_failure_*.json')) and not list(out.glob('failure_*.json'))
continuation=json.loads((out/'continuation.json').read_text())
assert continuation['job_id']==previous and continuation['completed_groups']==m['completed_groups']
assert not continuation['all_groups_completed'] and not continuation['failed_sampled_convergence']
assert len(list((out/'mode_cache').glob('*/result.json')))==m['mode_cache_entries']
actual=subprocess.check_output([str(root/'environment/bin/python'),'-m','pip','freeze'],text=True)
assert sorted(actual.splitlines())==sorted((root/'environment.freeze.txt').read_text().splitlines())
print('RESUME_PRECHECK_HASHES_PASSED',len(m['files']),flush=True)
PY
date -Is > "guard_$RUN.compute_started"
timeout --signal=TERM --kill-after=10s 3550s bash run_cloud.sh "$RUN"
