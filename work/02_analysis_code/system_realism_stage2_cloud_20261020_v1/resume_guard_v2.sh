#!/usr/bin/env bash
# Add only scheduling guards; the frozen scientific entry and inputs are reused.
set -euo pipefail
ROOT=/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1
cd "$ROOT"
RUN=$1
MANIFEST=$2
[[ "$RUN" =~ ^[0-9]{14}$ ]]
[[ "$MANIFEST" == resume_002_manifest.json ]]
test ! -e "guard_$RUN.exit"
trap 'rc=$?; printf "%s\n" "$rc" > "guard_$RUN.exit"' EXIT
# Never unlink/replace this shared lock: other cloud workflows use the same inode.
exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock
flock -n 9
test "$(findmnt -n -o UUID -T "$ROOT")" = f6a39a1f-2c71-43c1-af42-23c865183f5d
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" = GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
python3 - "$MANIFEST" <<'PY'
from pathlib import Path
import hashlib,json,subprocess,sys
root=Path.cwd();m=json.loads(Path(sys.argv[1]).read_text())
assert m['previous_verified'] and m['completed_groups']==112 and m['mode_cache_entries']==4098
previous=m['previous_run']
assert int((root/f'run_{previous}.exit').read_text().strip())==0
assert json.loads((root/f'payload/output/cloud_finished_{previous}.json').read_text())['passed']
for name,expected in m['files'].items():
    path=root/name
    assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==expected, name
assert not list((root/'payload/output').glob('cloud_failure_*.json'))
assert not list((root/'payload/output').glob('failure_*.json'))
continuation=json.loads((root/'payload/output/continuation.json').read_text())
assert continuation['completed_groups']==112 and not continuation['all_groups_completed']
assert not continuation['failed_sampled_convergence']
actual=subprocess.check_output([str(root/'environment/bin/python'),'-m','pip','freeze'],text=True)
assert sorted(actual.splitlines())==sorted((root/'environment.freeze.txt').read_text().splitlines())
print('RESUME_PRECHECK_HASHES_PASSED',len(m['files']),flush=True)
PY
date -Is > "guard_$RUN.compute_started"
# 3550 + 10 s maximum, below the user's one-hour runtime ceiling.
timeout --signal=TERM --kill-after=10s 3550s bash run_cloud.sh "$RUN"
