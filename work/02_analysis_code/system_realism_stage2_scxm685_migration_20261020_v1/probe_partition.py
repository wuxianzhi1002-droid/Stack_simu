"""Exact permitted-partition test; no fallback and no real job."""
from pathlib import Path
import datetime
import json
import subprocess
import sys
import probe


def main():
    directory = probe.OUT / ('partition_probe_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    directory.mkdir(exist_ok=False)
    script = probe.HERE / 'probe_partition.sh'
    command = probe.SSH + ['bash -s']
    try:
        run = subprocess.run(command, input=script.read_bytes(), capture_output=True, timeout=160)
        stdout, stderr, rc = run.stdout, run.stderr, run.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, rc = error.stdout or b'', error.stderr or b'', 'UNKNOWN_TIMEOUT'
    (directory/'stdout.log').write_bytes(stdout)
    (directory/'stderr.log').write_bytes(stderr)
    record = dict(command=command, returncode=rc, python=sys.version,
        source_sha256=probe.sha(Path(__file__)), script_sha256=probe.sha(script),
        no_fallback=True, no_real_submission=True, timestamp=datetime.datetime.now().astimezone().isoformat())
    with (directory/'probe.json').open('x', encoding='utf-8') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
    print(stdout.decode(errors='replace'), stderr.decode(errors='replace'), flush=True)
    print(json.dumps(record, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
