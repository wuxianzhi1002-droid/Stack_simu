"""Read-only process/GPU observation inside existing allocation, no new job."""
from pathlib import Path
import datetime,json,shlex,subprocess
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage01_20261017_v2'
state=json.loads((OUT/'submission.json').read_text());job=state['job_id']
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
inspection='date -Is; ps -u scxl838 -o pid,ppid,etime,state,wchan:30,args; for p in $(pgrep -u scxl838 -f "audit.py --worker closure"); do echo PID=$p; cat /proc/$p/syscall; ls -l /proc/$p/fd; done'
command=f'timeout 18s srun --jobid={job} --overlap --ntasks=1 --cpus-per-task=1 --gres=gpu:0 /bin/bash -c '+shlex.quote(inspection)
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
try:p=subprocess.run(SSH+[command],capture_output=True,timeout=30);stdout,stderr,rc=p.stdout,p.stderr,p.returncode
except subprocess.TimeoutExpired as e:stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
(OUT/f'diagnostic_{stamp}.stdout').write_bytes(stdout);(OUT/f'diagnostic_{stamp}.stderr').write_bytes(stderr)
print(stdout.decode(errors='replace'));print(stderr.decode(errors='replace'));print('status',rc)
