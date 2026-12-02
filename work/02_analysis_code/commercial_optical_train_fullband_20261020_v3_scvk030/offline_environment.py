"""Append-only offline environment v2; does not touch v1 installer or science."""
import json,subprocess,tarfile
from ops import query
from build import HERE,OUT,REMOTE,SSH,sha,save
if __name__=='__main__':
    info=json.loads((OUT/'wheel_download.json').read_text())
    if info['returncode']!=0:raise RuntimeError('Offline wheel download incomplete')
    folder=OUT/'linux_wheels_01';files={}
    for name,h in info['wheels'].items():
        if sha(folder/name)!=h:raise ValueError('Wheel hash changed')
        files['linux_wheels_01/'+name]=folder/name
    for name in ('install_env_offline_v2.sh','remote_batch_offline_v2.sbatch','offline_environment.py'):
        files['code/'+name]=HERE/name
    for filename,predicate in (('offline_wheels.sha256',lambda n:n.startswith('linux_wheels_01/')),('offline_v2.sha256',lambda n:n.startswith('code/'))):
        (OUT/filename).write_text(''.join(sha(p)+'  '+n+'\n' for n,p in files.items() if predicate(n)),encoding='utf-8',newline='\n')
    bundle=OUT/'offline_environment_v2.tar'
    with tarfile.open(bundle,'x') as tar:
        for name,p in files.items():tar.add(p,arcname=name,recursive=False)
        for name in ('offline_wheels.sha256','offline_v2.sha256'):tar.add(OUT/name,arcname=name,recursive=False)
    r=subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',str(bundle),'Paratera-scvk030:'+REMOTE+'/offline_environment_v2.tar'],capture_output=True,timeout=120)
    (OUT/'offline_upload.stdout').write_bytes(r.stdout);(OUT/'offline_upload.stderr').write_bytes(r.stderr)
    if r.returncode:raise RuntimeError('Offline upload failed')
    query(f'cd {REMOTE} && test ! -e ENVIRONMENT_02_STARTED && echo "{sha(bundle)}  offline_environment_v2.tar" | sha256sum -c - && tar -xf offline_environment_v2.tar && sha256sum -c offline_v2.sha256 && sha256sum -c offline_wheels.sha256','offline_append_hashes',60)
    with (OUT/'environment_02_install.stdout').open('xb') as so,(OUT/'environment_02_install.stderr').open('xb') as se:
        result=subprocess.run(SSH+['Paratera-scvk030',f'bash {REMOTE}/code/install_env_offline_v2.sh {REMOTE}'],stdout=so,stderr=se,timeout=600)
    save(OUT/'environment_02_install.json',{'returncode':result.returncode,'unchanged_scientific_code':True,'v1_environment_not_modified':True})
    if result.returncode:raise RuntimeError('Offline environment validation failed')
    query(f'cd {REMOTE} && cat environment_02.txt && sha256sum -c environment_02.sha256','environment_02_ready')
