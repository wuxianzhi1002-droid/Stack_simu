"""Reconcile one in-flight extraction; do not upload or extract a second copy."""
from pathlib import Path
import datetime as dt
import sys
import ops
import run_node_v3


def main():
    prior=ops.OUT/'deployment_hash_check_20261020_163419_562170.json'
    assert ops.read(prior)['returncode']=='UNKNOWN_TIMEOUT'
    assert not run_node_v3.RECEIPT.exists()
    sys.path.insert(0,str(ops.PRIOR))
    from foreground_wait_1h import WaitBudget,WaitLimitReached
    original=dt.datetime(2026,10,20,16,34,19,562170).astimezone()
    budget=WaitBudget(original.timestamp())
    ops.save(ops.OUT/'deployment_reconciliation_v4.json',dict(
        original_wait_started=original.isoformat(),
        deadline=(original+dt.timedelta(seconds=3600)).isoformat(),
        source_sha256=ops.sha(Path(__file__)),no_second_extraction=True,no_second_upload=True))
    try:
        while True:
            budget.check()
            _,text,_=ops.query(f'''set -e
date -Is
hostname
if test -f {ops.REMOTE}/PACKAGE_READY; then echo READY; exit 0; fi
if test -d /proc/3428191; then
 if test "$(readlink /proc/3428191/cwd)" = {ops.REMOTE}; then echo ORIGINAL_TAR_ACTIVE; exit 0; fi
fi
test "$(hostname)" = ln01
echo ORIGINAL_TAR_FINISHED
''','existing_extraction_state',timeout=budget.timeout(35))
            budget.check()
            if 'ORIGINAL_TAR_ACTIVE' in text:
                budget.pause();continue
            if 'ORIGINAL_TAR_FINISHED' in text:
                ops.query(f'''set -e
test "$(id -un)" = scxm685
cd {ops.REMOTE}
sha256sum -c package_hashes.sha256
printf '%s\n' '{ops.sha(ops.OUT/'bundle_manifest.json')}' > PACKAGE_READY_RECOVERED_V4
test ! -e PACKAGE_READY
cp PACKAGE_READY_RECOVERED_V4 PACKAGE_READY
''','completed_extraction_full_hash',timeout=budget.timeout(360))
            budget.check()
            run_node_v3.deploy()
            return
    except WaitLimitReached:
        ops.save(ops.OUT/'deployment_wait_limit_v4.json',
            dict(state='LOCAL_WAIT_LIMIT_REACHED',no_restart=True,no_submission=True))


if __name__=='__main__':main()
