"""One bounded read-only pending/all-four-partition snapshot, no cancellation."""
from pathlib import Path
import datetime,json,subprocess
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_instrument_20261017_v1'
s=json.loads((OUT/'submission.json').read_text());job=s['job_id'];stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
cmd=f'date -Is; timeout 8s sacct -j {job} -n -X -P -o JobID,State,Submit,Start,End; timeout 8s squeue -j {job} -h -o "%i|%T|%R"; timeout 8s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090'
try:p=subprocess.run(ssh+[cmd],capture_output=True,timeout=35);a,e,rc=p.stdout,p.stderr,p.returncode
except subprocess.TimeoutExpired as ex:a,e,rc=ex.stdout or b'',ex.stderr or b'','UNKNOWN'
(OUT/f'pending_resources_{stamp}.stdout').write_bytes(a);(OUT/f'pending_resources_{stamp}.stderr').write_bytes(e)
print(a.decode(errors='replace'))
if rc!=0:raise RuntimeError('UNKNOWN resource snapshot; no replacement allowed')
