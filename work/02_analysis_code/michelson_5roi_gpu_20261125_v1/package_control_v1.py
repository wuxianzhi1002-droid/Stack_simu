"""Explicit non-destructive initial physical-equivalence upload package."""
import tarfile,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_package_01'
if O.exists():raise FileExistsError(O)
files=[R/x for x in ['return_geometry_03/geometry.json','p0_support_scan_02/report.json','unified_geometry_02/geometry.json','folded_layout_02/layout.json','folded_plate_mapping_02/mapping.json','vector_fts_400_16mm_01/transfer.npz']]+[ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_inputs_01/controls.npz',ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/freeze_01/manifest.json']
O.mkdir(parents=True);target=O/'control_inputs.tar'
with tarfile.open(target,'x') as t:
 for p in files:t.add(p,arcname=str(p.relative_to(ROOT)).replace(chr(92),'/'),recursive=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
r={'scope':'Explicit initial control files; no bulk dataset copy. Frozen remote fields already separately SHA256-verified.','files':[{'path':str(p.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],'tar_sha256':sha(target),'tar_bytes':target.stat().st_size};(O/'manifest.json').write_text(json.dumps(r,indent=2));print(json.dumps({'files':len(files),'tar_sha256':r['tar_sha256'],'tar_bytes':r['tar_bytes']},indent=2))
