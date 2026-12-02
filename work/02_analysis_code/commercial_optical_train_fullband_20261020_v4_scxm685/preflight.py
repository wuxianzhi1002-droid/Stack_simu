"""Read-only new-account preflight; bounded calls and immutable local evidence."""
import datetime
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'work/04_results_and_datasets' / HERE.name
ALIAS = 'Paratera-scxm685'
SSH = ['ssh', '-n', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config',
       '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8',
       '-o', 'ServerAliveInterval=5', '-o', 'ServerAliveCountMax=2']


def query(command, label, limit=45):
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    stem = OUT / (label + '_' + stamp)
    try:
        result = subprocess.run(SSH + [ALIAS, command], capture_output=True, timeout=limit)
        rc, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as error:
        rc, stdout, stderr = 'UNKNOWN', error.stdout or b'', error.stderr or b''
    stem.with_suffix('.stdout').write_bytes(stdout)
    stem.with_suffix('.stderr').write_bytes(stderr)
    with stem.with_suffix('.json').open('x', encoding='utf-8') as stream:
        json.dump({'alias': ALIAS, 'time_utc': stamp, 'command': command,
                   'returncode': rc, 'numerical_work_executed': False}, stream, indent=2)
    print(stdout.decode(errors='replace'), flush=True)
    print(stderr.decode(errors='replace'), flush=True)
    if rc != 0:
        raise RuntimeError(f'{label}: failed/UNKNOWN; do not infer queue state or resubmit')
    return stdout.decode(errors='replace')


if __name__ == '__main__':
    query('''set -eu
test "$(whoami)" = scxm685
date -Is
whoami
hostname
pwd
id
df -h /data/home/scxm685
for candidate in /data/run01/scxm685 /vast/scxm685 /ssd/home/scxm685; do
    if test -d "$candidate"; then
        stat -c '%U %G %A %n' "$candidate"
        df -h "$candidate"
    fi
done
command -v quota || true
command -v lfs || true
timeout 10s quota -s || true
ls -ld /data /data/run01 /vast /ssd 2>/dev/null || true
''', 'identity_storage')
    query('''set -e
source /etc/profile
timeout 10s scontrol ping
timeout 12s sinfo -o '%P|%a|%l|%D|%G|%C'
timeout 10s squeue -u scxm685 -h -o '%i|%j|%T|%r'
timeout 12s sacctmgr -nP show assoc where user=scxm685 format=Cluster,Account,User,Partition,QOS,DefaultQOS,MaxSubmitJobs || true
module avail 2>&1
''', 'scheduler_modules', 60)
