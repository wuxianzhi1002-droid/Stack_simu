import os,sys,json,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/'work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1';spec=json.loads((B/'calibration_development_324_449_design.json').read_text());part=int(sys.argv[1]);total=int(sys.argv[2]);cases=spec['calibration']+spec['holdouts'];jobs=[(case,w) for w in spec['first_wavelengths_nm'] for case in cases];env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
for j,(case,w) in enumerate(jobs):
 if j%total!=part:continue
 role='holdout' if case['role']=='independent_holdout' else 'calibration';D=B/role/case['id'];D.mkdir(parents=True,exist_ok=True);env['ABCD_ANCHOR']=case['id'];env['ABCD_ROLE']=role;t=time.perf_counter()
 for label,script,dest,args in [('geometry','anchor_geometry.py',D/f'geometry_{w}.json',['--wavelength',str(w),'--L',str(case['L_um']),'--bx',str(case['beta_x_deg']),'--by',str(case['beta_y_deg']),'--id',case['id'],'--role',role]),('first','anchor_first_v2.py',D/f'first_overlap_{w}.npz',['--wavelength',str(w)])]:
  if dest.exists():continue
  print(part,role,case['id'],w,label,'start',flush=True)
  with (D/f'{label}_{w}.log').open('a',encoding='utf8') as f:
   for attempt in range(3):
    f.write(f'\nSTART attempt {attempt+1}\n');f.flush();r=subprocess.run([sys.executable,'-B','-X','utf8',str(P/script),*args],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
    if r.returncode==0:break
    time.sleep(4)
  if r.returncode or not dest.exists():print(part,case['id'],w,label,'FAILED',r.returncode,flush=True);sys.exit(1)
 print(part,role,case['id'],w,'done_s',round(time.perf_counter()-t,1),flush=True)
