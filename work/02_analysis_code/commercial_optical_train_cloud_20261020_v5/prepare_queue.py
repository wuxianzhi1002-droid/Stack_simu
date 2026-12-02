"""Freeze a CPU readback-gate port and sequential direct-cloud workflow."""
import ast,json,tarfile
from collect_nodes import HERE,ROOT,OUT,sha,save
if __name__=='__main__':
    old=(ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/verify_smoke.py').read_text()
    oldimport='from build import ROOT, sha, save'
    newimport="from cloud_runtime import sha, save\nROOT = Path(__file__).resolve().parent.parent"
    oldcpu="ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v2/cpu_smoke_01/reference.npz'"
    newcpu="ROOT / 'data/smoke/CPU_reference.npz'"
    assert old.count(oldimport)==1 and old.count(oldcpu)==1
    port=old.replace(oldimport,newimport).replace(oldcpu,newcpu)
    assert ast.dump(ast.parse(port.replace(newimport,oldimport).replace(newcpu,oldcpu)))==ast.dump(ast.parse(old))
    with (HERE/'remote_verify_smoke.py').open('x',encoding='utf-8',newline='\n') as f:f.write(port)
    source=(HERE/'run_cloud_v3.sh').read_text()
    previous='exec 9> /mnt/stack_simu_data/.stack_simu_gpu.lock\nflock -n 9 || { echo \'Another cooperating cloud GPU task is active\'; exit 81; }'
    replacement='test "${CLOUD_WORKFLOW_LOCKED:-}" = yes\ntest -e /proc/self/fd/9\nflock -n 9 || exit 81'
    assert source.count(previous)==1
    source=source.replace(previous,replacement).replace('sha256sum -c operations_v2.sha256','sha256sum -c operations_v2.sha256\nsha256sum -c workflow.sha256')
    with (HERE/'run_cloud_v4.sh').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
    wrapper=(HERE/'run_wrapper_v3.sh').read_text().replace('run_cloud_v3.sh','run_cloud_v4.sh')
    with (HERE/'run_wrapper_v4.sh').open('x',encoding='utf-8',newline='\n') as f:f.write(wrapper)
    folder=OUT/'workflow_overlay_01';folder.mkdir(exist_ok=False)
    names=('remote_verify_smoke.py','run_cloud_v4.sh','run_wrapper_v4.sh','compute_pipeline.sh','wait_and_compute.sh')
    files={'code/'+name:HERE/name for name in names}
    with (folder/'workflow.sha256').open('x',newline='\n') as f:
        for name,path in files.items():f.write(sha(path)+'  '+name+'\n')
    files['workflow.sha256']=folder/'workflow.sha256'
    archive=folder/'overlay.tar'
    with tarfile.open(archive,'x') as t:
        for name,path in files.items():t.add(path,arcname=name,recursive=False)
    save(OUT/'workflow_overlay.json',{'sha256':sha(archive),'archive':str(archive),
        'CPU_readback_gate_mathematical_AST_equal':True,'files':{name:sha(path) for name,path in files.items()}})
    print(json.dumps({'archive_sha256':sha(archive),'CPU_gate_AST_equal':True}),flush=True)
