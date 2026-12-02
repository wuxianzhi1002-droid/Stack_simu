"""Bounded, read-only route reconciliation after account/cluster restoration.

Never changes SSH configuration, uploads files, or submits a job. Retains raw
stdout/stderr locally. The old N50 route is a historical comparison, not an
automatic fallback or authorization to resume on an unverified cluster.
"""
import datetime,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets'/HERE.name
BASE=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes',
      '-o','PreferredAuthentications=publickey','-o','PasswordAuthentication=no',
      '-o','ConnectTimeout=8','-o','ServerAliveInterval=4','-o','ServerAliveCountMax=2']

def run(label,args,limit=25):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    stem=OUT/(stamp+'_'+label)
    try:
        p=subprocess.run(args,capture_output=True,timeout=limit)
        code,out,err=p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired as e:code,out,err='UNKNOWN',e.stdout or b'',e.stderr or b''
    stem.with_suffix('.stdout').write_bytes(out);stem.with_suffix('.stderr').write_bytes(err)
    record={'label':label,'time_utc':stamp,'argv':args,'returncode':code,
            'stdout':out.decode('utf-8',errors='replace'),'stderr':err.decode('utf-8',errors='replace')}
    stem.with_suffix('.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record),flush=True);return record

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    resolved=subprocess.run(['ssh','-G','-F','C:/Users/wuxianzhi/paratera_config','Paratera-scxl838'],capture_output=True,timeout=10)
    selected='\n'.join(line for line in resolved.stdout.decode().splitlines() if line.split(' ',1)[0] in ('user','hostname','port','identityfile'))
    (OUT/'resolved_route_01.txt').write_text(selected,encoding='utf-8')
    command='date -Is; whoami; hostname; pwd; timeout 8s scontrol ping; timeout 8s squeue -u scxl838'
    current=run('configured_route',BASE+['Paratera-scxl838',command])
    if current['returncode']!=0:
        run('historical_N50_read_only',BASE+['-l','scxl838@BSCC-N50R5','Paratera-scxl838',command])
