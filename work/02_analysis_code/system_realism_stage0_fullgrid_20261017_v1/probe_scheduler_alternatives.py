"""Read-only alternative live scheduler queries; failures are UNKNOWN."""
from pathlib import Path
import datetime,json,subprocess
out=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_stage0_fullgrid_20261017_v1'
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
commands={
 'local_squeue':'timeout 15s squeue --local -u scxl838 -h -o "%i|%j|%T"',
 'scontrol_jobs':'timeout 15s scontrol show jobs --oneliner',
}
rows=[]
for label,cmd in commands.items():
    try:
        p=subprocess.run(ssh+[cmd],capture_output=True,timeout=30)
        stdout,stderr,rc=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:
        stdout,stderr,rc=e.stdout or b'',e.stderr or b'','UNKNOWN'
    (out/f'alternative_{label}_{stamp}.stdout').write_bytes(stdout)
    (out/f'alternative_{label}_{stamp}.stderr').write_bytes(stderr)
    rows.append(dict(label=label,command=cmd,returncode=rc,bytes=len(stdout)))
    print(label,rc,stdout.decode(errors='replace')[:2000],stderr.decode(errors='replace')[:500],flush=True)
(out/f'alternative_scheduler_{stamp}.json').write_text(json.dumps(rows,indent=2))
