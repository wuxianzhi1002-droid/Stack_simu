"""One bounded read-only connection: receipt, scheduler, and actual environment hashes."""
import json
from build import OUT, REMOTE, save
from preflight import query

if __name__ == '__main__':
    receipt = json.loads((OUT / 'smoke_submission.json').read_text())
    job = receipt['job_id']
    if not job.isdigit(): raise ValueError('Invalid receipt job ID')
    query(f'''set -e
source /etc/profile
test "$(whoami)" = scxm685
date -Is
cd {REMOTE}
test "$(cat smoke_submit_receipt.txt)" = {job}
timeout 12s sacct -X -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed
timeout 10s squeue -j {job} -o '%i|%T|%r' || true
cat environment_fast_v2.txt environment_fast_v2.sha256
stat -c '%s %n' environment_fast_v2.tar
if test -f ENVIRONMENT_READY; then echo ORIGINAL_ENV_READY; else echo ORIGINAL_ENV_NOT_CONFIRMED_READY; fi
''', 'receipt_environment_status', 50)
