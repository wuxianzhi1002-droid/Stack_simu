"""One guarded retry before sbatch; keep the original resource-wait deadline."""
from pathlib import Path
import datetime as dt
import sys
import ops
import run_node_v6


def main():
    assert not run_node_v6.RECEIPT.exists(),'Receipt exists: reconcile/status, never submit again'
    first=ops.OUT/'node_v6_submission_precheck_20261020_165055_839460.json'
    assert first.exists() and ops.read(first)['returncode']!=0
    sys.path.insert(0,str(ops.PRIOR))
    from foreground_wait_1h import WaitBudget,parse_utc
    anchor=parse_utc('2026-10-20T16:50:55.839460+08:00');budget=WaitBudget(anchor)
    deadline=dt.datetime.fromtimestamp(anchor+3600,dt.timezone.utc).isoformat()
    original_query,original_save=ops.query,ops.save
    ops.save(ops.OUT/('resource_wait_anchor_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json'),
        dict(original_started='2026-10-20T16:50:55.839460+08:00',deadline_utc=deadline,
             no_reset_on_retry=True,source_sha256=ops.sha(Path(__file__))))
    def query(script,label,timeout=60):
        return original_query(script,label,timeout=budget.timeout(timeout))
    def save(path,value):
        if value.get('status') in ('SUBMITTING_UNKNOWN','SUBMITTED'):
            if value['status']=='SUBMITTING_UNKNOWN':budget.check()
            value={**value,'wait_deadline_utc':deadline,
                   'original_resource_wait_started_utc':dt.datetime.fromtimestamp(anchor,dt.timezone.utc).isoformat(),
                   'wait_policy_source_sha256':ops.sha(Path(__file__))}
        original_save(path,value)
    ops.query,ops.save=query,save
    budget.check()
    run_node_v6.submit()


if __name__=='__main__':main()
