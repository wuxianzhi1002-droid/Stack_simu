"""Freeze completed P0/P1 diagnostic artifacts, not final task qualification."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01';REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 target=OUT/'p0_p1_stage_manifest.json'
 if target.exists():raise FileExistsError('preserve prior freeze')
 files=[]
 for version in range(8,29):
  for role in ['01_simulation_models','02_analysis_code','04_results_and_datasets']:
   path=ROOT/'work'/role/f'multifiber_echelle_zemax_20261101_v{version}'
   if not path.exists():continue
   for f in sorted(path.rglob('*')):
    if not f.is_file() or '__pycache__' in f.parts:continue
    files.append({'path':f.relative_to(ROOT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'version':f'v{version}','role':role})
 report=ROOT/'wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md'
 manifest={'task_id':TASK,'report_id':REPORT,'freeze_utc':datetime.now(timezone.utc).isoformat(),'phase':'P0/P1 diagnostic stage freeze','task_complete':False,'spectral_linewidth_qualified':False,'five_channel_qualified':False,'three_channel_qualified':False,'current_status':'single-OAP native candidate failed geometric image quality; three-real-mirror camera search ongoing','file_count':len(files),'files':files,'report_draft_path':report.relative_to(ROOT).as_posix(),'report_draft_sha256':hashlib.sha256(report.read_bytes()).hexdigest(),'manifest_entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'next':'native Huygens source/pupil gate and shared three-reflector camera optimization/replay','limits':['File integrity and native execution are not final optical qualification.','Later camera versions require new full replay; old v25 format arrays cannot qualify changed geometry.','No final P2/P3/P4/0.020nm pass asserted.']}
 target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'task_id':TASK,'manifest_path':str(target),'file_count':len(files),'task_complete':False}))
if __name__=='__main__':main()
