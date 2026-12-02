from pathlib import Path
import hashlib,json,sys
root=Path.cwd(); ex=root/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; out=ex/'checkpoints/final_manifest_v2.json'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
items=[]
for p in sorted(ex.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts or p==out: continue
 items.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
for rel in ['work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json','work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_inputs_v1.json','wiki/01_Projects/Optiland_Five_Fiber_Spectrum_Review_20261110/prompts/STAGE4_FIVE_FIBER_SPECTRUM.md']:
 p=root/rel; items.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
items.sort(key=lambda x:x['path'])
data={'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','scope':'forward CCD and blind extraction; extraction accuracy failed','hash_algorithm':'SHA256','manifest_excludes_itself':True,'artifact_count':len(items),'artifacts':items}
out.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'manifest':str(out),'artifact_count':len(items)}))
