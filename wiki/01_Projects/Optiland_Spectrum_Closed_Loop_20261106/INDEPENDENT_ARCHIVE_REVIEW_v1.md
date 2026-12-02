# 最终归档哈希与冻结处方审查

项目Python环境；只读最终清单和其实际引用文件，递归检查清单引用而不递归修改或删除任何文件。执行输出仅在实际执行成功后追加。

```python
from pathlib import Path
import json,hashlib,ast,sys,importlib.metadata
repo=Path.cwd().resolve();f=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';mp=f/'final_manifest.json';manifest=json.loads(mp.read_text(encoding='utf-8'));assert manifest['task_id']=='TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01'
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
assert sha(f/'extract_spectrum_v7.py')=='a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f'
assert sha(f/'recovered_spectrum_phys_v2step002g64_geometryonly_finalv12.csv')=='68ff1014c687743845ddb6d6aceb39d3d461dd0e9591ecc018e6a9a0745e0771'
repro_candidates=[p for p in f.glob('REPRODUCE*.md') if 'STAGE1' not in p.name];assert repro_candidates
anchor_paths=[p for p in checked if '/native_anchors/' in p.replace('\\','/')];assert len(set(anchor_paths))==88,len(set(anchor_paths))
report={'status':'ARCHIVE_HASH_AND_PRESCRIPTION_FREEZE_PASS','final_manifest_sha256':sha(mp),'checked_manifest_records':len(checked),'unique_checked_paths':len(set(checked)),'hash_mismatches':mismatch,'native_anchor_caches_verified':len(set(anchor_paths)),'original_camera_frozen_files_verified':len(freeze),'authoritative_mean_and_uncertainty_source':'extract_spectrum_v7.py','authoritative_extraction_tag':'phys_v2step002g64_geometryonly_finalv12','reproduction_documents':[{'path':str(p.relative_to(repo)),'sha256':sha(p)} for p in repro_candidates],'live_environment':{'python':sys.version.split()[0],**{k:importlib.metadata.version(k) for k in ['optiland','numpy','scipy','matplotlib','plotly']}},'scope':'Integrity, syntax and frozen-upstream verification only. Numerical closure has separate executed independent tests. No unchanged full native model or renderer rerun for archival verification; no new hardware or diffraction qualification.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "ARCHIVE_HASH_AND_PRESCRIPTION_FREEZE_PASS",
  "final_manifest_sha256": "39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6",
  "checked_manifest_records": 213,
  "unique_checked_paths": 201,
  "hash_mismatches": [],
  "native_anchor_caches_verified": 88,
  "original_camera_frozen_files_verified": 5,
  "authoritative_mean_and_uncertainty_source": "extract_spectrum_v7.py",
  "authoritative_extraction_tag": "phys_v2step002g64_geometryonly_finalv12",
  "reproduction_documents": [
    {
      "path": "work\\01_simulation_models\\optiland_spectrum_closed_loop_20261106_v1\\REPRODUCE_FINAL.md",
      "sha256": "2fb2463e24df7cbae3b4d1e63b91d8ed7b539b1371ba10e5829871d2cf87eb90"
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

## 归档后状态确认
执行收尾turn01a1b0aa-42ad-71e0-93a7-c1f0bbaa9f69已completed，thread实时idle；最终manifest SHA与本审查执行值一致，最终源码与CSV未变化。无需重复运行已通过计算。两侧状态文档由审查端在执行端停止后同步。
