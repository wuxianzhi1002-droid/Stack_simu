"""Bounded stable-alias SSH, local receipts, explicit immutable deployment."""
import argparse,json,shlex,subprocess,uuid
from settings import *
class UnknownStatus(RuntimeError):pass
def ssh(command,timeout=30):
    log=OUT/'operations'/uuid.uuid4().hex;log.mkdir(parents=True)
    with (log/'stdout').open('xb') as so,(log/'stderr').open('xb') as se:
        try:r=subprocess.run(SSH+[command],stdout=so,stderr=se,timeout=timeout);rc=r.returncode
        except subprocess.TimeoutExpired:rc='UNKNOWN_TIMEOUT'
    save(log/'receipt.json',{'time':now(),'command':command,'returncode':rc})
    if rc!=0:raise UnknownStatus(f'远程状态未知（不是排队）：{rc}；诊断记录 {log.name}；'+(log/'stderr').read_text(encoding='utf-8',errors='replace')[-1000:])
    return (log/'stdout').read_text(encoding='utf-8')
def control(action,jid,request_sha=None):
    import re
    if action not in ('launch','status','cancel','promote') or not re.fullmatch(r'cloud_[0-9a-f]{32}',jid):raise ValueError('Invalid control arguments')
    args=[PYTHON,REMOTE+'/code/remote_control.py',action,jid]
    if request_sha:args+=['--request-sha',request_sha]
    return json.loads(ssh(' '.join(map(shlex.quote,args))))
def put(source,target):
    # target is always a server-created hex directory, not a browser path.
    r=subprocess.run(SCP+[str(source),'GPU-cloud4090:'+target],capture_output=True,timeout=60)
    if r.returncode:raise UnknownStatus('上传失败/状态未知：'+r.stderr.decode(errors='replace')[-1000:])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['deploy','qualify','status','promote']);p.add_argument('--id');a=p.parse_args()
    if a.action=='deploy':
        ssh(f'test ! -e {REMOTE} && test "$(findmnt -no UUID --target /mnt/stack_simu_data)" = {DISK_UUID} && test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"')
        put(OUT/'deployment_01.tar','/mnt/stack_simu_data/STACK_simu/web_oap8769_20261021_v1.tar')
        print(ssh(f'test ! -e {REMOTE} && mkdir {REMOTE} && tar -xf {REMOTE}.tar -C {REMOTE} && mkdir {REMOTE}/jobs {REMOTE}/incoming && cd {REMOTE} && sha256sum -c code.sha256 && bash -n code/launch_job.sh'))
    elif a.action=='qualify':
        jid='cloud_'+uuid.uuid4().hex;folder=OUT/jid;folder.mkdir();save(folder/'request.json',{'kind':'qualify','parameters':DEFAULT,'time':now()})
        ssh(f'mkdir {REMOTE}/incoming/{jid}');put(folder/'request.json',REMOTE+'/incoming/'+jid+'/request.json')
        result=control('launch',jid,sha(folder/'request.json'));save(folder/'submission.json',result);print(jid,result)
    else:print(json.dumps(control(a.action,a.id),ensure_ascii=False,indent=2))
