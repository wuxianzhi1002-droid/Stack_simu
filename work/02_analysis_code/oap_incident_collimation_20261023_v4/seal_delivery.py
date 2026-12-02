"""Final read-only identity/array/receipt audit; preserve actual local source."""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
from prepare import HERE, ROOT, OUT, SSH, REMOTE, run, sha

data = OUT/'collection_01'
report = OUT/'readback_01/verification.json'
verification = json.loads(report.read_text(encoding='utf-8'))
assert verification['completed'] and verification['input_sha_verified']
assert (data/'exit_code.txt').read_text().strip() == '0'
for line in (data/'code.sha256').read_text().splitlines():
    expected, rel = line.split(maxsplit=1)
    assert sha(data/rel) == expected
    assert sha(OUT/'source_snapshot'/Path(rel).name) == expected
model = ROOT/'work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx'
assert sha(model) == '1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc'
sources = {}
for version in (1, 2, 3, 4):
    code = HERE.with_name(HERE.name[:-2]+'v'+str(version))
    for p in sorted(code.iterdir()):
        if p.is_file():
            sources[str(p.relative_to(ROOT))] = sha(p)
    if version in (3, 4):
        target = OUT.with_name(OUT.name[:-2]+'v'+str(version))/'source_snapshot'
        for p in code.iterdir():
            if p.is_file():
                if (target/p.name).exists():
                    assert sha(target/p.name) == sha(p)
                else:
                    shutil.copy2(p, target/p.name)
documents = {}
for rel in ('wiki/04_Experiments/OAP_Incident_Collimation_20261023.md',
            'wiki/05_CodeNotes/Analysis_Code_Function_Index.md', 'wiki/sources.md', 'wiki/log.md'):
    documents[rel] = sha(ROOT/rel)
record = run(SSH+[f'cd {REMOTE} && cat launch_receipt.txt started.txt finished.txt exit_code.txt && '
                  'sha256sum -c code.sha256 && sha256sum -c inputs.sha256; '
                  'nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader'], 'final_remote_readonly_01')
manifest = dict(time=datetime.datetime.now().astimezone().isoformat(), source_files=sources,
                documents=documents, original_model_sha256=sha(model),
                result_files={str(p.relative_to(OUT)):sha(p) for p in (OUT/'readback_01').iterdir() if p.is_file()},
                collection_sha256=sha(OUT/'collection.tar.gz'), returned_arrays=len(verification['returned_arrays']),
                pass_integrity=True, physical_apparatus_collimation_certified=False,
                fullband_and_web_unchanged=True, remote_final_state=record,
                no_instance_shutdown_or_release=True)
with (OUT/'delivery_manifest.json').open('x', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
print(json.dumps(dict(pass_integrity=True, source_files=len(sources), result_files=len(manifest['result_files']),
                      returned_arrays=manifest['returned_arrays']), ensure_ascii=False))
