"""Bounded read-only cluster/storage snapshot. Never submits or cancels jobs."""
from pathlib import Path
import datetime,json,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
def query(command,label,limit=40):
    OUT.mkdir(parents=True,exist_ok=True);stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f');base=OUT/(label+'_'+stamp)
    try:r=subprocess.run(SSH+[command],capture_output=True,timeout=limit);stdout,stderr,rc=r.stdout,r.stderr,r.returncode
    except subprocess.TimeoutExpired as ex:stdout,stderr,rc=ex.stdout or b'',ex.stderr or b'','UNKNOWN'
    base.with_suffix('.stdout').write_bytes(stdout);base.with_suffix('.stderr').write_bytes(stderr)
    base.with_suffix('.json').write_text(json.dumps({'command':command,'returncode':rc,'time':stamp},indent=2),encoding='utf-8')
    print(stdout.decode(errors='replace'),flush=True)
    if rc!=0:raise RuntimeError(f'{label}: status unknown/failed; retained evidence, no resubmit')
    return stdout.decode(errors='replace')
if __name__=='__main__':
    query('date -Is; timeout 15s squeue -u scxl838 -h -o "%i|%j|%T|%P|%M"; timeout 15s sacct -j 1716673 -X -n -P -o JobID,State,ExitCode,End; timeout 15s sinfo -p gpu_5090,hp_5090,gpu_4090,hp_4090; df -h /data/run01/scxl838; module avail cuda 2>&1 | tail -n 12','preflight')
