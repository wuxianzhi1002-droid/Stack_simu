from pathlib import Path
import json,time,subprocess,sys
P=Path(__file__).resolve().parent
def state(**kw):(P/'stage4_post_state_v1.json').write_text(json.dumps({'stage':4,'time':time.time(),**kw},indent=2))
def run(script,args,log):
 with (P/log).open('ab') as f:r=subprocess.run([sys.executable,script,*args],cwd=P,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:state(status='failed',script=script,args=args,log=log,exit_code=r.returncode);raise RuntimeError((script,args))
for script,out in [('aggregate_stage4_v1.py','extraction_stage4_v1.json'),('line_gauss_convergence_v1.py','line_gauss_convergence_v1.json')]:
 if not (P/out).exists():state(status='running',step=script);run(script,[],script+'.log')
for domain in ('comsol','optiland'):
 if not (P/f'fine_pixel_bounds_{domain}_v1.npz').exists():state(status='running',step='pixel_bounds',domain=domain);run('prepare_fine_pixel_bounds_v1.py',[domain],f'fine_bounds_{domain}.log')
windows=json.loads((P/'fine_windows_v1.json').read_text())
for domain in ('comsol','optiland'):
 for w in windows:
  for step in (.001,.0005):
   tag=f"{domain}_window{w['id']:02d}_step{round(step*10000):04d}_v1"
   if (P/(tag+'.npz')).exists() and (P/(tag+'.json')).exists():continue
   state(status='running',step='fine_extract',domain=domain,window=w['id'],step_nm=step);run('extract_fine_window_v1.py',[domain,str(w['id']),str(step)],tag+'.log')
state(status='fine_extraction_complete')
