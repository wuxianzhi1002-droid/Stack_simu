"""Read-only status/archive plus durable, idempotent launch of own job IDs."""
import argparse,json,os,re,subprocess,sys,fcntl,shlex
from pathlib import Path
from settings import REMOTE,VERSION,save,state,sha,now,validate,validate_bounds,validate_inverse_options
ROOT=Path(REMOTE)
def folder(jid):
    if not re.fullmatch(r'cloud_[0-9a-f]{32}',jid):raise ValueError('Invalid job ID')
    return ROOT/'jobs'/jid
def status(jid):
    job=folder(jid)
    ready=False
    if (ROOT/'qualification.json').exists():
        q=json.loads((ROOT/'qualification.json').read_text());ready=q.get('pass') and q.get('release_sha256')==sha(ROOT/'code.sha256')
    if not job.exists():return {'state':'absent','id':jid,'release_ready':bool(ready)}
    out={'id':jid,'state':'unknown','message':'提交状态未知；不自动重提','progress':0}
    if (job/'launch.json').exists():out.update(state='queued',message='等待云GPU共享锁（不是Slurm排队）')
    p=job/'output/progress.json'
    if p.exists():
        d=json.loads(p.read_text());out.update(d);out['state']='running';out['message']=d['stage']
        inv=job/'output/inverse_result/progress.json'
        if inv.exists():out['solver']=json.loads(inv.read_text())
    e=job/'exit_code.txt'
    if e.exists():
        rc=int(e.read_text());out['exit_code']=rc
        out.update(state='done' if rc==0 else 'cancelled' if rc==130 else 'error',message='计算已完成' if rc==0 else f'计算退出{rc}，原日志已保留')
        if rc==0 and not (job/'completed.json').exists():out.update(state='error',message='退出0但缺完成清单，不能视为结果完成')
    for name in ('started.txt','gpu_started.txt','finished.txt'):
        if (job/name).exists():out[name]=(job/name).read_text().strip()
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['launch','status','cancel','archive','promote']);p.add_argument('id');p.add_argument('--request-sha');a=p.parse_args();job=folder(a.id)
    if a.action=='status':print(json.dumps(status(a.id)))
    elif a.action=='launch':
        with (ROOT/'control.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if job.exists():
                if (job/'request.json').exists() and sha(job/'request.json')!=a.request_sha:raise ValueError('Existing ID has different request')
                print(json.dumps(status(a.id)));sys.exit(0)
            src=ROOT/'incoming'/a.id;request=src/'request.json';assert sha(request)==a.request_sha
            d=json.loads(request.read_text())
            if d['kind']=='simulate':validate(d['parameters'])
            elif d['kind']=='invert_unknown':
                validate_bounds(d.get('inverse_bounds'));validate_inverse_options(d.get('inverse_options'))
            elif d['kind']!='qualify':raise ValueError('Unknown job kind')
            job.parent.mkdir(exist_ok=True);os.rename(src,job)
            session='oapweb-'+a.id[6:]
            command='bash '+shlex.quote(str(ROOT/'code/launch_job.sh'))+' '+shlex.quote(str(job))
            subprocess.run(['tmux','new-session','-d','-s',session,command],check=True)
            save(job/'launch.json',{'time':now(),'session':session,'request_sha256':a.request_sha,'kernel_version':VERSION})
            print(json.dumps(status(a.id)))
    elif a.action=='cancel':
        if not job.exists():raise ValueError('Unknown own job')
        (job/'cancel.request').touch(exist_ok=True);print(json.dumps(status(a.id)))
    elif a.action=='archive':
        if status(a.id)['state']!='done':raise ValueError('Only completed jobs can be collected as success')
        subprocess.run(['tar','-czf','-','-C',str(job),'.'],check=True)
    elif a.action=='promote':
        if status(a.id)['state']!='done':raise ValueError('Qualification job not completed')
        q=json.loads((job/'output/qualification.json').read_text());assert q['pass'] and q['release_sha256']==sha(ROOT/'code.sha256')
        save(ROOT/'qualification.json',q);print(json.dumps(q))
