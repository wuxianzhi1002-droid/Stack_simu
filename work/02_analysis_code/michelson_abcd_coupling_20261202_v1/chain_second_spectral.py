import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";part=int(sys.argv[1]);last=[B/"holdout/hold_C/second_overlap_600.npz",B/"holdout/hold_B/second_overlap_600.npz"][part]
while not last.exists():time.sleep(15)
print("previous second-path partition complete; starting spectral anchors",flush=True);sys.exit(subprocess.run([sys.executable,"-B","-X","utf8",str(P/"driver_second_spectral.py"),str(part),"2"],cwd=R,env=os.environ.copy()).returncode)
