"""Hash final results, raw archives, aggregated nodes and used local code."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';O=R/'final_integrity_01'
if O.exists():raise FileExistsError(O)
paths=[]
for folder in (R/'postproduction_final_01',R/'collected_wave_archives_01',R/'collected_production_01/nodes'):
 paths.extend(x for x in folder.rglob('*') if x.is_file())
for name in ('postproduction_dependency_v7.py','spectrum_core_v2.py','fullband_recovery_gpu_v2.py','fullband_recovery_grid_4x8x_v1.py','export_raw_spectrum_gpu_v1.py','guard_grid_endpoint_audit_v2.py','grid_4x8x_region_audit_v1.py','plot_stage2_channels_v1.py','plot_stage2_interferograms_v1.py','export_stage2_csv_v2.py','final_integrity_manifest_v1.py'):
 paths.append(ROOT/'work/02_analysis_code/michelson_5roi_gpu_20261125_v1'/name)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files={str(x.relative_to(ROOT)).replace(chr(92),'/'):{'sha256':sha(x),'bytes':x.stat().st_size} for x in sorted(set(paths))};O.mkdir();(O/'manifest.json').write_text(json.dumps({'scope':'Local collected final files and raw per-wavelength archives; source upstream remains referenced by frozen manifest.','count':len(files),'files':files},indent=2));print('count',len(files),'bytes',sum(x['bytes'] for x in files.values()))
