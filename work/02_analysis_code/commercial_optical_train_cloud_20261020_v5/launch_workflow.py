"""Launch exactly one serialized workflow without interrupting the existing GPU task."""
import argparse,json,subprocess
from pathlib import Path
from collect_nodes import OUT,sha,save
from cloud_ops import REMOTE,run
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--id',required=True);p.add_argument('--existing-pid',type=int,required=True);a=p.parse_args()
    assert all(c.isalnum() or c in '_-' for c in a.id) and a.existing_pid>1
    receipt=OUT/('workflow_'+a.id+'_launch.json')
    save(receipt,{'status':'STARTING_UNKNOWN','id':a.id,'existing_supervisor_pid':a.existing_pid,
         'queue_timeout_seconds':3600,'combined_compute_timeout_seconds':3600,'remote':REMOTE,
         'old_job_cancelled':False,'concurrent_GPU_execution_permitted':False})
    meta=json.loads((OUT/'workflow_overlay.json').read_text());archive=Path(meta['archive']);assert sha(archive)==meta['sha256']
    # Small source archive through the already bounded SSH helper.
    run('upload_workflow',f'set -e; test ! -e {REMOTE}/workflow_overlay.tar; dd of={REMOTE}/workflow_overlay.tar status=none',input=archive.read_bytes())
    uuid=json.loads((OUT/'current_disk_complete.json').read_text())['uuid']
    command=f"set -e; cd {REMOTE}; test \"$(cat install_v2.exit)\" = 0; echo '{sha(archive)}  workflow_overlay.tar' | sha256sum -c -; tar -xf workflow_overlay.tar; sha256sum -c workflow.sha256; test ! -e workflows/{a.id}.started; tmux new-session -d -s commercial-{a.id} 'bash {REMOTE}/code/wait_and_compute.sh {REMOTE} {a.id} {uuid} {a.existing_pid}'; sleep 2; cat workflows/{a.id}.started workflows/{a.id}.state; tmux has-session -t commercial-{a.id}"
    folder=run('launch_single_workflow',command)
    save(OUT/('workflow_'+a.id+'_confirmed.json'),{'launched':True,'id':a.id,'remote':REMOTE,'evidence':str(folder),
        'initial_state':'WAITING_FOR_EXISTING_GPU','GPU_computation_started':False,'existing_pid':a.existing_pid})
