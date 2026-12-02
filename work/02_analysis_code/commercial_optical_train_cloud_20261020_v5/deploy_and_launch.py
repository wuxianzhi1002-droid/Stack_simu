"""Single-copy direct-cloud deployment/launch; every operation has immutable receipts."""
import argparse,datetime,hashlib,json,subprocess,tarfile,shutil
from pathlib import Path
from collect_nodes import HERE,OUT,sha,save
from cloud_ops import SSH,ALIAS,REMOTE,run

def overlay():
    folder=OUT/'operations_overlay_01';folder.mkdir(exist_ok=False)
    files={f'code/{name}':HERE/name for name in ('finish_environment.py','run_cloud_v2.sh','run_wrapper_v2.sh')}
    # Freeze source hashes for the added non-scientific bootstrap separately.
    with (folder/'operations.sha256').open('x',newline='\n') as f:
        for name,path in files.items():f.write(sha(path)+'  '+name+'\n')
    files['operations.sha256']=folder/'operations.sha256'
    archive=folder/'overlay.tar'
    with tarfile.open(archive,'x') as t:
        for name,path in files.items():t.add(path,arcname=name,recursive=False)
    return archive

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['deploy','install','smoke','finalize','status','collect'])
    p.add_argument('--run-id');a=p.parse_args()
    disk=json.loads((OUT/'current_disk_complete.json').read_text());assert disk['pass'];uuid=disk['uuid']
    if a.mode=='deploy':
        bundle=OUT/'deployment_cloud_v5_01.tar';meta=json.loads((OUT/'deployment_cloud_v5_01.json').read_text())
        assert sha(bundle)==meta['archive_sha256'] and meta['pass']
        extra=overlay()
        run('create_cloud_root',f'set -e; test "$(hostname)" = cvm-para-ubuntu-20261020195904; test "$(findmnt -no UUID /mnt/stack_simu_data)" = {uuid}; test ! -e {REMOTE}; mkdir {REMOTE}')
        # Stream one archive to a new exact file; UNKNOWN is never blindly retried.
        save(OUT/'upload_started.json',{'remote':REMOTE,'archive_sha256':sha(bundle),'status':'STARTING_UNKNOWN'})
        for label,source,name in [('upload',bundle,'deployment.tar'),('overlay',extra,'overlay.tar')]:
            stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
            command=f'set -e; test ! -e {REMOTE}/{name}; dd of={REMOTE}/{name} bs=4M status=none'
            with source.open('rb') as inp,(OUT/(label+'_'+stamp+'.stdout')).open('xb') as so,(OUT/(label+'_'+stamp+'.stderr')).open('xb') as se:
                try:r=subprocess.run(SSH+[ALIAS,command],stdin=inp,stdout=so,stderr=se,timeout=500);rc=r.returncode
                except subprocess.TimeoutExpired:rc='UNKNOWN_TIMEOUT'
            save(OUT/(label+'_'+stamp+'.json'),{'returncode':rc,'command':command,'archive_sha256':sha(source)})
            if rc!=0:raise SystemExit('Upload failed/UNKNOWN; do not blindly retry')
        run('unpack_cloud',f"set -e; cd {REMOTE}; echo '{sha(bundle)}  deployment.tar' | sha256sum -c -; echo '{sha(extra)}  overlay.tar' | sha256sum -c -; tar -xf deployment.tar; tar -xf overlay.tar; sha256sum -c code.sha256; sha256sum -c inputs.sha256; sha256sum -c wheels.sha256; sha256sum -c operations.sha256",timeout=150)
        save(OUT/'deployment_complete.json',{'pass':True,'remote':REMOTE,'data_disk_uuid':uuid,'bundle_sha256':sha(bundle)})
    elif a.mode=='install':
        assert json.loads((OUT/'deployment_complete.json').read_text())['pass']
        save(OUT/'install_started.json',{'remote':REMOTE,'status':'STARTING_UNKNOWN'})
        run('launch_install',f"set -e; cd {REMOTE}; test ! -e install.started; date -Is > install.started; tmux new-session -d -s commercial-install 'cd {REMOTE}; export CLOUD_DATA_UUID={uuid}; python3 code/install_cloud.py > install.stdout 2> install.stderr; rc=$?; if test $rc = 0; then .venv_gpu/bin/python code/finish_environment.py >> install.stdout 2>> install.stderr; rc=$?; fi; echo $rc > install.exit'")
    elif a.mode in ('smoke','finalize'):
        assert a.run_id and all(c.isalnum() or c in '_-' for c in a.run_id)
        receipt=OUT/(a.run_id+'_launch.json')
        save(receipt,{'run_id':a.run_id,'mode':a.mode,'remote':REMOTE,'data_disk_uuid':uuid,'status':'STARTING_UNKNOWN'})
        run('launch_'+a.mode,f"set -e; cd {REMOTE}; test \"$(cat install.exit)\" = 0; test ! -e logs/{a.run_id}.started; test -z \"$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)\"; tmux new-session -d -s {a.run_id} 'bash {REMOTE}/code/run_wrapper_v2.sh {REMOTE} {a.mode} {a.run_id} {uuid}'; sleep 2; cat logs/{a.run_id}.started; if test -f logs/{a.run_id}.exit; then cat logs/{a.run_id}.exit; fi")
    elif a.mode=='status':
        run('cloud_status',f'cd {REMOTE}; date -Is; tmux list-sessions || true; nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv; for f in install.exit install.stdout install.stderr logs/*.started logs/*.exit logs/*.stderr; do if test -f "$f"; then echo "$f"; tail -c 5000 "$f"; fi; done')
    elif a.mode=='collect':
        assert a.run_id and all(c.isalnum() or c in '_-' for c in a.run_id)
        folder=OUT/(a.run_id+'_collection');folder.mkdir(exist_ok=False)
        command=f'cd {REMOTE}; test -e logs/{a.run_id}.exit && tar -czf - logs/{a.run_id}.started logs/{a.run_id}.stdout logs/{a.run_id}.stderr logs/{a.run_id}.exit output/job_{a.run_id} '+('output/fullband_job_'+a.run_id if a.run_id.startswith('fullband') else '')
        with (folder/'output.tar.gz').open('xb') as so,(folder/'collect.stderr').open('xb') as se:
            r=subprocess.run(SSH+[ALIAS,command],stdout=so,stderr=se,timeout=180)
        save(folder/'receipt.json',{'returncode':r.returncode,'command':command,'archive_sha256':sha(folder/'output.tar.gz')})
        assert r.returncode==0
        with tarfile.open(folder/'output.tar.gz') as t:
            for m in t.getmembers():assert not m.name.startswith('/') and '..' not in Path(m.name).parts and not m.issym() and not m.islnk()
            t.extractall(folder,filter='data')
        print(str(folder),flush=True)
