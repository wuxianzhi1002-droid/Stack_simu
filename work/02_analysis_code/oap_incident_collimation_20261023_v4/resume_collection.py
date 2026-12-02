"""Hash-check partial prefix, bounded binary chunks, no optical rerun."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
from prepare import OUT, REMOTE, SSH, sha

deadline = datetime.datetime.fromisoformat('2026-10-23T23:52:00+08:00').timestamp()
archive = OUT/'collection.tar.gz'
expected = json.loads((OUT/'collect_pack.json').read_text(encoding='utf-8'))['stdout'].split()[0]
remote_file = REMOTE+'/collection.tar.gz'
log = []


def remote(command, timeout=30):
    p = subprocess.run(SSH+[command], capture_output=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors='replace'))
    return p.stdout


size = int(remote('stat -c %s '+remote_file).decode().strip())
offset = archive.stat().st_size
assert 0 <= offset <= size
if offset:
    prefix = remote(f'head -c {offset} {remote_file} | sha256sum').decode().split()[0]
    assert sha(archive) == prefix, 'Partial prefix mismatch: preserve without overwriting'
with archive.open('ab') as target:
    while offset < size:
        if datetime.datetime.now().astimezone().timestamp() >= deadline:
            raise TimeoutError('Original one-hour deadline, no reset')
        remaining = min(16*1024*1024, size-offset)
        # GNU dd skip_bytes/count_bytes avoids modifying remote files.
        data = remote(f'dd if={remote_file} bs=1048576 skip={offset} count={remaining} iflag=skip_bytes,count_bytes status=none', 35)
        assert len(data) == remaining
        target.write(data)
        target.flush()
        log.append(dict(offset=offset, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        offset += len(data)
        (OUT/'resume_progress.json').write_text(json.dumps(dict(total=size, downloaded=offset, chunks=log), indent=2))
        print(json.dumps(dict(downloaded=offset, total=size)), flush=True)
assert sha(archive) == expected
dest = OUT/'collection_01'
dest.mkdir(exist_ok=False)
with tarfile.open(archive) as tar:
    for member in tar.getmembers():
        assert (dest/member.name).resolve().is_relative_to(dest.resolve()) and not member.issym() and not member.islnk()
    tar.extractall(dest)
with (OUT/'collection_verified.json').open('x') as f:
    json.dump(dict(sha256=expected, pass_archive=True, resumed=True, bytes=size, chunks=log), f, indent=2)
print('Complete archive SHA verified and extracted')
