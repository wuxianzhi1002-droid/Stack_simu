"""Audited fixed-alias direct SSH; never contacts historical cluster accounts."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
REMOTE = '/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1'
CONFIG = 'C:/Users/wuxianzhi/paratera_config'
ALIAS = 'GPU-cloud4090'
HOST = '36.103.199.179'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)

def ssh():
    result = subprocess.check_output(['ssh','-G','-F',CONFIG,ALIAS], text=True)
    settings = dict(line.split(' ',1) for line in result.splitlines() if ' ' in line)
    assert settings['hostname']==HOST and settings['user']=='ubuntu' and settings['port']=='22'
    # IP entry already exists in known_hosts. Do not accept a new key or disable verification.
    return ['ssh','-F',CONFIG,'-o','BatchMode=yes','-o','PreferredAuthentications=publickey',
            '-o','PasswordAuthentication=no','-o','StrictHostKeyChecking=yes',
            '-o','HostKeyAlias='+HOST,'-o','ConnectTimeout=8',
            '-o','ServerAliveInterval=10','-o','ServerAliveCountMax=2',ALIAS]

def query(label, script, timeout=55, check=True):
    OUT.mkdir(parents=True, exist_ok=True)
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target=OUT/(label+'_'+stamp);target.mkdir()
    data=script.encode() if isinstance(script,str) else script
    (target/'request.sh').write_bytes(data)
    command=ssh()+['bash','-s']
    meta=dict(command=command,started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
              script_sha256=hashlib.sha256(data).hexdigest(),timeout_seconds=timeout)
    try:
        result=subprocess.run(command,input=data,capture_output=True,timeout=timeout)
        (target/'stdout.txt').write_bytes(result.stdout);(target/'stderr.txt').write_bytes(result.stderr)
        meta['returncode']=result.returncode
    except subprocess.TimeoutExpired as error:
        (target/'stdout.txt').write_bytes(error.stdout or b'');(target/'stderr.txt').write_bytes(error.stderr or b'')
        meta['returncode']='TIMEOUT_UNKNOWN'
        meta['finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat();save(target/'record.json',meta)
        raise
    meta['finished_utc']=dt.datetime.now(dt.timezone.utc).isoformat();save(target/'record.json',meta)
    print(label, 'rc='+str(result.returncode), str(target), flush=True)
    if check and result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')+'\n'+result.stdout.decode(errors='replace'))
    return result.stdout.decode(errors='replace')

def upload(path, name, timeout=600):
    path=Path(path);assert name and '/' not in name and '\\' not in name
    target=OUT/('upload_'+name.replace('.','_')+'_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    target.mkdir()
    command=ssh()+['set -e; test -d '+REMOTE+'; set -C; cat > '+REMOTE+'/'+name]
    meta=dict(source=str(path),bytes=path.stat().st_size,sha256=sha(path),command=command,
              started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),timeout_seconds=timeout)
    with path.open('rb') as source:
        result=subprocess.run(command,stdin=source,capture_output=True,timeout=timeout)
    (target/'stdout.txt').write_bytes(result.stdout);(target/'stderr.txt').write_bytes(result.stderr)
    meta.update(returncode=result.returncode,finished_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    save(target/'upload.json',meta)
    print('UPLOAD',name,meta['bytes'],'rc='+str(result.returncode),flush=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace'))
    actual=query('verify_upload',"set -e\ncd "+REMOTE+"\nprintf '%s  %s\\n' '"+meta['sha256']+"' '"+name+"' | sha256sum -c -\n")
    print(actual,flush=True)

if __name__=='__main__':
    print(query('fresh_cloud_inventory',(HERE/'probe_host.sh').read_bytes()))
