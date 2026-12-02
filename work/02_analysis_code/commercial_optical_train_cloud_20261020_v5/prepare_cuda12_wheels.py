"""User-space CUDA 12.0 runtime for the new 525 driver; no driver/system changes."""
import subprocess,sys,json
from collect_nodes import OUT, sha, save

if __name__=='__main__':
    folder=OUT/'cuda120_wheels_01';folder.mkdir(exist_ok=False)
    packages=['nvidia-cuda-runtime-cu12==12.0.146','nvidia-cuda-nvrtc-cu12==12.0.140',
              'nvidia-cuda-nvcc-cu12==12.0.140','nvidia-cufft-cu12==11.0.2.54']
    argv=[sys.executable,'-m','pip','download','--only-binary=:all:','--python-version','3.10',
          '--implementation','cp','--abi','cp310','--platform','manylinux2014_x86_64',
          '--platform','manylinux_2_17_x86_64','--dest',str(folder),*packages]
    with (OUT/'cuda_wheels.stdout').open('xb') as so,(OUT/'cuda_wheels.stderr').open('xb') as se:
        result=subprocess.run(argv,stdout=so,stderr=se,timeout=600)
    save(OUT/'cuda_wheels.json',{'returncode':result.returncode,'argv':argv,'packages':packages,
         'wheels':{p.name:sha(p) for p in folder.glob('*.whl')},'system_driver_changed':False})
    print(json.dumps({'returncode':result.returncode,'wheels':len(list(folder.glob('*.whl')))}),flush=True)
    if result.returncode:raise SystemExit('Runtime wheel download failed; preserve attempt')
