"""Await full physical inputs, export public FFT, then start A/C. No truth scoring."""
import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";case=sys.argv[1];D=B/"private_simulation"/case;waves=[200,204,209,214,219,224,229,234,239,249,299,324,334,349,364,374,400,449,474,489,499,509,524,549,600];refs=[200,219,224,229,249,299,349,400,449,474,499,524,549,600];env=os.environ.copy();env.update(ABCD_BLIND=case,OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
def ready():return all((D/"full13_scan"/f"gh5_{w}_polar_fast_gram.npz").exists() for w in waves) and all((D/"full13_scan"/f"gh5_refscan_{w}.npz").exists() for w in refs)
while not ready():time.sleep(20)
for name,dest,args in [("blind_scan_private.py",D/"full13_scan/eq_band/scan_13_2_mirror_path0_path1.npy",[]),("blind_fft_private.py",D/"full13_scan/eq_band_dc/fft_complex_full.npy",[]),("export_blind_observation.py",B/"blind_observations"/case/"observation.npz",[case])]:
 if dest.exists():continue
 print(case,name,"start",flush=True)
 with (D/(name+".log")).open("a",encoding="utf8") as f:r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/name),*args],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode or not dest.exists():print(case,name,"FAILED",r.returncode,flush=True);sys.exit(1)
 print(case,name,"done",flush=True)
for g in "AC":
 if (B/"fits"/case/g/"sealed_fit.json").exists():continue
 print(case,g,"blind search start",flush=True);r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/"run_abcd.py"),case,g],cwd=R,env=env)
 if r.returncode:print(case,g,"FAILED",r.returncode,flush=True);sys.exit(1)
print(case,"A/C sealed; B/D require reviewed independent calibration",flush=True)
