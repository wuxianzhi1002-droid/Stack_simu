import sys,subprocess,argparse,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1';O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';V=O/'corrected_v2';A=argparse.ArgumentParser();A.add_argument('waves',nargs='+',type=int);args=A.parse_args()
for w in args.waves:
 t=time.monotonic();tasks=[('source',P/'make_bs_modes_v2.py',V/f'field_interface_{w}.json'),('rays',P/'audit_lct_all.py',O/f'ray_lct_all_{w}.json'),('gh5',P/'gh5_lct_fast_checkpoint.py',V/'frame_v3'/f'gh5_{w}_polar_fast.json')]
 for label,script,done in tasks:
  if done.exists():print(w,label,'already saved; skip',flush=True);continue
  log=V/f'node_{w}_{label}.log';print(w,label,'start',flush=True)
  with log.open('a',encoding='utf8') as f:
   f.write('\nSTART '+label+'\n');f.flush();r=subprocess.run([sys.executable,'-B','-X','utf8',str(script),'--wavelength',str(w)],cwd=R,stdout=f,stderr=subprocess.STDOUT)
  if r.returncode or not done.exists():print(w,label,'FAILED',r.returncode,'log',log,flush=True);sys.exit(1)
  print(w,label,'completed elapsed',round(time.monotonic()-t,1),flush=True)
