"""Read back an environment-failed predecessor; never grant scientific pass."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAME = 'system_realism_stage2_gpu_pilot_20261019_v1'
BASE = ROOT / 'work/04_results_and_datasets' / NAME
SHA = '4250181bbee9dd85c6067e0a8db30ae0373cfdab37ad460745346c235f89131e'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snapshot', type=Path, required=True)
    args = ap.parse_args()
    snapshot = args.snapshot.resolve()
    assert snapshot == (BASE / 'unpacked_20261019_130214').resolve()
    archive = BASE / 'full_archive_1714013_20261019_130214.tar'
    assert sha(archive) == SHA and archive.stat().st_size == 30720
    output = snapshot / 'output'
    assert not (snapshot / 'failure_readback.json').exists()
    failure = json.loads((output / 'failure.json').read_text())
    assert failure['job_id'] == '1714013' and failure['type'] == 'RuntimeError'
    assert 'cudaErrorNoDevice' in failure['message'] and 'no CPU fallback' in failure['message']
    started = json.loads((output / 'pilot_started.json').read_text())
    assert started['job_id'] == '1714013'
    assert not list(output.glob('*.npz')) and not (output / 'runtime.json').exists()
    assert not (output / 'pilot_report.json').exists()
    stdout = snapshot / 'stage2_1714013.out'
    stderr = snapshot / 'stage2_1714013.err'
    assert 'host=wqd10nbj01g1' in stdout.read_text()
    assert 'cudaErrorNoDevice' in stderr.read_text()
    environment = output / 'environment_1714013.txt'
    assert 'cupy-cuda12x==13.6.0' in environment.read_text().lower()
    verify = subprocess.run([sys.executable, str(HERE.parent / NAME / 'verify_pilot.py'),
                             '--snapshot', str(snapshot)], capture_output=True, timeout=30)
    (snapshot / 'failed_scientific_verify.stdout').write_bytes(verify.stdout)
    (snapshot / 'failed_scientific_verify.stderr').write_bytes(verify.stderr)
    assert verify.returncode != 0 and b'pilot_report.json' in verify.stderr
    state = dict(job_id='1714013', terminal_state='FAILED', exit_code='1:0', archive_sha256=SHA,
                 archive_bytes=30720, environment_failure_readback=True, scientific_pass=False,
                 scientific_points_completed=0, numerical_closure_executed=False,
                 failure=failure, root_cause='No CUDA device visible to process; node/allocation/env attribution unresolved',
                 retry_workaround='new version device probes; exclude this failed allocation node provisionally only',
                 source_sha256=sha(Path(__file__)), files={str(path.relative_to(snapshot)):sha(path) for path in
                    [output/'failure.json', output/'pilot_started.json', environment, stdout, stderr]},
                 prior_verify_returncode=verify.returncode)
    with (snapshot / 'failure_readback.json').open('x', encoding='utf-8') as stream:
        json.dump(state, stream, indent=2, allow_nan=False)
    print(json.dumps(state, indent=2))


if __name__ == '__main__':
    main()
