import sys,subprocess,argparse,time
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1';B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';O=B/'corrected_v4';a=argparse.ArgumentParser();a.add_argument('waves',nargs='+',type=int);a=a.parse_args()
for w in a.waves:
 dest=O/f'gh5_refscan_{w}.npz'
 if dest.exists():print(w,'refscan already saved; skip',flush=True);continue
 assert (B/f'ray_reference_scan_{w}.json').exists() and (B/'corrected_v2'/f'field_interface_{w}.json').exists();t=time.monotonic();print(w,'reference scan start',flush=True)
 with (O/f'refnode_{w}.log').open('a',encoding='utf8') as f:
  f.write('\nBEGIN corrected reference scan\n');f.flush();z=subprocess.run([sys.executable,'-B','-X','utf8',str(P/'gh5_refscan_v4.py'),'--wavelength',str(w)],cwd=R,stdout=f,stderr=subprocess.STDOUT)
 if z.returncode or not dest.exists():print(w,'failed code',z.returncode,flush=True);sys.exit(1)
 print(w,'reference scan done',round(time.monotonic()-t,1),'s',flush=True)
