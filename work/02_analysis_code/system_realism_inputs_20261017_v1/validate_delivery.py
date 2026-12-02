"""Local static/source/data verification only; never execute a numerical worker."""
from pathlib import Path
import ast,hashlib,json,platform
ROOT=Path(__file__).resolve().parents[3]
CODE=ROOT/'work/02_analysis_code';DATA=ROOT/'work/04_results_and_datasets'
rows=[]
for name in ['system_realism_stage01_20261017_v1','system_realism_stage01_20261017_v2','system_realism_inputs_20261017_v1']:
    for path in (CODE/name).glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8-sig'))
        rows.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),syntax='passed'))
for name in ['system_realism_stage01_20261017_v1','system_realism_stage01_20261017_v2']:
    manifest=json.loads((DATA/name/'deployment_manifest.json').read_text())
    for path,digest in manifest['files'].items():
        prefix,rel=path.split('/',1)
        base=CODE/name if prefix=='code' else DATA/'system_realism_stage01_20261017_v1/frozen_snapshot'
        assert hashlib.sha256((base/rel).read_bytes()).hexdigest()==digest,(name,path)
materials=json.loads((DATA/'system_realism_inputs_20261017_v1/materials_manifest.json').read_text(encoding='utf-8'))
for item in materials['materials']:
    p=DATA/'system_realism_inputs_20261017_v1'/(item['name']+'.yml')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
result=dict(python=platform.python_version(),files=rows,deployed_sources_unchanged=True,material_raw_hashes_verified=True,
  numerical_workers_executed_locally=False,scientific_qualification='not conferred by this static validation')
(DATA/'system_realism_inputs_20261017_v1/delivery_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(dict(python_files=len(rows),deployed_sources_unchanged=True,material_hashes_verified=True)))
