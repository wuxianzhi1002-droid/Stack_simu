"""New version of environment-only/bootstrap overlay, not a science rewrite."""
import json,tarfile
from collect_nodes import HERE,OUT,sha,save
if __name__=='__main__':
    info=json.loads((OUT/'linalg_wheels.json').read_text());assert info['returncode']==0
    files={}
    for name,expected in info['wheels'].items():
        if name.startswith('nvidia_nvjitlink_'):continue
        path=OUT/'cuda120_linalg_wheels_01'/name;assert sha(path)==expected;files['linalg_wheels/'+name]=path
    jit=json.loads((OUT/'nvjitlink_wheels.json').read_text());assert jit['returncode']==0
    for name,expected in jit['wheels'].items():
        path=OUT/'cuda120_nvjitlink_01'/name;assert sha(path)==expected;files['linalg_wheels/'+name]=path
    folder=OUT/'linalg_overlay_01';folder.mkdir(exist_ok=False)
    for manifest,selected in [('linalg.sha256',files.copy()),('operations_v2.sha256',{'code/'+name:HERE/name for name in ('install_cloud_env_v2.py','run_cloud_v3.sh','run_wrapper_v3.sh')})]:
        with (folder/manifest).open('x',newline='\n') as f:
            for name,path in selected.items():f.write(sha(path)+'  '+name+'\n')
        files.update(selected);files[manifest]=folder/manifest
    archive=folder/'overlay.tar'
    with tarfile.open(archive,'x') as t:
        for name,path in files.items():t.add(path,arcname=name,recursive=False)
    save(OUT/'linalg_overlay.json',{'archive':str(archive),'sha256':sha(archive),'files':{name:sha(path) for name,path in files.items()}})
    print(json.dumps({'bytes':archive.stat().st_size,'sha256':sha(archive)}),flush=True)
