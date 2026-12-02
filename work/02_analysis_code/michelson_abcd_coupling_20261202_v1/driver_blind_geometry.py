import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/'work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/private_simulation';waves=[200,204,209,214,219,224,229,234,239,249,299,324,334,349,364,374,400,449,474,489,499,509,524,549,600];env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
for c in ['blind_1','blind_2','blind_3']:
 env['ABCD_BLIND']=c;D=B/c;D.mkdir(exist_ok=True)
 for w in waves:
  dest=D/f'ray_lct_all_{w}.json'
  if dest.exists():continue
  t=time.perf_counter()
  with (D/f'geometry_{w}.log').open('a',encoding='utf8') as f:r=subprocess.run([sys.executable,'-B','-X','utf8',str(P/'blind_geometry_private.py'),'--wavelength',str(w)],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
  if r.returncode or not dest.exists():print(c,w,'FAILED',r.returncode,flush=True);sys.exit(1)
  print(c,w,'geometry done',round(time.perf_counter()-t,1),'s',flush=True)
