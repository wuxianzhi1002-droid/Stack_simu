import os,sys,json,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";spec=json.loads((B/"calibration_development_324_449_design.json").read_text());part=int(sys.argv[1]);total=int(sys.argv[2]);jobs=[(a,w) for w in spec["first_wavelengths_nm"] for a in spec["calibration"]+spec["holdouts"]];env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
for j,(a,w) in enumerate(jobs):
 if j%total!=part:continue
 role="holdout" if a["role"]=="independent_holdout" else "calibration";D=B/role/a["id"];out=D/f"second_overlap_{w}.npz"
 if out.exists():continue
 while not (D/f"geometry_{w}.json").exists():time.sleep(10)
 env.update(ABCD_ROLE=role,ABCD_ANCHOR=a["id"]);t=time.perf_counter();print(part,role,a["id"],w,"start",flush=True)
 with (D/f"second_{w}.log").open("a",encoding="utf8") as f:r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/"anchor_second.py"),"--wavelength",str(w)],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode or not out.exists():print("FAILED",a["id"],w,flush=True);sys.exit(1)
 print(part,role,a["id"],w,"done",round(time.perf_counter()-t,1),flush=True)
