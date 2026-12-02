import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;case=sys.argv[1];waves=[int(x) for x in sys.argv[2:]];O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1'/case;O.mkdir(parents=True,exist_ok=True);env=os.environ.copy();env['RF_CASE']=case;src=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v2'
for w in waves:
 for label,script,target in [('ray','audit_lct_new.py',O/f'ray_lct_all_{w}.json'),('field','gh5_full13_scan.py',O/'full13_scan'/f'gh5_{w}_polar_fast.json')]:
  if target.exists():print(case,w,label,'already exists',flush=True);continue
  if label=='field' and not (src/f'field_interface_{w}.json').exists():print(case,w,'no native source, no field calculation',flush=True);continue
  t=time.perf_counter();print(case,w,label,'start',flush=True)
  with (O/f'full13_scan_{label}_{w}.log').open('a',encoding='utf8') as f:
   f.write('\nNEW EXECUTION\n');f.flush();z=subprocess.run([sys.executable,'-B','-X','utf8',str(P/script),'--wavelength',str(w)],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
  if z.returncode or not target.exists():print(case,w,label,'FAILED',z.returncode,flush=True);sys.exit(1)
  print(case,w,label,'done',round(time.perf_counter()-t,2),'s',flush=True)
