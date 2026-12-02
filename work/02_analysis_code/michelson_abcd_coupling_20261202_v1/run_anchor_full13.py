import sys,os,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;env=os.environ.copy();env.update(ABCD_ANCHOR="hold_B",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
for name in ["anchor_geometry_all.py","anchor_full13.py"]:
 print(name,"start",flush=True);r=subprocess.run([sys.executable,"-B","-X","utf8",str(P/name),"--wavelength","200"],cwd=R,env=env)
 if r.returncode:sys.exit(r.returncode)
