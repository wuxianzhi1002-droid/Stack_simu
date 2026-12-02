import os,sys,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";a=json.loads((B/"calibration_design.json").read_text())["holdouts"];env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
for w in [219,299,499]:
 for q in a:
  D=B/"holdout"/q["id"];dest=D/f"geometry_{w}.json"
  if dest.exists():continue
  args=["--wavelength",str(w),"--L",str(q["L_um"]),"--bx",str(q["beta_x_deg"]),"--by",str(q["beta_y_deg"]),"--id",q["id"],"--role","holdout"]
  print(q["id"],w,"geometry",flush=True)
  with (D/f"geometry_{w}.log").open("a",encoding="utf8") as f:
   for k in range(3):
    r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/"anchor_geometry.py"),*args],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
    if not r.returncode:break
  if r.returncode or not dest.exists():sys.exit(1)
