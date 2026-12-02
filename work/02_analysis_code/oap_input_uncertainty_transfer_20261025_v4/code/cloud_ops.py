"""Bounded explicit SSH deployment/status/collection; never restart unknown/running work."""
import argparse,subprocess,tarfile,shutil,json
from common import *
def command(label,cmd,timeout=30):
    folder=OUT/(label+'_'+now().replace(':','').replace('+','_'));folder.mkdir()
    with (folder/'stdout').open('xb') as so,(folder/'stderr').open('xb') as se:
        try:rc=subprocess.run(SSH+[cmd],stdout=so,stderr=se,timeout=timeout).returncode
        except subprocess.TimeoutExpired:rc='UNKNOWN_TIMEOUT'
    save(folder/'receipt.json',{'time':now(),'command':cmd,'returncode':rc})
    print((folder/'stdout').read_text(encoding='utf-8',errors='replace')[-5000:]);print((folder/'stderr').read_text(encoding='utf-8',errors='replace')[-2000:]);assert rc==0,rc
    return folder
def freeze():
    bundle=OUT/'bundle';code=bundle/'code';code.mkdir(exist_ok=False)
    for p in HERE.iterdir():
        if p.is_file() and p.suffix in ('.py','.json','.sh'):shutil.copy2(p,code/p.name)
    (bundle/'data').mkdir()
    for name in ('instrument.json','instrument.npz'):shutil.copy2(OUT/'data'/name,bundle/'data'/name)
    records={str(p.relative_to(bundle)).replace('\\','/'):sha(p) for p in bundle.rglob('*') if p.is_file()}
    text=''.join(v+'  '+k+'\n' for k,v in sorted(records.items()) if not k.startswith('data/'))
    (bundle/'code.sha256').write_text(text,encoding='utf-8',newline='\n')
    f=bundle/'frozen_forward_manifest';f.mkdir();(f/'code.sha256').write_text(text,encoding='utf-8',newline='\n')
    archive=OUT/'deployment_01.tar'
    with tarfile.open(archive,'x') as t:
        for p in bundle.rglob('*'):
            if p.is_file():t.add(p,arcname=str(p.relative_to(bundle)),recursive=False)
    save(OUT/'deployment_01.json',{'files':records,'archive_sha256':sha(archive),'remote':REMOTE,'native_model_sha256':MODEL_SHA})
    return archive
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['deploy','status','collect']);a=p.parse_args()
    if a.action=='deploy':
        archive=freeze();command('preflight',f'test ! -e {REMOTE}; test "$(findmnt -no UUID /mnt/stack_simu_data)" = f6a39a1f-2c71-43c1-af42-23c865183f5d; test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"')
        subprocess.run(['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes',str(archive),'GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/'+HERE.name+'.tar'],check=True,timeout=90)
        cmd=f'test ! -e {REMOTE} && mkdir {REMOTE} && tar -xf {REMOTE}.tar -C {REMOTE} && mkdir {REMOTE}/incoming && cd {REMOTE} && sha256sum -c code.sha256 && bash -n code/launch.sh && tmux new-session -d -s oap-fullband-20261021 "bash {REMOTE}/code/launch.sh" && tmux has-session -t oap-fullband-20261021'
        command('launch',cmd,timeout=45)
    elif a.action=='status':command('status',f'cd {REMOTE} && date -Is; cat {REMOTE}/exit_code.txt 2>/dev/null || true; tail -c 5000 {REMOTE}/console.stdout; tail -c 2500 {REMOTE}/console.stderr; nvidia-smi --query-compute-apps=pid,used_gpu_memory --format=csv,noheader; true')
    else:
        target=OUT/('collection_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));target.mkdir()
        archive=target/'results.tar.gz'
        cmd=f'cd {REMOTE} && test -f exit_code.txt && tar -czf - output data/inputs_initial_01.json data/known.json data/observations.npz data/reference_calibration.npz console.stdout console.stderr exit_code.txt started.txt finished.txt'
        with archive.open('xb') as so,(target/'collection.stderr').open('xb') as se:r=subprocess.run(SSH+[cmd],stdout=so,stderr=se,timeout=180)
        assert r.returncode==0
        with tarfile.open(archive) as t:
            for member in t.getmembers():
                assert not member.name.startswith('/') and '..' not in Path(member.name).parts and not member.issym() and not member.islnk()
            t.extractall(target,filter='data')
        save(target/'collection.json',{'archive_sha256':sha(archive),'time':now(),'remote':REMOTE})
