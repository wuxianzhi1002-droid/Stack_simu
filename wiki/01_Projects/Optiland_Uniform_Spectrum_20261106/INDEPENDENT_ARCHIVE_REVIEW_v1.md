# 均匀输入最终归档审查

只读递归核对新旧清单引用文件的hash与大小，核对均匀输入CSV和关键结果未变；不运行光学或科学前向模型。项目Python环境、仓库根目录。

```python
from pathlib import Path
import json,hashlib,ast,sys,importlib.metadata
repo=Path.cwd().resolve();f=repo/'work/01_simulation_models/optiland_uniform_spectrum_20261106_v1';mp=f/'final_manifest.json';manifest=json.loads(mp.read_text(encoding='utf-8'));assert manifest['task_id']=='TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checked=[];mismatch=[];seen=set()
def scan(value,base):
 if isinstance(value,dict):
  if 'path' in value and 'sha256' in value:
   raw=Path(value['path']);path=(raw if raw.is_absolute() else repo/raw).resolve()
   if not path.exists():path=(base/raw).resolve()
   assert path.is_relative_to(repo),str(path)
   assert path.is_file(),str(path)
   actual=sha(path)
   if actual!=value['sha256']:mismatch.append({'path':str(path.relative_to(repo)),'expected':value['sha256'],'actual':actual})
   if 'bytes' in value:assert path.stat().st_size==value['bytes']
   checked.append(str(path.relative_to(repo)))
   if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'),filename=str(path))
   if path.suffix=='.json' and 'manifest' in path.name and path not in seen:
    seen.add(path);scan(json.loads(path.read_text(encoding='utf-8-sig')),path.parent)
  for v in value.values():scan(v,base)
 elif isinstance(value,list):
  for v in value:scan(v,base)
scan(manifest,f);assert not mismatch,mismatch
freeze={'manifest.json':'b4f9262d0e29747eb63318edea48f25292dd9492ffaff418e176ef817427e9e7','build_camera_model.py':'702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb','optical_geometry.json':'7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b','raw_native_face_traces_v2.npz':'c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb','line_profile_dense_44_588nm.npz':'aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a'}
for name,expected in freeze.items():assert sha(repo/'work/01_simulation_models/optiland_paper_camera_20261106_v1'/name)==expected
assert sha(repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/extract_spectrum_v7.py')=='a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f'
assert sha(f/'recovered_uniform_step0025.csv')=='a0a75c75692f16da2c07f011c2291d4dc9d9d79cc7cbbeef5e1c1b95d3f681dd'
assert sha(f/'render_uniform_ccd.py')=='b790e20a2fec24f07203ea068e1676bf7a6ecda4aa423819fd463e8f0141d165'
assert sha(f/'extract_uniform_spectrum.py')=='e33efe4bbee96b29b208a02d5f3ea0d5f0fe417d40a3e212468fcf816151b109'
assert sha(f/'science_ccd_uniform_step0025.npz')=='e68bfc1929104739bec6931913f03ccda87acd57362d24649663c5c0a6b908d1'
import csv
rows=list(csv.DictReader((f/'input_spectrum_uniform.csv').open(encoding='utf-8-sig')));assert len(rows)==40000
S0=4.807323954473517e-10/400.
assert all(int(r['line_count'])==0 and abs(float(r['input_power_W_per_nm'])/S0-1)<1e-14 and abs(float(r['input_power_bin_W'])/(S0*.01)-1)<1e-14 for r in rows)
config=json.loads((f/'final_config.json').read_text(encoding='utf-8'));assert config['source']['additional_line_count']==0 and abs(config['source']['constant_S0_W_per_nm']/S0-1)<1e-14
repro_candidates=[p for p in f.glob('REPRODUCE*.md') if 'STAGE1' not in p.name];assert repro_candidates
anchor_paths=[p for p in checked if '/native_anchors/' in p.replace('\\','/')];assert len(set(anchor_paths))==88,len(set(anchor_paths))
report={'status':'ARCHIVE_HASH_AND_PRESCRIPTION_FREEZE_PASS','final_manifest_sha256':sha(mp),'checked_manifest_records':len(checked),'unique_checked_paths':len(set(checked)),'hash_mismatches':mismatch,'native_anchor_caches_verified':len(set(anchor_paths)),'original_camera_frozen_files_verified':len(freeze),'authoritative_mean_and_uncertainty_source':'new extract_uniform_spectrum.py with frozen extract_spectrum_v7.py','authoritative_science_and_spectrum_tag':'step0025','uniform_input_CSV_constant_density_and_zero_line_rows':len(rows),'reproduction_documents':[{'path':str(p.relative_to(repo)),'sha256':sha(p)} for p in repro_candidates],'live_environment':{'python':sys.version.split()[0],**{k:importlib.metadata.version(k) for k in ['optiland','numpy','scipy','matplotlib','plotly']}},'scope':'Integrity, syntax and frozen-upstream verification only. Numerical closure has separate executed independent tests. No unchanged full native model or renderer rerun for archival verification; no new hardware or diffraction qualification.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "ARCHIVE_HASH_AND_PRESCRIPTION_FREEZE_PASS",
  "final_manifest_sha256": "72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd",
  "checked_manifest_records": 347,
  "unique_checked_paths": 233,
  "hash_mismatches": [],
  "native_anchor_caches_verified": 88,
  "original_camera_frozen_files_verified": 5,
  "authoritative_mean_and_uncertainty_source": "new extract_uniform_spectrum.py with frozen extract_spectrum_v7.py",
  "authoritative_science_and_spectrum_tag": "step0025",
  "uniform_input_CSV_constant_density_and_zero_line_rows": 40000,
  "reproduction_documents": [
    {
      "path": "work\\01_simulation_models\\optiland_uniform_spectrum_20261106_v1\\REPRODUCE.md",
      "sha256": "7f927051bd70fd07ff2eca5b54bc98264f7571bafee07a913d70c6eeb55ca457"
    }
  ],
  "live_environment": {
    "python": "3.12.4",
    "optiland": "0.6.2",
    "numpy": "1.26.4",
    "scipy": "1.13.1",
    "matplotlib": "3.8.4",
    "plotly": "5.22.0"
  },
  "scope": "Integrity, syntax and frozen-upstream verification only. Numerical closure has separate executed independent tests. No unchanged full native model or renderer rerun for archival verification; no new hardware or diffraction qualification."
}
```
