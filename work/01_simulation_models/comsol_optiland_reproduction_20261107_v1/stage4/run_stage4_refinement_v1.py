from pathlib import Path
import json,time,subprocess,sys
P=Path(__file__).resolve().parent;windows=json.loads((P/'fine_windows_v1.json').read_text())
def state(**kw):(P/'stage4_refinement_state_v1.json').write_text(json.dumps({'stage':4,'time':time.time(),**kw},indent=2))
for domain in ('comsol','optiland'):
 for w in windows:
  for step in (.00025,.000125):
   tag=f"{domain}_window{w['id']:02d}_stepmicro{round(step*1000000):06d}_v2"
   if (P/(tag+'.npz')).exists() and (P/(tag+'.json')).exists():continue
   state(status='running',domain=domain,window=w['id'],step_nm=step,tag=tag)
   with (P/(tag+'.log')).open('ab') as f:r=subprocess.run([sys.executable,'extract_fine_window_v2_microstep.py',domain,str(w['id']),str(step)],cwd=P,stdout=f,stderr=subprocess.STDOUT)
   if r.returncode:state(status='failed',domain=domain,window=w['id'],step_nm=step,tag=tag,exit_code=r.returncode);raise RuntimeError(tag)
state(status='refined_extractions_complete')
