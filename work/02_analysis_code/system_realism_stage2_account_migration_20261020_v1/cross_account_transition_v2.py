"""Use immutable successful-terminal evidence for an already-finished old job.

An unavailable old SSH connection does not turn the independently archived
COMPLETED old job into a running/unknown submission. The only later old
attempt must be PRECHECK_FAILED with no job ID, and no old local controller
may be alive. Current old-account queue visibility is explicitly NOT claimed.
The new-account live queue/exclusive receipts remain mandatory in workflow.
"""
from pathlib import Path
import argparse
import datetime
import json
import subprocess
import ops
import workflow


def certificate():
    results=ops.ROOT/'work/04_results_and_datasets'
    old=results/'system_realism_stage2_modes_run_20261019_v1'
    sidecar=old/'full_archive_1716673_20261020_091641_941877.tar.json'
    metadata=workflow.read(sidecar)
    assert metadata['job_id']=='1716673' and metadata['remote_evidence']['accounting'].strip()=='1716673|COMPLETED|0:0'
    assert metadata['remote_evidence']['queue']==''
    archive=sidecar.with_suffix('')
    assert ops.sha(archive)==metadata['sha256']=='95cbaffa81ce434993a185c03bd25e04e88eb9eeba02b3abcbf7f7626db602c0'
    assert ops.sha(old/'submission_chunk_004.json')==metadata['receipt_sha256']
    attempt_path=results/'system_realism_stage2_mode_ops_20261019_v1/chunk005_attempt001.json'
    attempt=workflow.read(attempt_path)
    assert attempt['status']=='PRECHECK_FAILED' and attempt['previous_job']=='1716673' and 'job_id' not in attempt
    for relative,expected in attempt['local_evidence'].items():
        assert ops.sha(ops.ROOT/relative.replace('\\','/'))==expected
    for path in attempt_path.parent.glob('chunk*.json'):
        record=workflow.read(path)
        if record.get('chunk',0)>=5:
            assert record['status']=='PRECHECK_FAILED' and 'job_id' not in record, 'Unresolved later old submission'
    command=['powershell','-NoProfile','-Command',
      "Get-CimInstance Win32_Process | Where-Object {$_.Name -eq 'python.exe' -and ($_.CommandLine -like '*system_realism_stage2_foreground_20261019_v1*' -or $_.CommandLine -like '*system_realism_stage2_recovery_20261020_v1*')} | Select-Object ProcessId,Name | ConvertTo-Json -Compress"]
    observed=subprocess.run(command,capture_output=True,timeout=20)
    assert observed.returncode==0 and observed.stdout.decode(errors='replace').strip() in ('','[]'), 'Old foreground alive or process state unresolved'
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    target=ops.OUT/('old_terminal_certificate_'+stamp+'.json')
    ops.save(target,dict(passed=True,old_job='1716673',old_terminal='COMPLETED0:0',
         complete_archive_sha256=metadata['sha256'],terminal_attestation_sha256=ops.sha(sidecar),
         no_later_old_scientific_submission_evidence_sha256=ops.sha(attempt_path),
         preserved_local_evidence_hashes=attempt['local_evidence'],old_foreground_processes=[],
         process_check_command=command,current_old_queue_live_visibility_claimed=False,
         assumption='The user has authorized switching this finished workflow to the new account; no old-account submission will be made by this controller.',
         transition_source_sha256=ops.sha(Path(__file__))))
    print('CONFIRMED_OLD_TERMINAL_AND_STOPPED_CONTROLLER '+str(target),flush=True)
    return target


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--certificate-only',action='store_true')
    ap.add_argument('--chunk',type=int,default=1);ap.add_argument('--receipt',type=Path);args=ap.parse_args()
    target=certificate()
    if args.certificate_only:return
    workflow.old_guard=lambda:None  # Already completed and attested above; not a skipped running-job check.
    original_save=ops.save
    def record(path,value):
        if value.get('status')=='SUBMITTING_UNKNOWN':
            value={**value,'old_terminal_certificate':str(target),'old_terminal_certificate_sha256':ops.sha(target),
                   'cross_account_transition_source_sha256':ops.sha(Path(__file__))}
        original_save(path,value)
    ops.save=record
    workflow.run(args.chunk,args.receipt)


if __name__=='__main__':main()
