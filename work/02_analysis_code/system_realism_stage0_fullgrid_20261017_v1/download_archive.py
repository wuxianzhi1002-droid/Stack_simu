"""Complete frozen-chunk archive download, no Windows long-path extraction."""
from pathlib import Path
import argparse,datetime,hashlib,json,subprocess
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1'
ap=argparse.ArgumentParser();ap.add_argument('--receipt',type=Path,required=True);a=ap.parse_args()
assert a.receipt.resolve().parent==OUT.resolve();s=json.loads(a.receipt.read_text());job=s['job_id'];dest=s['remote']
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S');path=OUT/f'full_archive_{job}_{stamp}.tar'
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
print('Downloading full archive for job '+job,flush=True)
try:p=subprocess.run(ssh+[f'cd {dest} && tar -cf - output realism01_{job}.out realism01_{job}.err'],capture_output=True,timeout=150)
except subprocess.TimeoutExpired as e:
    path.with_suffix('.partial.tar').write_bytes(e.stdout or b'');path.with_suffix('.stderr').write_bytes(e.stderr or b'')
    raise RuntimeError('UNKNOWN download timeout: partial archive retained; not complete')
path.write_bytes(p.stdout);path.with_suffix('.stderr').write_bytes(p.stderr)
assert p.returncode==0,'Download/archive failed; retained evidence is not complete'
meta=dict(archive=str(path),job_id=job,bytes=path.stat().st_size,sha256=hashlib.sha256(p.stdout).hexdigest(),tar_returncode=p.returncode)
path.with_suffix('.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta),flush=True)
