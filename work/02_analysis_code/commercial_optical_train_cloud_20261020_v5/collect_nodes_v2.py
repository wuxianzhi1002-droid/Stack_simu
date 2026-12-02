"""Windows command-line-length recovery: stream explicit tar file list through stdin."""
import datetime
import json
import subprocess
import tarfile
from pathlib import Path
from collect_nodes import OUT, SSH, REMOTE, sha, save

if __name__ == '__main__':
    allow = json.loads((OUT / 'handoff_allowlist.json').read_text())
    paths = allow['paths']
    assert len(paths) == len(set(paths))
    for name in paths:
        assert not name.startswith(('/', '-')) and '..' not in Path(name).parts and '\n' not in name
    command = f'cd {REMOTE} && tar -czf - --no-recursion --verbatim-files-from -T -'
    archive = OUT / 'immutable_nodes_1718321_v2.tar.gz'
    with archive.open('xb') as stdout, (OUT / 'collection_v2.stderr').open('xb') as stderr:
        try:
            result = subprocess.run([arg for arg in SSH if arg != '-n'] + ['Paratera-scxm685', command],
                    input=('\n'.join(paths) + '\n').encode(), stdout=stdout, stderr=stderr, timeout=300)
            rc = result.returncode
        except subprocess.TimeoutExpired:
            rc = 'UNKNOWN_TIMEOUT'
    save(OUT / 'collection_v2.json', {'returncode': rc, 'command': command,
         'stdin_allowlist_sha256': sha(OUT / 'handoff_allowlist.json'), 'archive_sha256': sha(archive),
         'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'job_terminal_confirmed': False,
         'immutable_completed_node_snapshot': True, 'original_WinError206_archive_preserved': True,
         'old_job_modified': False})
    if rc != 0: raise SystemExit('Read-only collection failed/UNKNOWN; preserve archive')
    target = OUT / 'immutable_nodes_1718321_v2'
    target.mkdir(exist_ok=False)
    with tarfile.open(archive) as stream:
        members = stream.getmembers()
        assert len(members) == len(paths) and {member.name for member in members} == set(paths)
        for member in members:
            assert member.isfile() and not member.name.startswith('/') and '..' not in Path(member.name).parts
        stream.extractall(target, filter='data')
    print(json.dumps({'returncode': rc, 'bytes': archive.stat().st_size, 'members': len(paths),
                      'expected_nodes': len(allow['expected_nodes']), 'job_terminal_confirmed': False,
                      'local_snapshot': str(target)}), flush=True)
