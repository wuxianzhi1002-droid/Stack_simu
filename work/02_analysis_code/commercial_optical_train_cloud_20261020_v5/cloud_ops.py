"""Bounded direct SSH operations using the user's stable alias; no Slurm."""
import datetime, json, subprocess, sys
from pathlib import Path
from collect_nodes import HERE, ROOT, OUT, sha, save

ALIAS='GPU-cloud4090'
HOST='36.103.199.179'
SSH=['ssh','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes',
     '-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2',
     '-o','HostKeyAlias='+HOST,'-o','StrictHostKeyChecking=yes']
REMOTE='/mnt/stack_simu_data/STACK_simu/'+HERE.name

def run(label,command,timeout=50,input=None):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    folder=OUT/(label+'_'+stamp);folder.mkdir(parents=True,exist_ok=False)
    with (folder/'stdout.log').open('xb') as so,(folder/'stderr.log').open('xb') as se:
        try:
            result=subprocess.run(SSH+[ALIAS,command],input=input,stdout=so,stderr=se,timeout=timeout)
            rc=result.returncode
        except subprocess.TimeoutExpired: rc='UNKNOWN_TIMEOUT'
    save(folder/'receipt.json',{'time_utc':stamp,'argv':SSH+[ALIAS,command],'returncode':rc,
         'source_sha256':sha(Path(__file__)),'input_sha256':__import__('hashlib').sha256(input).hexdigest() if input else None,
         'known_host_basis':'Alias key equals existing trusted IP entry; no host check disabled'})
    print(json.dumps({'returncode':rc,'evidence':str(folder)}),flush=True)
    print((folder/'stdout.log').read_text(errors='replace')[-5000:],flush=True)
    print((folder/'stderr.log').read_text(errors='replace')[-3000:],flush=True)
    if rc!=0: raise RuntimeError('Remote operation failed/unknown: '+str(folder))
    return folder

if __name__=='__main__':
    run('inventory',"hostname; date -Is; nvidia-smi; lsblk -o NAME,TYPE,SIZE,FSTYPE,UUID,MOUNTPOINTS; df -hT; python3 --version; ls -ld /usr/local/cuda*; nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv; true")
