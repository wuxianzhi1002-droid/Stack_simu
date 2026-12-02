from pathlib import Path
import subprocess,sys,json,time
p=Path(__file__).resolve().parent;state=p/'stage3_run_state_v1.json'
def save(**kw):state.write_text(json.dumps({'task_id':'TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01','stage':3,'time_epoch':time.time(),**kw},indent=2),encoding='utf8')
def call(script,args,log):
 with (p/log).open('ab') as f:
  r=subprocess.run([sys.executable,script,*args],cwd=p,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:save(status='failed',step=script,args=args,log=log,exit_code=r.returncode);raise RuntimeError((script,args,r.returncode))
if not (p/'comsol_pixel_transfer_v1.npz').exists():save(status='running',step='geometry_calibration');call('build_comsol_geometry_v1.py',[],'geometry_v1.log')
for m in range(44,132):
 if (p/f'forward_order_{m:03d}_v1.npz').exists() and (p/f'forward_order_{m:03d}_v1.json').exists():continue
 save(status='running',step='forward',current_order=m,completed_orders=sum((p/f'forward_order_{j:03d}_v1.json').exists() for j in range(44,132)));call('forward_stage3_v1.py',[str(m)],f'forward_order_{m:03d}_v1.log')
save(status='forward_complete',completed_orders=88)
