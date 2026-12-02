from pathlib import Path
import json,time,subprocess,sys
P=Path(__file__).resolve().parent;affected=sorted({x['window'] for x in json.loads((P/'fine_refinement_metrics_v1.json').read_text())['unstable_last_level']})
def state(**kw):(P/'stage4_adaptive_state_v1.json').write_text(json.dumps({'stage':4,'time':time.time(),**kw},indent=2))
for domain in ('comsol','optiland'):
 for w in affected:
  for step in (.0000625,.00003125):
   tag=f'{domain}_window{w:02d}_stepnano{round(step*1000000000):09d}_v3'
   if (P/(tag+'.npz')).exists() and (P/(tag+'.json')).exists():continue
   state(status='running',domain=domain,window=w,step_nm=step,affected_windows=affected)
   with (P/(tag+'.log')).open('ab') as f:r=subprocess.run([sys.executable,'extract_fine_window_v3_nanostep.py',domain,str(w),str(step)],cwd=P,stdout=f,stderr=subprocess.STDOUT)
   if r.returncode:state(status='failed',domain=domain,window=w,step_nm=step,exit_code=r.returncode);raise RuntimeError(tag)
state(status='adaptive_extractions_complete',affected_windows=affected)
