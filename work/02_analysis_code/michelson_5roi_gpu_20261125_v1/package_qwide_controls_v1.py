"""Explicit 400/600nm q-support comparison inputs."""
import tarfile,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/qwide_package_01';files=[R/'gpu_qwide_jones_400_01/transfer.npz',R/'gpu_qwide_jones_600_01/transfer.npz',R/'rf_400_mode00_01/rf_return_central_400nm.npz',R/'rf_600_mode00_01/rf_return_central_400nm.npz']
if O.exists():raise FileExistsError(O)
O.mkdir(parents=True);target=O/'qwide_controls.tar'
with tarfile.open(target,'x') as t:
 for f in files:t.add(f,arcname=str(f.relative_to(ROOT)).replace(chr(92),'/'),recursive=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
r={'files':[{'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(f)} for f in files],'tar_sha256':sha(target),'tar_bytes':target.stat().st_size};(O/'manifest.json').write_text(json.dumps(r,indent=2));print(json.dumps({'tar_sha256':r['tar_sha256'],'bytes':r['tar_bytes']}))
