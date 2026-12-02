"""Local source/entry/index integrity and honest execution-state snapshot."""
import ast
import datetime
import json
from pathlib import Path
from build import ROOT, HERE, OUT, sha, save

if __name__ == '__main__':
    indexed = (ROOT / 'wiki/05_CodeNotes/Analysis_Code_Function_Index.md').read_text(encoding='utf-8')
    records = {}
    for path in sorted(HERE.iterdir()):
        if not path.is_file(): continue
        if path.suffix == '.py': ast.parse(path.read_text(encoding='utf-8'))
        if path.name not in indexed: raise ValueError('Code index missing file: ' + path.name)
        records[path.name] = {'sha256': sha(path), 'syntax_checked': path.suffix == '.py'}
    deployment = json.loads((OUT / 'deployment_02.json').read_text())
    for relative, row in deployment['files'].items():
        if sha(row['local']) != row['sha256']: raise ValueError('Frozen source/input changed: ' + relative)
    for line in (OUT / 'fastenv_scripts_v2.sha256').read_text().splitlines():
        expected, relative = line.split('  ', 1)
        if sha(HERE / Path(relative).name) != expected: raise ValueError('Fast bootstrap changed')
    smoke = json.loads((OUT / 'smoke_readback_1718308.json').read_text())
    if not smoke['pass']: raise ValueError('New account smoke did not pass')
    state = {'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'pass': True,
             'local_code_files': records, 'frozen_deployment_sources_unchanged': True,
             'fastenv_entry_unchanged': True, 'new_account_smoke_job_id': '1718308',
             'new_account_smoke_readback_pass': True, 'queue_seconds': 3, 'runtime_seconds': 104,
             'timing_basis': 'sacct 2026-10-20 +08:00 Submit16:17:01 Start16:17:04 End16:18:48',
             'original_shared_venv_client_wait_timeout_seconds': 600,
             'original_shared_venv_remote_terminal_unknown_and_not_used': True,
             'fastenv_installer_returncode': json.loads((OUT / 'fastenv_install.json').read_text())['returncode'],
             'fullband_scientific_qualification': False, 'no_cleanup_or_GPU_cancellation_performed': True,
             'local_wait_origin_utc': '2026-10-20T07:56:00+00:00', 'local_wait_deadline_utc': '2026-10-20T08:56:00+00:00'}
    receipt = OUT / 'batch_submission_001.json'
    state['batch_receipt'] = json.loads(receipt.read_text()) if receipt.exists() else None
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    save(OUT / ('delivery_audit_' + stamp + '.json'), state)
    print(json.dumps({'pass': True, 'source_files': len(records), 'smoke_pass': True,
                      'batch_receipt': state['batch_receipt']}), flush=True)
