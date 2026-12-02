"""Seal local sources, deployment identity, UI proof, and terminal receipts only."""
import json,urllib.request
from settings import *
target=OUT/'handoff_01';target.mkdir()
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(route):return json.load(opener.open('http://127.0.0.1:8769'+route,timeout=35))
assert not get('/api/gpu/active')['jobs']
assert get('/api/status')['kernel_version']==VERSION and get('/api/gpu/readiness')['ready']
deployment=json.loads((OUT/'deployment.json').read_text())
for name,digest in deployment['files'].items():
    assert sha(OUT/'bundle'/name)==digest
    if name.startswith('code/') and (HERE/name[5:]).is_file():assert sha(HERE/name[5:])==digest,name
record={'time':now(),'status':get('/api/status'),'ready':True,'no_active_web_jobs':True,
        'deployment':deployment,'code_sha256_file_sha256':sha(OUT/'bundle/code.sha256'),
        'local_sources':{str(p.relative_to(ROOT)):sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts},
        'verification':{},'wiki':{},'launcher_sha256':sha(ROOT/'work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/start.cmd')}
for name in ['contract_test_01.json','delivery_audit_01.json','delivery_audit_02.json','ui_proof_01.jpg','ui_proof_defaults_02.jpg','qualification_collection_01/output/qualification.json']:
    record['verification'][name]=sha(OUT/name)
for name in ['wiki/05_CodeNotes/Optical_Web_Cloud_OAP_8769_20261021.md','wiki/05_CodeNotes/Analysis_Code_Function_Index.md','wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md','wiki/sources.md','wiki/log.md']:
    record['wiki'][name]=sha(ROOT/name)
for job in OUT.glob('cloud_*'):
    if not (job/'job.json').exists():continue
    data=json.loads((job/'job.json').read_text())
    if not data.get('test_only'):assert data['state']=='done',data
save(target/'manifest.json',record)
print(json.dumps({'sealed':str(target),'frozen_deployed_sources_unchanged':True,'ready':True,'active_jobs':0},indent=2))
