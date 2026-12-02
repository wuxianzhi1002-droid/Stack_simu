"""Pin transitive CUDA nvJitLink to 12.0 rather than pip's unconstrained latest."""
import json,subprocess,sys
from collect_nodes import OUT,sha,save
if __name__=='__main__':
    folder=OUT/'cuda120_nvjitlink_01';folder.mkdir(exist_ok=False)
    argv=[sys.executable,'-m','pip','download','--only-binary=:all:','--no-deps','--platform','manylinux2014_x86_64',
          '--platform','manylinux_2_17_x86_64','--dest',str(folder),'nvidia-nvjitlink-cu12==12.0.140']
    with (OUT/'nvjitlink_download.stdout').open('xb') as so,(OUT/'nvjitlink_download.stderr').open('xb') as se:
        r=subprocess.run(argv,stdout=so,stderr=se,timeout=300)
    save(OUT/'nvjitlink_wheels.json',{'returncode':r.returncode,'argv':argv,'wheels':{p.name:sha(p) for p in folder.glob('*.whl')}})
    print(json.dumps({'returncode':r.returncode}),flush=True)
