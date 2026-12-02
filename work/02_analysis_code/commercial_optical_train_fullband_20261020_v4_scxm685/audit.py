"""Read every final bundle member, syntax-check, and preserve the draft checksum."""
import ast
import hashlib
import io
import json
import shutil
import tarfile
from build import HERE, OUT, V3, SCIENCE, sha, save

if __name__ == '__main__':
    record = json.loads((OUT / 'deployment_02.json').read_text())
    files = record['files']
    for rel, row in files.items():
        if sha(row['local']) != row['sha256']:
            raise ValueError('Local final manifest changed: ' + rel)
        if rel.endswith('.py'):
            ast.parse(__import__('pathlib').Path(row['local']).read_text(encoding='utf-8'))
    for name in SCIENCE:
        if sha(HERE / name) != sha(V3 / name):
            raise ValueError('Science changed: ' + name)
    count = 0
    with tarfile.open(OUT / 'deployment_02.tar') as archive:
        expected = {**{rel: row['sha256'] for rel, row in files.items()},
                    'code.sha256': sha(OUT / 'code_02.sha256'),
                    'smoke_data.sha256': sha(OUT / 'smoke_data.sha256'),
                    'offline_wheels.sha256': sha(OUT / 'offline_wheels.sha256')}
        members = archive.getmembers()
        if len(members) != len(expected) or {m.name for m in members} != set(expected):
            raise ValueError('Archive member set differs from explicit allowlist')
        for member in members:
            if not member.isfile() or hashlib.sha256(archive.extractfile(member).read()).hexdigest() != expected[member.name]:
                raise ValueError('Archived bytes differ: ' + member.name)
            count += 1
    # This is a generated checksum artifact, not a source or running-code edit.
    # Preserve the draft, then promote the verified final checksum for ops receipts.
    draft = OUT / 'code_draft_01.sha256'
    if draft.exists():
        raise FileExistsError('Already promoted; do not repeat')
    shutil.copy2(OUT / 'code.sha256', draft)
    shutil.copyfile(OUT / 'code_02.sha256', OUT / 'code.sha256')
    state = {'pass': True, 'archive_members_verified': count, 'science_files_byte_identical': list(SCIENCE),
             'final_archive_sha256': sha(OUT / 'deployment_02.tar'), 'final_code_sha256': sha(OUT / 'code.sha256'),
             'draft_checksum_preserved': str(draft), 'checks_do_not_execute_physics': True}
    save(OUT / 'local_audit.json', state)
    print(json.dumps(state), flush=True)
