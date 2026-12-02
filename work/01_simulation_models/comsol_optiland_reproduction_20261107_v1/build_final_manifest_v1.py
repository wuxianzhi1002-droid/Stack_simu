from pathlib import Path
import json,hashlib,sys,platform,importlib.metadata
P=Path(__file__).resolve().parent;root=P.parents[2];review=P/'review';out=P/'final_manifest.json';assert (P/'final_manifest_before_valley_figure_v1.json').exists()
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1048576),b''):h.update(b)
 return h.hexdigest()
files=[]
for f in sorted(P.rglob('*')):
 if f.is_file() and review not in f.parents and f!=out:
  files.append({'path':str(f.relative_to(root)).replace('\\','/'),'bytes':f.stat().st_size,'sha256':sha(f)})
external={}; frozen=json.loads((P/'frozen_inputs_manifest.json').read_text())
for v in frozen['files'].values():
 if 'path' in v:external[v['path']]=v.get('sha256')
for name in ('stage3/stage3_input_manifest_v1.json','stage4/stage4_input_manifest_v1.json'):
 for x in json.loads((P/name).read_text()):
  if not x['path'].startswith('work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/'):
   if x['path'] in external and external[x['path']] is not None:assert external[x['path']]==x['sha256']
   external[x['path']]=x['sha256']
for x in json.loads((P/'stage2/stage2_case_plan_v1.json').read_text()):external[x['anchor_path']]=x['anchor_sha256']
for name in ('FINAL_REPORT.md','STAGE1_REPORT.md','STAGE0_REPORT.md','STAGE2_REPORT.md','STAGE3_REPORT.md','STAGE4_REPORT.md','STAGE4_REFINEMENT_REPORT.md'):
 path='wiki/01_Projects/COMSOL_Optiland_Reproduction_20261107/'+name;external[path]=None
records=[]
for path,expected in sorted(external.items()):
 f=root/path;assert f.is_file(),path;actual=sha(f);assert expected is None or actual==expected,(path,expected,actual);records.append({'path':path,'bytes':f.stat().st_size,'sha256':actual,'matches_stage_input_hash':True if expected else None})
checks={x:sha(P/x) for x in ('stage0_manifest.json','stage1/stage1_manifest.json','stage2/stage2_manifest_v1.json','stage3/stage3_manifest_v1.json','stage4/stage4_manifest_refinement_v1.json')};assert checks['stage4/stage4_manifest_refinement_v1.json']=='4f2574b10a89c6e5717b787193781918b851795d7cf5bff9981b3200ff4d9923'
env={'python':sys.version,'platform':platform.platform(),'comsol_version':'6.3.0.290','numpy':importlib.metadata.version('numpy'),'scipy':importlib.metadata.version('scipy'),'matplotlib':importlib.metadata.version('matplotlib'),'max_CPU_cores':4,'random_seed':None,'random_noise':False}
data={'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','stage':5,'status':'ARCHIVED_AWAITING_FINAL_INDEPENDENT_REOPEN_REVIEW','review_directory_excluded':'review/ is separately maintained and can change; stage reviews are references, not hashed into this snapshot','native_representative_index':'native_representatives_index_v1.csv','entrypoint':'README_FINAL.md','reproduction':'REPRODUCE_FINAL.md','report':'FINAL_REPORT.md','stage_manifest_sha256':checks,'environment':env,'project_files':files,'external_inputs_and_execution_reports':records,'limits':['No continuous interpolation error bound from one holdout point.','No wave PSF, real efficiency or hardware validation.','0.04 nm full-band resolution not achieved.'],'self_hash_excluded':True};out.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps({'status':data['status'],'project_files':len(files),'external_files':len(records),'bytes':sum(x['bytes'] for x in files),'manifest_sha256':sha(out)},indent=2))
