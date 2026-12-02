"""First one-hour fullband block, after terminal and full-array smoke readback."""
import argparse
import datetime
import json
from build import OUT, REMOTE, ROOT, sha, save
from preflight import query

RECEIPT = 'batch_submission_001.json'
EXPORT = 'ALL,JOB_MODE=batch,INPUT_CHECKSUMS=full_input_01.sha256,INPUT_MANIFEST=data/inputs_initial_01.json,FINALIZE=0'
ENTRY = f'--job-name=commercial-v4-batch001 --export={EXPORT} code/remote_batch_fastenv_v2.sbatch'


def gate():
    smoke = json.loads((OUT / 'smoke_submission.json').read_text())
    job = smoke['job_id']
    verification = json.loads((OUT / f'smoke_readback_{job}.json').read_text())
    collection = OUT / f'smoke_job_{job}'
    terminal = json.loads((collection / 'collection.json').read_text())['terminal']
    actual = collection / f'output/job_{job}/GPU_reference.npz'
    if terminal != [job, 'COMPLETED', '0:0'] or not verification['pass'] or verification['job_id'] != job:
        raise ValueError('Prior terminal/CPU-GPU gate not passed')
    if sha(actual) != verification['GPU_reference_sha256']:
        raise ValueError('Collected smoke array changed')
    cpu = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/cpu_smoke_01/reference.npz'
    if sha(cpu) != verification['CPU_reference_sha256']:
        raise ValueError('Original CPU reference changed')
    return job, verification


def submit():
    receipt = OUT / RECEIPT
    if receipt.exists(): raise RuntimeError('Existing/UNKNOWN batch receipt: reconcile before any retry')
    job, verification = gate()
    raw = query(f'source /etc/profile; timeout 10s sacct -X -j {job} -n -P -o JobID,State,ExitCode', 'batch_prior_terminal')
    if raw.strip() != f'{job}|COMPLETED|0:0': raise RuntimeError('Prior job no longer confirmed terminal')
    active = query('source /etc/profile; timeout 10s squeue -u scxm685 -h -o "%i|%j|%T"', 'batch_active_pre_submit')
    if active.strip(): raise RuntimeError('Another account job active: preserve serial order')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_FAST_02_READY && sha256sum -c code.sha256 && '
          'sha256sum -c fastenv_scripts_v2.sha256 && sha256sum -c environment_fast_v2.sha256 && '
          'sha256sum -c full_input_01.sha256', 'batch_final_hashes', 120)
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only {ENTRY}', 'batch_exact_test_only')
    state = {'status': 'SUBMITTING_UNKNOWN', 'alias': 'Paratera-scxm685', 'remote': REMOTE,
             'account': 'scxm685', 'partition': 'gpu_5090', 'gpus': 1, 'cpus': 8, 'time_limit': '01:00:00',
             'mode': 'batch', 'entry': ENTRY, 'environment': 'fastenv_v2', 'soft_compute_budget_seconds': 3180,
             'previous_smoke_job_id': job, 'smoke_readback_sha256': sha(OUT / f'smoke_readback_{job}.json'),
             'code_checksums_sha256': sha(OUT / 'code_02.sha256'),
             'additional_checksums_sha256': sha(OUT / 'fastenv_scripts_v2.sha256'),
             'input_checksums_sha256': sha(OUT / 'full_input_01.sha256'),
             'input_manifest_sha256': sha(OUT / 'inputs_initial_01.json'), 'wavelengths': 93,
             'requested_wavelength_order_groups': 189, 'finalize_requested': False,
             'submission_record_created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'local_wait_origin_utc': '2026-10-20T07:56:00+00:00', 'local_wait_deadline_utc': '2026-10-20T08:56:00+00:00',
             'local_wait_limit_seconds': 3600, 'no_automatic_cancel_or_retry': True}
    save(receipt, state)
    raw = query(f'source /etc/profile; cd {REMOTE} && test ! -e batch_submit_001_receipt.txt && '
                f'set -o pipefail && sbatch --parsable {ENTRY} | tee batch_submit_001_receipt.txt', 'batch_real_submit')
    new_job = raw.strip().split(';')[0]
    if not new_job.isdigit(): raise RuntimeError('UNKNOWN response: reconcile remote receipt; never duplicate')
    state.update(status='SUBMITTED', job_id=new_job)
    receipt.write_text(json.dumps(state, indent=2), encoding='utf-8')
    print(json.dumps(state), flush=True)


def status():
    state = json.loads((OUT / RECEIPT).read_text())
    job = state['job_id']
    query(f'source /etc/profile; timeout 12s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; '
          f'timeout 10s squeue -j {job} -o "%i|%T|%r"; cd {REMOTE}; '
          f'if test -f commercial_{job}.out; then tail -c 4500 commercial_{job}.out commercial_{job}.err; fi; '
          f'if test -f output/continuation_{job}.json; then cat output/continuation_{job}.json; fi', 'batch_status')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('submit', 'status'))
    args = parser.parse_args()
    {'submit': submit, 'status': status}[args.action]()
