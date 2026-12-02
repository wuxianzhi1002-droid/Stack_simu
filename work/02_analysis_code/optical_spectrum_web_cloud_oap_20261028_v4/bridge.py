"""Local single-job controller; lost SSH response is UNKNOWN, never resubmit."""
import json,shlex,subprocess,tarfile,time,uuid
from pathlib import Path
from settings import *
from ops import ssh,put,control,UnknownStatus
from results import assemble
def collect(folder,job):
    target=folder/('collection_'+uuid.uuid4().hex[:8]);target.mkdir();archive=target/'results.tar.gz'
    cmd=' '.join(map(shlex.quote,[PYTHON,REMOTE+'/code/remote_control.py','archive',job['id']]))
    with archive.open('xb') as so,(target/'stderr').open('xb') as se:
        r=subprocess.run(SSH+[cmd],stdout=so,stderr=se,timeout=120)
    if r.returncode:raise UnknownStatus('回收失败，远端结果/本地部分文件保留，不重算')
    with tarfile.open(archive) as t:
        members=t.getmembers()
        if sum(m.size for m in members)>500_000_000:raise ValueError('回收超过500MB安全上限')
        for m in members:
            if Path(m.name).is_absolute() or ':' in m.name or '\\' in m.name or '..' in Path(m.name).parts or m.issym() or m.islnk():raise ValueError('不安全回收路径')
        t.extractall(target,filter='data')
    manifest=json.loads((target/'completed.json').read_text())
    if manifest['request_sha256']!=sha(folder/'request.json'):raise ValueError('回收任务请求不匹配')
    for name,h in manifest['files'].items():
        if sha(target/name)!=h:raise ValueError('回收文件SHA不匹配：'+name)
    result=assemble(target,json.loads((folder/'request.json').read_text(encoding='utf-8')))
    save(folder/'result.json',result);save(target/'collection.json',{'time':now(),'archive_sha256':sha(archive),'remote_job':REMOTE+'/jobs/'+job['id']})
    return str(target)
def worker(folder,job,update,launch=True):
    deadline=job['created_epoch']+3600
    try:
        if launch:
            update(state='uploading',message='上传新任务；尚未启动云端计算',progress=0)
            jid=job['id'];remote=REMOTE+'/incoming/'+jid
            ssh('mkdir '+shlex.quote(remote));put(folder/'request.json',remote+'/request.json')
            if (folder/'observations.npz').exists():put(folder/'observations.npz',remote+'/observations.npz')
            update(launch_attempted=True)
            try:control('launch',jid,sha(folder/'request.json'))
            except UnknownStatus as e:update(state='unknown',message=str(e)+'；只查询同一ID，不重复提交')
        while time.time()<deadline:
            try:
                status=control('status',job['id'])
                if status['state']=='absent':raise RuntimeError('远端确认无此任务；未自动重新提交，请检查提交回执')
                remote_state=status['state']
                update(state=remote_state,message=status['message'],progress=status.get('progress',0),remote_status=status)
                if remote_state=='done':
                    update(state='collecting',message='云端已完成，正在保存到本地')
                    collection=collect(folder,job);update(state='done',message='已完成并保存到本地',progress=100,collection=collection);return
                if remote_state in ('error','cancelled'):return
            except UnknownStatus as e:update(state='unknown',message=str(e))
            time.sleep(3)
        update(state='unknown',message='本次连续监测已满一小时；停止本地等待，不重启或取消云任务',monitor_stopped=True)
    except Exception as exc:update(state='error',message=type(exc).__name__+': '+str(exc))
