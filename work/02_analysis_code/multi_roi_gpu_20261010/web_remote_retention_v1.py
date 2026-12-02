"""Archive terminal web jobs locally; remove only individually hash-verified remote files."""
from pathlib import Path, PurePosixPath
from datetime import datetime
import hashlib
import json
import shlex
import shutil
import subprocess
import tarfile
from web_ssh_status_v2 import ssh, SSH

VERSION='20261017-local-archive-single-file-prune-v1'

def digest_file(path):
    h=hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda:handle.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def validate_archive(archive_path, manifest, destination):
    """Extract regular files only, with exact manifest membership and digest closure."""
    expected={row['relative']:row for row in manifest['files']}
    seen=set()
    with tarfile.open(archive_path,'r:') as archive:
        for entry in archive:
            relative=PurePosixPath(entry.name)
            if relative.is_absolute() or '..' in relative.parts:raise RuntimeError('Unsafe archive member')
            name=str(relative)
            if name=='.' or entry.isdir():continue
            if not entry.isfile() or name not in expected:raise RuntimeError('Unexpected archive file: '+name)
            target=destination.joinpath(*relative.parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(entry) as source,target.open('xb') as output:shutil.copyfileobj(source,output)
            row=expected[name]
            if target.stat().st_size!=row['size'] or digest_file(target)!=row['sha256']:raise RuntimeError('Archive hash mismatch: '+name)
            seen.add(name)
    if seen!=set(expected):raise RuntimeError('Archive incomplete')
    return seen

def archive_and_prune(remote_folder, folder, job, notify):
    # Existing code only creates server-generated gpu_<hex> folders below this fixed root.
    root=PurePosixPath('/vast/scxl838/multi_roi_gpu_20261010_v01/web_jobs')
    remote=PurePosixPath(remote_folder)
    if remote.parent!=root or remote.name!=folder.name or not remote.name.startswith('gpu_'):
        raise ValueError('Unexpected web job folder')
    archive_dir=folder/'remote_archive'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    archive_dir.mkdir(parents=True,exist_ok=False)
    code='''from pathlib import Path
import hashlib,json,os,sys,subprocess
p=Path(sys.argv[1]); sid=sys.argv[2]
receipt=p/'slurm_id.txt'
if not sid and receipt.is_file():sid=receipt.read_text().strip().split(';')[0]
if sid and not sid.isdigit():raise RuntimeError('Uncertain submission receipt')
if not sid and (p/'job.sbatch').exists():raise RuntimeError('Submitted-script state unconfirmed; retain remote files')
if sid:
    r=subprocess.run(['sacct','-X','-n','-P','-j',sid,'--format=State'],capture_output=True,text=True,timeout=6)
    state=r.stdout.strip().split('|')[0].split()[0] if r.stdout.strip() else 'UNKNOWN'
    if r.returncode or not state.startswith(('COMPLETED','FAILED','CANCELLED','TIMEOUT','OUT_OF_MEMORY','NODE_FAIL','PREEMPTED')):
        raise RuntimeError('Remote job not confirmed terminal: '+state)
rows=[]
if p.is_dir():
    for current,dirs,names in os.walk(p,followlinks=False):
        if any((Path(current)/name).is_symlink() for name in dirs+names):raise RuntimeError('Symlinks not archived')
        for name in names:
            f=Path(current)/name;st=f.stat();h=hashlib.sha256()
            with f.open('rb') as stream:
                for b in iter(lambda:stream.read(4*1024*1024),b''):h.update(b)
            rows.append(dict(relative=str(f.relative_to(p)),size=st.st_size,mtime_ns=st.st_mtime_ns,sha256=h.hexdigest()))
print(json.dumps({'files':rows,'folder_exists':p.is_dir()}))
'''
    manifest=json.loads(ssh('python3 -B -c '+shlex.quote(code)+' '+shlex.quote(remote_folder)+' '+shlex.quote(str(job.get('slurm_id','')))))
    (archive_dir/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    if not manifest['folder_exists']:return dict(version=VERSION,status='no_remote_folder',archive=str(archive_dir))
    target=archive_dir/'remote_files.tar'
    with target.open('xb') as output,(archive_dir/'transfer.stderr.log').open('wb') as error:
        process=subprocess.Popen(SSH+['tar -c -f - -C '+shlex.quote(remote_folder)+' .'],stdin=subprocess.DEVNULL,stdout=output,stderr=error)
        try:code=process.wait(timeout=180)
        except subprocess.TimeoutExpired:process.kill();process.wait();raise
    if code:raise RuntimeError('Remote archive transfer failed; no remote file deleted')
    validate_archive(target,manifest,archive_dir/'files')
    (archive_dir/'verified.json').write_text(json.dumps(dict(verified=True,files=len(manifest['files']),archive_sha256=digest_file(target))),encoding='utf-8')
    # One explicit file per request; no recursive or wildcard deletion. This protocol
    # never receives a list of deletion targets in one request and never removes directories.
    delete_code='''from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]);print('READY',flush=True)
for line in sys.stdin:
    try:
        row=json.loads(line); rel=Path(row['relative'])
        assert not rel.is_absolute() and '..' not in rel.parts
        p=root/rel;assert p!=root and p.resolve().is_relative_to(root.resolve())
        assert p.is_file() and not p.is_symlink()
        st=p.stat();assert st.st_size==row['size'] and st.st_mtime_ns==row['mtime_ns']
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
        assert h.hexdigest()==row['sha256']
        p.unlink()
        print(json.dumps({'path':str(p),'status':'deleted','bytes':row['size']}),flush=True)
    except Exception as error:
        print(json.dumps({'status':'ERROR','error':repr(error)}),flush=True)
'''
    args=[a for a in SSH if a!='-n']
    deleted=0
    with (archive_dir/'cleanup.stderr.log').open('wb') as error,(archive_dir/'deletion_journal.jsonl').open('w',encoding='utf-8') as journal:
        process=subprocess.Popen(args+['python3 -u -B -c '+shlex.quote(delete_code)+' '+shlex.quote(remote_folder)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=error)
        import queue,threading
        responses=queue.Queue()
        def receive():
            for line in iter(process.stdout.readline,b''):responses.put(line)
            responses.put(b'')
        threading.Thread(target=receive,daemon=True).start()
        try:
            if responses.get(timeout=30).strip()!=b'READY':raise RuntimeError('Cleanup connection not ready; local archive retained')
            for row in manifest['files']:
                process.stdin.write((json.dumps(row)+'\n').encode());process.stdin.flush()
                response=json.loads(responses.get(timeout=30))
                journal.write(json.dumps(response,ensure_ascii=False)+'\n');journal.flush()
                if response.get('status')!='deleted':raise RuntimeError('File cleanup stopped: '+str(response))
                deleted+=1
                job['retention_progress']=dict(verified_files=len(manifest['files']),removed_files=deleted)
                notify()
        finally:
            process.stdin.close()
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:process.kill();process.wait()
    return dict(version=VERSION,status='archived_and_pruned',archive=str(archive_dir),files=deleted,
                bytes=sum(row['size'] for row in manifest['files']),empty_remote_directories_preserved=True)
