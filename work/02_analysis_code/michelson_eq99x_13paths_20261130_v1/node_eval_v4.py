import sys,subprocess,argparse,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1';BASE=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';I=BASE/'corrected_v2';O=BASE/'corrected_v4';a=argparse.ArgumentParser();a.add_argument('waves',nargs='+',type=int);a=a.parse_args()
for w in a.waves:
 dst=O/f'gh5_{w}_polar_fast.json'
 if dst.exists():print(w,'already validated output; skip',flush=True);continue
 assert (I/f'field_interface_{w}.json').exists() and (BASE/f'ray_lct_all_{w}.json').exists(),f'missing field or ray for {w}'
 log=O/f'node_{w}.log';t=time.monotonic();print(w,'corrected propagation start',flush=True)
 with log.open('a',encoding='utf8') as f:
  f.write('\nBEGIN corrected propagation\n');f.flush();res=subprocess.run([sys.executable,'-B','-X','utf8',str(P/'gh5_lct_fast_v4.py'),'--wavelength',str(w)],cwd=R,stdout=f,stderr=subprocess.STDOUT)
 if res.returncode or not dst.exists():print(w,'FAILED',res.returncode,'log',log,flush=True);sys.exit(1)
 print(w,'completed',round(time.monotonic()-t,1),'s',flush=True)
