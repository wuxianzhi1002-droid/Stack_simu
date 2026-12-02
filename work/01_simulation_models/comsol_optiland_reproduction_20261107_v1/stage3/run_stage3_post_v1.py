from pathlib import Path
import subprocess,sys,json,time
p=Path(__file__).resolve().parent;state=p/'stage3_run_state_v2.json'
def save(**kw):state.write_text(json.dumps({'phase':3,'time_epoch':time.time(),**kw},indent=2))
def run(file,args,log):
 with (p/log).open('ab') as f:r=subprocess.run([sys.executable,file,*args],cwd=p,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:save(status='failed',step=file,args=args,log=log,exit_code=r.returncode);raise RuntimeError((file,args,r.returncode))
for m in (44,45):
 if not (p/f'forward_order_{m:03d}_v2.json').exists():save(status='running',step='coarse_electron_backfill',order=m);run('backfill_coarse_electrons_v2.py',[str(m)],f'backfill_{m:03d}_v2.log')
for m in range(44,132):
 if not (p/f'independent_flat_order_{m:03d}_v1.json').exists():save(status='running',step='independent_flat',order=m,completed_flat=m-44);run('independent_flat_stage3_v1.py',[str(m)],f'independent_flat_order_{m:03d}_v1.log')
save(status='running',step='aggregate_and_blind_extraction');run('aggregate_extract_stage3_v1.py',[],'aggregate_extract_stage3_v1.log');save(status='postprocessing_complete_waiting_review')
