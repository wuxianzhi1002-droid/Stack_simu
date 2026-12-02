"""Hash final outputs, all raw archives, aggregated nodes and project source."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';O=R/'final_integrity_04'
if O.exists():raise FileExistsError(O)
paths=[]
for folder in (R/'postproduction_final_01',R/'collected_wave_archives_01',R/'collected_production_01/nodes'):
 paths.extend(x for x in folder.rglob('*') if x.is_file())
C=ROOT/'work/02_analysis_code/michelson_5roi_gpu_20261125_v1';paths.extend(x for x in C.iterdir() if x.is_file() and (x.suffix in ('.py','.sh') or x.name=='REPRODUCE.md'));paths.append(ROOT/'wiki/04_Experiments/Michelson_FTS_Stage2_20261125.md')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files={str(x.relative_to(ROOT)).replace(chr(92),'/'):{'sha256':sha(x),'bytes':x.stat().st_size} for x in sorted(set(paths))};O.mkdir();(O/'manifest.json').write_text(json.dumps({'scope':'Local final outputs, raw wave archives, aggregated nodes, saved GPU-task source and final report; frozen upstream separately referenced.','count':len(files),'files':files},indent=2));print('count',len(files),'bytes',sum(x['bytes'] for x in files.values()))
