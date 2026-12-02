"""Persist verified results and actual precheck failure; never claims new GPU data."""
from pathlib import Path
from collections import Counter
import datetime as dt
import json
import sys
import ops


def main():
    receipts=list(ops.OUT.glob('submission*.json'))
    assert not receipts,'A receipt appeared: reconcile instead of declaring no submission'
    snapshot=ops.ROOT/ops.CONFIG['previous_snapshot']
    report=ops.read(snapshot/'migration_readback.json')
    readback=ops.read(snapshot/'mode_readback.json')
    groups=readback['groups']
    controller=sorted(ops.OUT.glob('node_v6_submission_precheck_*.json'))
    assert len(controller)>=2
    evidence=[]
    for item in controller:
        stdout=item.with_suffix('.stdout')
        evidence.append(dict(metadata=str(item),metadata_sha256=ops.sha(item),
            returncode=ops.read(item)['returncode'],raw_stdout_sha256=ops.sha(stdout),
            observed_controller_down='mgt01 is DOWN' in stdout.read_text()))
    environment=sorted(ops.OUT.glob('build_packed_node_environment_*.json'))[-1]
    assert ops.read(environment)['returncode']==0
    summary=dict(
        state='PRECHECK_STOPPED_NO_REAL_SUBMISSION',
        actual_old_job='277286',actual_old_gpu='NVIDIA GeForce RTX 5090',
        actual_old_job_runtime_seconds=3332,previous_scientific_readback_passed=report['passed'],
        completed_groups=report['completed_groups'],total_groups=150,
        mode_cache_entries=report['mode_cache_entries'],orders=dict(Counter(g['order'] for g in groups)),
        q7_minus_q5_max_abs=max(g['mode_delta_max_abs'] for g in groups if g['order']==7),
        q9_final_convergence_not_completed=True,failures=report['continuation']['failed_sampled_convergence'],
        physical_csv=str(snapshot/'physical_results/actual_sample_reference_ratio.csv'),
        previous_snapshot=str(snapshot),previous_archive_sha256=ops.read(snapshot.parent/'collection.json')['archive_sha256'],
        new_account='scxm685@BSCC-N56R5',approved_partition='gpu_5090',
        new_environment_import_passed=True,environment_record=str(environment),
        environment_archive_sha256='514103fbdf66525797e254af015808dd8a4496a6c4748b87ba4ba435921f8d70',
        node_runtime_manifest_sha256=ops.sha(ops.OUT/'node_v6_runtime_manifest.json'),
        no_new_GPU_job_submitted=True,new_account_GPU_scientific_pass=False,
        controller_evidence=evidence,controller_and_resources_unknown=True,
        no_automation=True,no_account_fallback=True,no_automatic_resubmission=True,
        wait_anchor='2026-10-20T16:50:55.839460+08:00',maximum_wait_seconds=3600,
        all_current_local_sources={p.name:ops.sha(p) for p in ops.HERE.iterdir() if p.is_file()},
        original_driver_sha256=ops.sha(ops.PRIOR/'driver.py'),
        original_physical_config_sha256=ops.sha(ops.ROOT/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/config.json'),
        fullband_qualified=False,real_OAP_validated=False,experimental_precision_not_evaluated=True,
        random_seed=None,python=sys.version,timestamp=dt.datetime.now().astimezone().isoformat())
    ops.save(ops.OUT/'attempt_outcome_20261020_v1.json',summary)
    print(json.dumps({k:summary[k] for k in ['state','completed_groups','mode_cache_entries',
        'q7_minus_q5_max_abs','new_environment_import_passed','no_new_GPU_job_submitted',
        'new_account_GPU_scientific_pass']},ensure_ascii=False),flush=True)


if __name__=='__main__':main()
