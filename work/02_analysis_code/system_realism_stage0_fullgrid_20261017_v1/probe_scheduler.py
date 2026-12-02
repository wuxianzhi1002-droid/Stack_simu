"""Read-only scheduler command resolution probe; no jobs or science run."""
from pathlib import Path
import datetime,subprocess
out=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1'
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
cmd='type -a squeue sinfo sacct; command -v squeue; command -v sinfo; command -v sacct'
try:
    p=subprocess.run(ssh+[cmd],capture_output=True,timeout=30)
    stdout,stderr,rc=p.stdout,p.stderr,p.returncode
except subprocess.TimeoutExpired as e:
    stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
(out/f'scheduler_probe_{stamp}.stdout').write_bytes(stdout)
(out/f'scheduler_probe_{stamp}.stderr').write_bytes(stderr)
print('returncode',rc);print(stdout.decode(errors='replace'));print(stderr.decode(errors='replace'))
