"""Read-only, public-key-only inventory of the explicitly approved cloud host."""
import datetime as dt
import hashlib
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / 'work/04_results_and_datasets' / HERE.name
TARGET = 'ubuntu@111.14.140.117'
SSH = ['ssh', '-p', '22', '-o', 'BatchMode=yes', '-o',
       'PreferredAuthentications=publickey', '-o', 'PasswordAuthentication=no',
       '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=8',
       '-o', 'ServerAliveInterval=10', '-o', 'ServerAliveCountMax=2', TARGET]

def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    result = RESULTS / ('probe_' + stamp)
    result.mkdir(parents=True, exist_ok=False)
    script = HERE / 'probe_host.sh'
    command = SSH + ['bash', '-s']
    meta = {'started_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
            'command': command, 'script_sha256': hashlib.sha256(script.read_bytes()).hexdigest(),
            'read_only': True, 'timeout_seconds': 55}
    try:
        proc = subprocess.run(command, input=script.read_bytes(), capture_output=True, timeout=55)
        (result / 'stdout.txt').write_bytes(proc.stdout)
        (result / 'stderr.txt').write_bytes(proc.stderr)
        meta['returncode'] = proc.returncode
    except subprocess.TimeoutExpired as exc:
        (result / 'stdout.txt').write_bytes(exc.stdout or b'')
        (result / 'stderr.txt').write_bytes(exc.stderr or b'')
        meta['returncode'] = 'TIMEOUT_UNKNOWN'
    meta['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    (result / 'probe.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    print(result)
    print((result / 'stdout.txt').read_text(encoding='utf-8', errors='replace'))
    print((result / 'stderr.txt').read_text(encoding='utf-8', errors='replace'))

if __name__ == '__main__':
    main()
