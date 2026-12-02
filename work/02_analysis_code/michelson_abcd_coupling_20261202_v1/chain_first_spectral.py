import os,sys,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=Path(__file__).resolve().parent;B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/calibration";part=int(sys.argv[1]);last=[B/"L105_extra_edge_mp/second_overlap_200.npz",B/"L105_extra_edge_pm/second_overlap_200.npz"]
while not all(x.exists() for x in last):time.sleep(15)
print("200 nm second-return refinement complete; starting first-return spectral partition",part,flush=True);sys.exit(subprocess.run([sys.executable,"-B","-X","utf8",str(P/"driver_calibration_spectral.py"),str(part),"4"],cwd=R,env=os.environ.copy()).returncode)
