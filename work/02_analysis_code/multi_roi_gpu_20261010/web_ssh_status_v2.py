"""Bounded single-session web status bridge; no physical-model dependencies."""
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime
from pathlib import Path
import json
import re
import shlex
import subprocess
import threading
import time
import uuid

VERSION = '20261017-ssh-status-v2'
QUERY_TIMEOUT = 30
SSH = ['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config',
       '-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ConnectionAttempts=1',
       '-o','ServerAliveInterval=10','-o','ServerAliveCountMax=3','Paratera-scxl838']
_context = ContextVar('web_ssh_context', default=(None, None))


class SSHQueryError(RuntimeError):
    """Communication failure, not a Slurm failure or pending-state observation."""


class RemoteCommandError(RuntimeError):
    """SSH connected, but the requested remote command returned an error."""


@contextmanager
def query_context(folder, callback):
    token = _context.set((Path(folder), callback))
    try:
        yield
    finally:
        _context.reset(token)


def ssh(command, timeout=QUERY_TIMEOUT):
    folder, callback = _context.get()
    started = time.monotonic()
    evidence = None
    if folder is not None:
        evidence = folder/'ssh_queries'/uuid.uuid4().hex
        evidence.mkdir(parents=True, exist_ok=False)
    output = {'stdout': [], 'stderr': []}
    lock = threading.Lock()
    def emit(stage):
        if callback:
            callback(dict(stage=stage, elapsed_seconds=round(time.monotonic()-started, 3),
                          timeout_seconds=timeout, version=VERSION))
    emit('connecting')
    process = subprocess.Popen(SSH+[command], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    eventfile = (evidence/'events.jsonl').open('w', encoding='utf-8') if evidence else None
    def drain(pipe, label):
        raw = (evidence/(label+'.log')).open('wb') if evidence else None
        try:
            for line in iter(pipe.readline, b''):
                if raw:
                    raw.write(line); raw.flush()
                text = line.decode('utf-8', errors='replace')
                with lock:
                    output[label].append(text)
                    if eventfile:
                        eventfile.write(json.dumps(dict(seconds=time.monotonic()-started,
                            stream=label,line=text.rstrip()),ensure_ascii=False)+'\n'); eventfile.flush()
                    if label=='stdout':
                        # Only fixed protocol markers are surfaced to the page, never raw shell output.
                        if '__WEB_QUERY_' in text and '_BEGIN__' in text:
                            emit('receiving')
        finally:
            if raw: raw.close()
    threads = [threading.Thread(target=drain, args=(getattr(process,k),k), daemon=True)
               for k in ('stdout','stderr')]
    for thread in threads: thread.start()
    timed_out = False
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.kill(); process.wait()
    finally:
        for thread in threads: thread.join(timeout=1)
        if eventfile: eventfile.close()
    result = dict(version=VERSION,seconds=time.monotonic()-started,timeout=timed_out,
                  returncode=process.returncode)
    if evidence:
        (evidence/'query.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    if timed_out or process.returncode:
        emit('timeout' if timed_out else 'connection_error')
        detail=''.join(output['stderr'])[-600:]
        if not timed_out and process.returncode!=255:
            emit('remote_command_error')
            raise RemoteCommandError('远程命令执行失败（SSH已连接，不是连接超时）: '+detail)
        raise SSHQueryError(('SSH查询超过30秒，远程状态未知' if timed_out else 'SSH通信失败，远程状态未知')+': '+detail)
    emit('received')
    return ''.join(output['stdout']).strip()


def parse_snapshot(text, token, sid):
    def section(name):
        begin=f'__WEB_QUERY_{token}_{name}_BEGIN__\n'
        end=f'__WEB_QUERY_{token}_{name}_END__:'
        if begin not in text or end not in text:
            raise SSHQueryError('远程查询响应不完整，状态未知')
        body=text.split(begin,1)[1]
        value,tail=body.split(end,1)
        try: code=int(tail.splitlines()[0])
        except ValueError: raise SSHQueryError('远程查询返回码无效，状态未知')
        return value.strip(),code
    account,account_rc=section('ACCOUNT')
    queue,queue_rc=section('QUEUE')
    progress,progress_rc=section('PROGRESS')
    stderr,stderr_rc=section('STDERR')
    stdout,stdout_rc=section('STDOUT')
    rows=[line.split('|') for line in account.splitlines() if line.startswith(sid+'|')]
    row=next((r for r in rows if len(r)>=7),None) if account_rc==0 else None
    state=row[1].split()[0].rstrip('+') if row else 'UNKNOWN'
    queue_rows=[line.split('|') for line in queue.splitlines() if line.startswith(sid+'|')]
    live=queue_rows[0] if queue_rc==0 and queue_rows else None
    if live and len(live)>=4: state=live[1].split()[0].rstrip('+')
    parsed_progress=None
    if progress_rc==0 and progress:
        try:
            value=json.loads(progress)
            if isinstance(value,dict): parsed_progress=value
        except json.JSONDecodeError: pass  # Partially replaced progress is not a job failure.
    timing=dict(submit=row[3],start=row[4],end=row[5],elapsed=row[6]) if row else {}
    if row:
        try:
            submitted,started=datetime.fromisoformat(row[3]),datetime.fromisoformat(row[4])
            timing['queue_seconds']=(started-submitted).total_seconds()
            ended=datetime.fromisoformat(row[5])
            timing['runtime_seconds']=(ended-started).total_seconds()
        except ValueError: pass
    return dict(state=state,progress=parsed_progress,stderr_tail=stderr,stdout_tail=stdout,
                timing=timing,exit_code=row[2] if row else None,
                estimated_start=live[2] if live and len(live)>=4 else None,
                reason=live[3] if live and len(live)>=4 else None,
                command_codes=dict(account=account_rc,queue=queue_rc,progress=progress_rc,
                                   stderr=stderr_rc,stdout=stdout_rc))


def query_status(sid, remote_folder):
    sid=str(sid)
    if not re.fullmatch(r'\d+',sid): raise ValueError('Invalid Slurm job ID')
    token=uuid.uuid4().hex
    def section(name,command):
        return (f"printf '__WEB_QUERY_{token}_{name}_BEGIN__\\n'; {command}; "
                f"printf '\\n__WEB_QUERY_{token}_{name}_END__:%s\\n' \"$?\"; ")
    def file_command(name,limit):
        path=shlex.quote(remote_folder+'/'+name)
        return f'if test -f {path}; then timeout 3s tail -c {limit} {path}; else true; fi'
    command=section('ACCOUNT',f'timeout 6s sacct -X -n -P -j {sid} --format=JobIDRaw,State,ExitCode,Submit,Start,End,Elapsed')
    command+=section('QUEUE',f'timeout 4s squeue -h -j {sid} -o "%i|%T|%S|%R"')
    command+=section('PROGRESS',file_command('result/progress.json',16384))
    command+=section('STDERR',file_command('stderr.log',8192))
    command+=section('STDOUT',file_command('stdout.log',8192))
    return parse_snapshot(ssh(command),token,sid)
