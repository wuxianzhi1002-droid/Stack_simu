"""One supplemental environment archive, separate immutable receipts and launches."""
import argparse,datetime,json,subprocess
from collect_nodes import OUT,sha,save
from cloud_ops import SSH,ALIAS,REMOTE,run
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['install','smoke','finalize','status']);p.add_argument('--run-id');a=p.parse_args()
    uuid=json.loads((OUT/'current_disk_complete.json').read_text())['uuid']
    if a.mode=='install':
        info=json.loads((OUT/'linalg_overlay.json').read_text());archive=__import__('pathlib').Path(info['archive']);assert sha(archive)==info['sha256']
        save(OUT/'linalg_upload_started.json',{'status':'STARTING_UNKNOWN','remote':REMOTE,'sha256':sha(archive)})
        command=f'set -e; test ! -e {REMOTE}/linalg_overlay.tar; dd of={REMOTE}/linalg_overlay.tar bs=4M status=none'
        with archive.open('rb') as inp,(OUT/'linalg_upload.stdout').open('xb') as so,(OUT/'linalg_upload.stderr').open('xb') as se:
            try:r=subprocess.run(SSH+[ALIAS,command],stdin=inp,stdout=so,stderr=se,timeout=500);rc=r.returncode
            except subprocess.TimeoutExpired:rc='UNKNOWN_TIMEOUT'
        save(OUT/'linalg_upload.json',{'returncode':rc,'command':command,'sha256':sha(archive)})
        if rc!=0:raise SystemExit('UNKNOWN upload; reconcile before retry')
        run('install_env_v2',f"set -e; cd {REMOTE}; echo '{sha(archive)}  linalg_overlay.tar' | sha256sum -c -; tar -xf linalg_overlay.tar; sha256sum -c linalg.sha256; sha256sum -c operations_v2.sha256; test ! -e install_v2.started; date -Is > install_v2.started; tmux new-session -d -s commercial-install-v2 'cd {REMOTE}; export CLOUD_DATA_UUID={uuid}; python3 code/install_cloud_env_v2.py > install_v2.stdout 2> install_v2.stderr; echo $? > install_v2.exit'",timeout=60)
    elif a.mode in ('smoke','finalize'):
        assert a.run_id and all(c.isalnum() or c in '_-' for c in a.run_id)
        save(OUT/(a.run_id+'_launch.json'),{'status':'STARTING_UNKNOWN','run_id':a.run_id,'mode':a.mode,'remote':REMOTE,'environment':'v2'})
        run('launch_'+a.mode,f"set -e; cd {REMOTE}; test \"$(cat install_v2.exit)\" = 0; test ! -e logs/{a.run_id}.started; test -z \"$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)\"; tmux new-session -d -s {a.run_id} 'bash {REMOTE}/code/run_wrapper_v3.sh {REMOTE} {a.mode} {a.run_id} {uuid}'; sleep 2; cat logs/{a.run_id}.started; if test -f logs/{a.run_id}.exit; then cat logs/{a.run_id}.exit; fi")
    else:
        run('env_v2_status',f'cd {REMOTE}; date -Is; for f in install_v2.exit install_v2.stdout install_v2.stderr logs/*.started logs/*.exit logs/*.stderr; do if test -f "$f"; then echo "$f"; tail -c 4000 "$f"; fi; done; nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv; tmux list-sessions || true')
