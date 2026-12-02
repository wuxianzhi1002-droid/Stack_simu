import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/private_simulation"
waves=[200,204,209,214,219,224,229,234,239,249,299,324,334,349,364,374,400,449,474,489,499,509,524,549,600]
part=int(sys.argv[1]);total=int(sys.argv[2]);env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
jobs=[(c,w) for c in ["blind_1","blind_2","blind_3"] for w in waves if not(c=="blind_1" and w==200)]
for j,(c,w) in enumerate(jobs):
 if j%total!=part:continue
 D=B/c;out=D/"full13_scan"/f"gh5_{w}_polar_fast_gram.npz"
 if out.exists():continue
 geo=D/f"ray_lct_all_{w}.json"
 while not geo.exists():time.sleep(10)
 env["ABCD_BLIND"]=c;t=time.perf_counter();print(part,c,w,"start",flush=True)
 with (D/f"modes_{w}.log").open("a",encoding="utf8") as f:r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/"blind_modes_private.py"),"--wavelength",str(w)],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode or not out.exists():print(part,c,w,"FAILED",r.returncode,flush=True);sys.exit(1)
 print(part,c,w,"done_s",round(time.perf_counter()-t,1),flush=True)
