"""Read-only status/log/result collection using the explicit recorded job."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
HERE=Path(__file__).parent
record=json.loads((HERE/'submission.json').read_text(encoding='utf-8'))
local=Path(record['local_results']);local.mkdir(parents=True,exist_ok=True)
SSH=['ssh','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15','Paratera-scxl838']
SCP=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=15']
def call(args):
    p=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
    if p.returncode:raise RuntimeError(p.stderr)
    return p.stdout.strip()
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');args=p.parse_args()
sid=record['slurm_id'];remote=record['remote_output']
state=call(SSH+[f'sacct -X -j {sid} --format=JobID,Partition,State,ExitCode,Elapsed --parsable2 --noheader; squeue -j {sid} -h -o "%i|%P|%T|%R"'])
(local/'remote_state.txt').write_text(state+'\n',encoding='utf-8')
(local/'submission.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
for name in ['progress.json','manifest.json','summary.json','results.json','failures.json','noise_extension/progress.json','noise_extension/summary.json','noise_extension/results.json','noise_extension/failures.json','noise_extension/noise_contract.json']:
    if call(SSH+['if test -f '+shlex.quote(remote+'/'+name)+'; then echo yes; fi'])=='yes':
        path=local/name;path.parent.mkdir(parents=True,exist_ok=True)
        call(SCP+['Paratera-scxl838:'+remote+'/'+name,str(path)])
for suffix in ['out','err']:
    source=record['remote_project']+f'/expanded28_{sid}.{suffix}'
    if call(SSH+['if test -f '+shlex.quote(source)+'; then echo yes; fi'])=='yes':
        call(SCP+['Paratera-scxl838:'+source,str(local/f'slurm.{suffix}')])
if args.full:
    # Explicit known run only; tar is non-destructive and originals remain.
    archive=remote+'_full.tar.gz'
    command='test -f '+shlex.quote(archive)+' || tar -czf '+shlex.quote(archive)+' -C '+shlex.quote(remote)+' .'
    call(SSH+[command]);call(SCP+['Paratera-scxl838:'+archive,str(local/'full_results.tar.gz')])
print(state,flush=True)
