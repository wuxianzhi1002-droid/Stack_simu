"""Final pre-deployment package, preserving the first draft and original wait start."""
import json
import tarfile
from pathlib import Path
from build import HERE, OUT, SCIENCE, sha, save

if __name__ == '__main__':
    old = json.loads((OUT / 'deployment.json').read_text())
    rows = old['files']
    for rel, row in rows.items():
        current = sha(row['local'])
        if current != row['sha256'] and rel != 'code/ops.py':
            raise ValueError('Unexpected change since first draft: ' + rel)
        row['sha256'] = current
    rows['code/repack.py'] = {'local': str(Path(__file__).resolve()), 'sha256': sha(__file__)}
    old.update(draft_preserved='deployment.tar', local_wait_origin_utc='2026-10-20T07:56:00+00:00',
               local_wait_deadline_utc='2026-10-20T08:56:00+00:00',
               predeployment_change='retain original wait start across connection retries')
    save(OUT / 'deployment_02.json', old)
    checksum = OUT / 'code_02.sha256'
    with checksum.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(''.join(row['sha256'] + '  ' + rel + '\n' for rel, row in rows.items()
                             if rel.startswith(('code/', 'frozen_snapshot/'))))
    with tarfile.open(OUT / 'deployment_02.tar', 'x') as archive:
        for rel, row in rows.items():
            archive.add(row['local'], arcname=rel, recursive=False)
        archive.add(checksum, arcname='code.sha256', recursive=False)
        for name in ('smoke_data.sha256', 'offline_wheels.sha256'):
            archive.add(OUT / name, arcname=name, recursive=False)
    print(json.dumps({'files': len(rows), 'bytes': (OUT / 'deployment_02.tar').stat().st_size,
                      'original_wait_deadline': old['local_wait_deadline_utc']}), flush=True)
