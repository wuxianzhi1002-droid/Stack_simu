from pathlib import Path
import json,hashlib
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/executor';m=OLD/'manifest_M1_v1.json';j=json.loads(m.read_text());bad=[]
for r in j['files']:
 p=OLD/r['path'];h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 if p.stat().st_size!=r['bytes'] or h.hexdigest()!=r['sha256']:bad.append(r['path'])
extra=['final_archive_audit_v2.py','results_execution_summary_v2.json','environment_versions_v2.json','manifest_M1_v2.json','manifest_M1_v2.sha256'];rows=[]
for name in extra:
 p=OLD/name;rows.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
res={'scope_incident':'Executor resumed old M1 archive task after context recovery while current authorized task is entrance40. Root sent immediate task identity correction. Five archive/helper files were added to the old executor; preserved, no cleanup performed.','old_manifest_sha256':hashlib.sha256(m.read_bytes()).hexdigest(),'old_manifest_original_file_count':len(j['files']),'old_original_hash_mismatches':bad,'added_files':rows,'current_task':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01'};(OUT/'task_scope_recovery_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps({'originals_checked':len(j['files']),'mismatches':bad,'old_archive_helper_additions':extra},indent=2));assert not bad
