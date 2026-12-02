from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={
 'data/known.json':'1722b48397f22a5941a6f73de3a018a6c444ee4c08ec7c5b943b2dfba33136c8',
 'data/instrument.json':'854f9c2a1e10fc1ef9a1617a44a8c2a4f6ce347d7153eef35d55e392ee955e35',
 'data/instrument.npz':'3c15ddce53251c5a36708729d3dce70f4364cbfae9b57457134d719e3329e635',
 'data/reference_calibration.npz':'3e1870f80456ebb79b8b6b439f4a20eca3ba2126b25ede9f88de53593cd064ca',
 'data/observations_GH5.npz':'2381465add1c8b7dbabd3361bad88b9803aa86b9144f58386e47b9de0f679ceb',
 'data/observations_GH7.npz':'2c5419fa7e6b1aab77bf2d41cf86180f55b45666dece2a4c43325f148e29517f',
 'data/observations_GH9.npz':'8bb3275d18c5a729c635feacb0817b0bffe9da6705546bfde9316cfbee7f93d0'}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
files={}
for p in sorted(ROOT.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts or p.name in ('package_manifest.json','package.sha256'): continue
 rel=p.relative_to(ROOT).as_posix(); files[rel]=digest(p)
for rel,want in EXPECTED.items():
 if files.get(rel)!=want: raise SystemExit(f'input hash mismatch: {rel}: {files.get(rel)} != {want}')
obs={k.removeprefix('data/'):EXPECTED[k] for k in EXPECTED if k.startswith('data/observations_')}
manifest={'task':'TASK_M0_SEARCH_REPAIR_20261026_01','version':'oap_m0_search_stability_20261026_v2','files':files,'observations_sha256':obs,'code_files_sha256':{k:v for k,v in files.items() if k.startswith('code/') and k.endswith('.py')},'frozen_files_sha256':{k:v for k,v in files.items() if k.startswith('frozen/')},'support_inputs_sha256':{k:v for k,v in files.items() if k.startswith('data/') and not k.startswith('data/observations_')},'source_origins':{'M0 backend':'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/code/','frozen model':'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/frozen/','GH5 observation':'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v1/data/observations.npz','GH7 observation':'work/04_results_and_datasets/oap_input_uncertainty_transfer_20261025_v1/collection_01/observations_GH7.npz','GH9 observation':'work/02_analysis_code/oap_input_uncertainty_transfer_20261025_v4/data/observations_GH9.npz'},'truth_access':'none'}
(ROOT/'package_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
paths=sorted(files)+['package_manifest.json']
(ROOT/'package.sha256').write_text(''.join(f'{digest(ROOT/p)}  {p}\n' for p in paths),encoding='utf-8',newline='\n')
print('manifest files',len(files),'observations',len(obs),'package sha',digest(ROOT/'package_manifest.json'))