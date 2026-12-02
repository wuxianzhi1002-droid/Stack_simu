"""Prepare Linux wheels locally as an environment-only download alternative.

Does not touch the running installer or any scientific inputs/environment.
"""
import subprocess,sys,json
from build import OUT,HERE,save,sha
if __name__=='__main__':
    folder=OUT/'linux_wheels_01';folder.mkdir(exist_ok=False)
    args=[sys.executable,'-m','pip','download','--only-binary=:all:','--python-version','3.12','--implementation','cp','--abi','cp312',
          '--platform','manylinux_2_28_x86_64','--platform','manylinux2014_x86_64','--platform','manylinux_2_17_x86_64',
          '--dest',str(folder),'-r',str(HERE/'requirements_runtime.txt')]
    with (OUT/'wheel_download.stdout').open('xb') as so,(OUT/'wheel_download.stderr').open('xb') as se:
        result=subprocess.run(args,stdout=so,stderr=se,timeout=600)
    save(OUT/'wheel_download.json',{'argv':args,'returncode':result.returncode,'wheels':{p.name:sha(p) for p in folder.iterdir() if p.is_file()}})
    raise SystemExit(result.returncode)
