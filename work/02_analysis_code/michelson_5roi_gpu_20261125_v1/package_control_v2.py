"""Explicit 200nm off-axis CPU control and Jones allowlist."""
import tarfile,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_package_200_01';files=[ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/vector_fts_200_16mm_01/transfer.npz',ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/control_inputs_200_01/controls.npz']
if O.exists():raise FileExistsError(O)
O.mkdir(parents=True);p=O/'control_inputs.tar'
with tarfile.open(p,'x') as t:
 for f in files:t.add(f,arcname=str(f.relative_to(ROOT)).replace(chr(92),'/'),recursive=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
r={'files':[{'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(f)} for f in files],'tar_sha256':sha(p),'tar_bytes':p.stat().st_size};(O/'manifest.json').write_text(json.dumps(r,indent=2));print(json.dumps({'tar_sha256':r['tar_sha256'],'tar_bytes':r['tar_bytes']},indent=2))
