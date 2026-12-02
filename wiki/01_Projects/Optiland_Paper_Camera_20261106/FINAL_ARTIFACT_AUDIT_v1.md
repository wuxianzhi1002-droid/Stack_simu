# 最终文件、哈希和结果优先级审查

从仓库根目录使用项目Python环境执行代码块。仅只读执行端目录，不重复科学追迹，不写字节码缓存。

```python
from pathlib import Path
import json,hashlib,re
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def readj(p):return json.loads(p.read_text(encoding='utf-8'),parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
manifest=readj(folder/'manifest.json');assert manifest['task_id']=='TASK_OPTILAND_PAPER_CAMERA_20261106_01';assert isinstance(manifest['source_code'],list)
checks=[]
for section,base in [('source_code',folder),('inputs',repo),('outputs',folder)]:
 for item in manifest[section]:
  p=base/item['path'];assert p.is_file() and sha(p)==item['sha256'],str(p)
  if 'bytes' in item:assert p.stat().st_size==item['bytes']
  checks.append({'section':section,'path':item['path'],'sha256':item['sha256']})
for item in manifest['source_code']:compile((folder/item['path']).read_text(encoding='utf-8'),str(folder/item['path']),'exec')
frozen={'prism_build_prism_model.py':'007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6','prism_ray_traces_all_conditions.csv':'fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b','paper_system_parameters_v3.json':'7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95','paper_order_intervals_v3.csv':'f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf','paper_material_caf2_2014.json':'82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6','paper_design_model_v3.py':'2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555'}
input_names=['prism_build_prism_model.py','prism_ray_traces_all_conditions.csv','paper_system_parameters_v3.json','paper_order_intervals_v3.csv','paper_material_caf2_2014.json','paper_design_model_v3.py']
for name,item in zip(input_names,manifest['inputs']):assert frozen[name]==item['sha256']
# Numeric review binds to the exact previously reviewed native bytes; changed bytes require separate re-audit.
assert sha(folder/'raw_native_face_traces_v2.npz')=='c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb','Native raw bytes changed after detailed review'
assert sha(folder/'line_profile_dense_44_588nm.npz')=='aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a','Dense profile bytes changed after detailed review'
local=readj(folder/'camera_local_sweep_final.json');assert local['all_87_pair_rows']==87 and local['all_87_positive_pixel_expanded'];assert local['worst_pair']['order_m']==44
assert abs(local['pupil_convergence'][-1]['finite_slit_gap_mm']-.03193984562242491)<1e-12
assert abs(local['pupil_convergence'][-1]['pixel_square_expanded_gap_mm']-.01827269444991053)<1e-12
line=readj(folder/'line_profile_dense_convergence.json');assert not line['accepted_0p04nm'];assert abs(line['refined_quadrature']['equivalent_geometric_slit_pixel_width_nm_no_diffraction']-.06708739261833864)<1e-12
assert len(readj(folder/'optiland_native_camera_model.json')['surface_group']['surfaces'])==6
for name in ['camera_stage_interactive_final.html','camera_worst_pair_zoom_interactive.html']:
 html=(folder/name).read_text(encoding='utf-8');assert 'Plotly.newPlot' in html;assert not re.findall(r'<script\b[^>]*\bsrc\s*=\s*[\"\x27]([^\"\x27]+)',html,re.I)
log=(folder/'convergence_stdout.log').read_text(encoding='utf-8-sig');assert 'Traceback' not in log and 'native_paraboloid_control' in log
report={'status':'FINAL_FILE_HASH_AND_AUTHORITY_AUDIT_PASS','task_id':manifest['task_id'],'manifest_sha256':sha(folder/'manifest.json'),'manifest_created_utc':manifest['created_utc'],'source_file_count':len(manifest['source_code']),'frozen_inputs':len(manifest['inputs']),'manifest_outputs':len(manifest['outputs']),'syntax_compiled_in_memory':True,'native_reviewed_raw_bytes_unchanged':True,'dense_profile_reviewed_bytes_unchanged':True,'authoritative_results':manifest['authoritative_results'],'checks':checks,'scope':'File integrity and successful export log are L1; separate geometry/profile/local-support audits supply L2. HTML has offline static validation only; no browser-runtime acceptance is inferred.'}
print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False,indent=2))

```

## 首次执行结果

此版严格JSON读取器在Optiland原生模型导出中遇到平面半径Infinity而拒绝解析；文件哈希检查此前已通过。此异常不等于数值追迹出现无穷坐标。后续v2仅对原生处方允许其平面半径表示，并核对其所在路径；各科学汇总继续拒绝非有限数。
