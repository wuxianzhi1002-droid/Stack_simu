"""Selected saved CPU Gram references and 600nm Jones, explicit allowlist."""
import tarfile,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/gram_package_01';names=['pilot_200_mode00_v2_01','pilot_400_mode22_01','batch_gram_00600p000_0_0','batch_gram_00600p000_2_2'];files=[R/'vector_fts_600_16mm_01/transfer.npz']
for n in names:
 for f in ('pol0.npz','pol1.npz','pol0.json','pol1.json','report.json'):files.append(R/n/f)
if O.exists():raise FileExistsError(O)
O.mkdir(parents=True);target=O/'gram_controls.tar'
with tarfile.open(target,'x') as t:
 for f in files:t.add(f,arcname=str(f.relative_to(ROOT)).replace(chr(92),'/'),recursive=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
r={'files':[{'path':str(f.relative_to(ROOT)).replace(chr(92),'/'),'sha256':sha(f)} for f in files],'tar_sha256':sha(target),'tar_bytes':target.stat().st_size};(O/'manifest.json').write_text(json.dumps(r,indent=2));print(json.dumps({'files':len(files),'tar_sha256':r['tar_sha256'],'bytes':r['tar_bytes']}))
