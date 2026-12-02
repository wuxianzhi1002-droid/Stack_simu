"""Pinned CUDA12.0 linalg dependencies used by the unchanged GPU spline solver."""
import subprocess,sys,json
from collect_nodes import OUT,sha,save
if __name__=='__main__':
    folder=OUT/'cuda120_linalg_wheels_01';folder.mkdir(exist_ok=False)
    packages=['nvidia-cublas-cu12==12.0.2.224','nvidia-cusolver-cu12==11.4.3.1','nvidia-cusparse-cu12==12.0.1.140']
    argv=[sys.executable,'-m','pip','download','--only-binary=:all:','--python-version','3.10','--implementation','cp','--abi','cp310',
          '--platform','manylinux2014_x86_64','--platform','manylinux_2_17_x86_64','--dest',str(folder),*packages]
    with (OUT/'linalg_download.stdout').open('xb') as so,(OUT/'linalg_download.stderr').open('xb') as se:
        r=subprocess.run(argv,stdout=so,stderr=se,timeout=600)
    save(OUT/'linalg_wheels.json',{'returncode':r.returncode,'argv':argv,'packages':packages,'wheels':{p.name:sha(p) for p in folder.glob('*.whl')}})
    print(json.dumps({'returncode':r.returncode,'wheels':len(list(folder.glob('*.whl')))}),flush=True)
    if r.returncode:raise SystemExit('Dependency download failed')
