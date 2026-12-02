# 最终文件、哈希和结果优先级审查 v2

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
native=json.loads((folder/'optiland_native_camera_model.json').read_text(encoding='utf-8'))
assert len(native['surface_group']['surfaces'])==6
nonfinite=[]
def walk(a,path=''):
 if isinstance(a,dict):
  for k,v in a.items():walk(v,path+'/'+str(k))
 elif isinstance(a,list):
  for k,v in enumerate(a):walk(v,path+'/'+str(k))
 elif isinstance(a,float) and not __import__('math').isfinite(a):nonfinite.append({'path':path,'value':str(a)})
walk(native)
assert all(q['value']=='inf' and (q['path'].endswith('/radius') or q['path'].endswith('/r_max') or q['path'].endswith('/thickness')) for q in nonfinite),nonfinite
for name in ['camera_stage_interactive_final.html','camera_worst_pair_zoom_interactive.html']:
 html=(folder/name).read_text(encoding='utf-8');assert 'Plotly.newPlot' in html;assert not re.findall(r'<script\b[^>]*\bsrc\s*=\s*[\"\x27]([^\"\x27]+)',html,re.I)
log=(folder/'convergence_stdout.log').read_text(encoding='utf-8-sig');assert 'Traceback' not in log and 'native_paraboloid_control' in log
report={'status':'FINAL_FILE_HASH_AND_AUTHORITY_AUDIT_PASS','task_id':manifest['task_id'],'manifest_sha256':sha(folder/'manifest.json'),'manifest_created_utc':manifest['created_utc'],'source_file_count':len(manifest['source_code']),'frozen_inputs':len(manifest['inputs']),'manifest_outputs':len(manifest['outputs']),'syntax_compiled_in_memory':True,'native_reviewed_raw_bytes_unchanged':True,'dense_profile_reviewed_bytes_unchanged':True,'authoritative_results':manifest['authoritative_results'],'native_prescription_infinite_values':nonfinite,'checks':checks,'scope':'File integrity and successful export log are L1; separate geometry/profile/local-support audits supply L2. HTML has offline static validation only; no browser-runtime acceptance is inferred.'}
print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "FINAL_FILE_HASH_AND_AUTHORITY_AUDIT_PASS",
  "task_id": "TASK_OPTILAND_PAPER_CAMERA_20261106_01",
  "manifest_sha256": "b4f9262d0e29747eb63318edea48f25292dd9492ffaff418e176ef817427e9e7",
  "manifest_created_utc": "2026-11-06T05:00:29+00:00",
  "source_file_count": 6,
  "frozen_inputs": 6,
  "manifest_outputs": 45,
  "syntax_compiled_in_memory": true,
  "native_reviewed_raw_bytes_unchanged": true,
  "dense_profile_reviewed_bytes_unchanged": true,
  "authoritative_results": {
    "native_model": "optiland_native_camera_model.json",
    "full_band_local_and_pixel_envelope": "camera_local_sweep_final.json",
    "independent_native_reconstruction_review": "wiki/01_Projects/Optiland_Paper_Camera_20261106/INDEPENDENT_CAMERA_REVIEW_v1.md",
    "area_weighted_line_profile": "line_profile_dense_convergence.json",
    "interactive_3d_2d": "camera_stage_interactive_final.html",
    "worst_pair_zoom": "camera_worst_pair_zoom_interactive.html"
  },
  "native_prescription_infinite_values": [
    {
      "path": "/surface_group/surfaces/0/geometry/radius",
      "value": "inf"
    },
    {
      "path": "/surface_group/surfaces/1/geometry/radius",
      "value": "inf"
    },
    {
      "path": "/surface_group/surfaces/2/geometry/radius",
      "value": "inf"
    },
    {
      "path": "/surface_group/surfaces/3/geometry/radius",
      "value": "inf"
    },
    {
      "path": "/surface_group/surfaces/5/geometry/radius",
      "value": "inf"
    }
  ],
  "checks": [
    {
      "section": "source_code",
      "path": "build_camera_model.py",
      "sha256": "702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb"
    },
    {
      "section": "source_code",
      "path": "camera_convergence_validation.py",
      "sha256": "07932b88ede4d82930a7d5273546d88c3cdb1a299bec6efac31409ab0a8252ae"
    },
    {
      "section": "source_code",
      "path": "camera_final_analysis.py",
      "sha256": "656575756c416e56dc032039101334b7817d724e2a302f355f631016010dfca5"
    },
    {
      "section": "source_code",
      "path": "line_profile_convergence.py",
      "sha256": "64cea51a706d0685a3dbac1f64a52a7e5c49a62b3ceb349fc809d90ba0cd7cc6"
    },
    {
      "section": "source_code",
      "path": "make_camera_figures.py",
      "sha256": "fda68e8ea9071ab0224f9c7a70554303e283bfeb8869096968f5c3b74d69421b"
    },
    {
      "section": "source_code",
      "path": "finalize_camera_manifest.py",
      "sha256": "c4c3d7951119b19ae66e26670871058fa21888b77c716c077a2166a564a5b542"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\optiland_paper_crossdisperser_20261106_v1\\build_prism_model.py",
      "sha256": "007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\optiland_paper_crossdisperser_20261106_v1\\ray_traces_all_conditions.csv",
      "sha256": "fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\results_v3\\system_parameters_v3.json",
      "sha256": "7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\results_v3\\order_intervals_v3.csv",
      "sha256": "f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\material_caf2_2014.json",
      "sha256": "82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6"
    },
    {
      "section": "inputs",
      "path": "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\design_model_v3.py",
      "sha256": "2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555"
    },
    {
      "section": "outputs",
      "path": "band_sampling_17_native_summary.csv",
      "sha256": "e6fb3e1d87f339bcc814e1ee4193a0b6acabd38601a01a84d1b4bc924839e723"
    },
    {
      "section": "outputs",
      "path": "band_sweep_9_vs_17.csv",
      "sha256": "efe37bbdb04ceff5524819003ae90ce0715cbc37dd4b9d60bb824bffec8e3e75"
    },
    {
      "section": "outputs",
      "path": "build_camera_model.py",
      "sha256": "702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb"
    },
    {
      "section": "outputs",
      "path": "build_stdout.log",
      "sha256": "46c99acd8730f0758c9dac7a1575f302dc09fbae017a1318f03d73f3b45bde3f"
    },
    {
      "section": "outputs",
      "path": "camera_convergence_summary.json",
      "sha256": "e237c716063c7512e56020ad89ef54eb3ce4d7e959586fa381af15300c495fdb"
    },
    {
      "section": "outputs",
      "path": "camera_convergence_validation.py",
      "sha256": "07932b88ede4d82930a7d5273546d88c3cdb1a299bec6efac31409ab0a8252ae"
    },
    {
      "section": "outputs",
      "path": "camera_detector_footprints.png",
      "sha256": "eb3b91214d8e77978b8941532c0eab7b37f03fa4ad41087a1c18a970f27ef137"
    },
    {
      "section": "outputs",
      "path": "camera_final_analysis.py",
      "sha256": "656575756c416e56dc032039101334b7817d724e2a302f355f631016010dfca5"
    },
    {
      "section": "outputs",
      "path": "camera_local_sweep_final.json",
      "sha256": "65326f1e334569eab1e8a62e53cb05de84069d63788c814835a681e6245018eb"
    },
    {
      "section": "outputs",
      "path": "camera_scan_summary.json",
      "sha256": "a0d06fde1868266d7f1d6121eb39be2ffe2b01039571d4104793fb6cf4978ccd"
    },
    {
      "section": "outputs",
      "path": "camera_stage_interactive.html",
      "sha256": "81dc04e75cb44ca5ada3a65402b3ada2f5eb87e9eec9109b3a79bc2b24b60b39"
    },
    {
      "section": "outputs",
      "path": "camera_stage_interactive_final.html",
      "sha256": "2792c6e79a333bda4d14fca08c64254d0d20b3799563eee6762b45d83826ad14"
    },
    {
      "section": "outputs",
      "path": "camera_worst_pair_zoom_interactive.html",
      "sha256": "322456eecddc915694c67328a85c1f2572dfa071dcb9cc10702c6f451fb9f68b"
    },
    {
      "section": "outputs",
      "path": "convergence_stdout.log",
      "sha256": "e9369aeabb2327dc2a67845e962027400e939ad9f8903ca85890a143f9bec2b1"
    },
    {
      "section": "outputs",
      "path": "figures_stdout.log",
      "sha256": "7359634be1b97c66f3b9fb88d2558271f992099c4f661a186477855936285600"
    },
    {
      "section": "outputs",
      "path": "final_analysis_stdout.log",
      "sha256": "c33c32edb5b2b8af0a59d7605508c0c843915e4185237d8bf08daa38f62bc075"
    },
    {
      "section": "outputs",
      "path": "finalize_camera_manifest.py",
      "sha256": "c4c3d7951119b19ae66e26670871058fa21888b77c716c077a2166a564a5b542"
    },
    {
      "section": "outputs",
      "path": "full_band_detector_map.png",
      "sha256": "e57f4df6c8dc23fb6b4aa1e020257b7c7a8d01c877317c520a495033069794ae"
    },
    {
      "section": "outputs",
      "path": "full_band_local_swept_gaps_final.csv",
      "sha256": "3f4084f53effa077a8a2edfe4133db72777cbcb19114e9742c2b5a1341588999"
    },
    {
      "section": "outputs",
      "path": "full_band_swept_envelope_gaps.csv",
      "sha256": "fc7fd452173819774b22344176b092a268aeb4ddf38d131e66a52b6d3e0fd475"
    },
    {
      "section": "outputs",
      "path": "html_static_check.json",
      "sha256": "905352d3021180db71b41fce37434ddb79651a895778d079d4b8c86df4f30df9"
    },
    {
      "section": "outputs",
      "path": "html_static_check_final.json",
      "sha256": "c02d752f198f528c9284f6fcbf81ce0aecd33360bf633832944cedd50c93ae7a"
    },
    {
      "section": "outputs",
      "path": "line_profile_convergence.py",
      "sha256": "64cea51a706d0685a3dbac1f64a52a7e5c49a62b3ceb349fc809d90ba0cd7cc6"
    },
    {
      "section": "outputs",
      "path": "line_profile_dense_44_588nm.npz",
      "sha256": "aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a"
    },
    {
      "section": "outputs",
      "path": "line_profile_dense_convergence.json",
      "sha256": "cb635ac54bf791072ce91bd231f1bec567f0f61c5f58b5487e34e7fcefd42ed7"
    },
    {
      "section": "outputs",
      "path": "line_profile_dense_stdout.log",
      "sha256": "5728430f5fbe7e595aa157a5f8d75072683869dff9ed7ef204137a2758932378"
    },
    {
      "section": "outputs",
      "path": "line_profile_pixel_integrated.csv",
      "sha256": "6b2ea50f1850343c6da5d9fbff2ed609a92237c92640a322a0ad6acb2f0f5928"
    },
    {
      "section": "outputs",
      "path": "line_profile_summary.csv",
      "sha256": "77a3a990f49af11e5fba4baa8d00e0abbbb2c7910be6f33837564e946de96f5e"
    },
    {
      "section": "outputs",
      "path": "make_camera_figures.py",
      "sha256": "fda68e8ea9071ab0224f9c7a70554303e283bfeb8869096968f5c3b74d69421b"
    },
    {
      "section": "outputs",
      "path": "matched_order_focal_gaps.csv",
      "sha256": "a7202113397b131c85c96c59d7da3e41547d02d6655878b7910c71469a672313"
    },
    {
      "section": "outputs",
      "path": "matched_q_native_order_review.csv",
      "sha256": "54dbfa074536aa6c6c37b84febd6af8e7e7f1b7579675bf82481043109839a95"
    },
    {
      "section": "outputs",
      "path": "old_slit_30x50_comparison.csv",
      "sha256": "7d65e46f57feb5ee5ceb1d36a5e018f0f5c816852b36b361fbe956847f9eb72c"
    },
    {
      "section": "outputs",
      "path": "old_slit_30x50_local_envelope_final.csv",
      "sha256": "9efd90d65deb77853d42b2a5083e804c33869530249920c1e230609e33ada1d0"
    },
    {
      "section": "outputs",
      "path": "optical_geometry.json",
      "sha256": "7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b"
    },
    {
      "section": "outputs",
      "path": "optiland_native_camera_model.json",
      "sha256": "af6267e793dcbf1ac3d4ddd5a93d9b5ac9386859e3ff24605f2c0beea1944230"
    },
    {
      "section": "outputs",
      "path": "order_wavelength_detector_footprints.csv",
      "sha256": "147a45cd30269b3b3c5d334845262add44c4abc53491c22c6e2b9e87d0fd16a6"
    },
    {
      "section": "outputs",
      "path": "point_source_full_band_gaps_final.csv",
      "sha256": "2856ec6fee180839a9b86d2d48dfc594062647b4dd26d00f3471e3ed4e18f02c"
    },
    {
      "section": "outputs",
      "path": "point_source_full_band_swept_gaps.csv",
      "sha256": "28b96693eee0ee9622b5e9a7c24e8a16cb872f0c6974a43a5e23cfcf1adb5329"
    },
    {
      "section": "outputs",
      "path": "pupil_sampling_convergence.csv",
      "sha256": "2fc675ef26ae218cd32ce55568896d8130399f87a0025a2281842b20e18104bc"
    },
    {
      "section": "outputs",
      "path": "pupil_sampling_convergence_final.csv",
      "sha256": "d597c298e764d760f47b6ce4c2b28eb068928b168949f7e4b4c75d8b88549d9a"
    },
    {
      "section": "outputs",
      "path": "raw_native_face_traces_v2.npz",
      "sha256": "c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb"
    },
    {
      "section": "outputs",
      "path": "raw_trace_case_index.csv",
      "sha256": "c69549f043426827cb524b4cadbab19cf02b1198340e3739a19cebbaddd6b087"
    },
    {
      "section": "outputs",
      "path": "REPRODUCE.md",
      "sha256": "f4c6b86de24e0a6782b6df19962f6d7e4e528fd87eb9611ab60f2e3f27192a44"
    },
    {
      "section": "outputs",
      "path": "source_field_direction_audit.csv",
      "sha256": "37f99be649a9ff8ce5fc91d9a3c432f86a61469d0659763552564d1e171c882e"
    },
    {
      "section": "outputs",
      "path": "worst_pair_44_45_zoom.png",
      "sha256": "9902d159f22a12c615792cce028e39e628775fb132a47bd772ca5291ed922de3"
    }
  ],
  "scope": "File integrity and successful export log are L1; separate geometry/profile/local-support audits supply L2. HTML has offline static validation only; no browser-runtime acceptance is inferred."
}
```
