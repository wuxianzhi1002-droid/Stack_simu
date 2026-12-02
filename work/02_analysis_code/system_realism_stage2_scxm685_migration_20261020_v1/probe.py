"""Read-only new-account probe; no model execution, upload or real sbatch."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'work/04_results_and_datasets' / HERE.name
SSH = ['ssh', '-T', '-F', 'C:/Users/wuxianzhi/paratera_config',
       '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
       '-o', 'ConnectTimeout=8', '-o', 'ServerAliveInterval=5',
       '-o', 'ServerAliveCountMax=2', 'Paratera-scxm685']


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    directory = OUT / ('probe_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    directory.mkdir(exist_ok=False)
    script = (HERE / 'probe_new.sh').read_bytes()
    command = SSH + ['bash -s']
    try:
        run = subprocess.run(command, input=script, capture_output=True, timeout=220)
        stdout, stderr, rc = run.stdout, run.stderr, run.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, rc = error.stdout or b'', error.stderr or b'', 'UNKNOWN_TIMEOUT'
    (directory / 'stdout.log').write_bytes(stdout)
    (directory / 'stderr.log').write_bytes(stderr)
    record = dict(command=command, returncode=rc, python=sys.version,
        working_directory=str(ROOT), source_sha256=sha(Path(__file__)),
        script_sha256=sha(HERE / 'probe_new.sh'), no_real_submission=True,
        timestamp=datetime.datetime.now().astimezone().isoformat())
    with (directory / 'probe.json').open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2, ensure_ascii=False)
    print(stdout.decode(errors='replace'), stderr.decode(errors='replace'), flush=True)
    print(json.dumps(record, ensure_ascii=False), flush=True)
    return 0 if rc == 0 else 1


if __name__ == '__main__': raise SystemExit(main())
