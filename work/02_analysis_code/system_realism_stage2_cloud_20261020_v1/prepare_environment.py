"""Prepare pinned offline original science libraries and CUDA12.0 runtime artifacts."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import urllib.request
import cloud_ops as ops

DIRECTORY=ops.OUT/'environment_artifacts'
CUDA={'nvidia-cuda-runtime-cu12':'12.0.146','nvidia-cuda-nvrtc-cu12':'12.0.140',
      'nvidia-cuda-nvcc-cu12':'12.0.140','nvidia-cufft-cu12':'11.0.2.54',
      'nvidia-cublas-cu12':'12.0.2.224'}

def fetch(url,path):
    with urllib.request.urlopen(url,timeout=35) as source,path.open('xb') as stream:
        while True:
            block=source.read(1024*1024)
            if not block:break
            stream.write(block)

def main():
    DIRECTORY.mkdir(exist_ok=False)
    records=[]
    def package(item):
        name,version=item
        with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{version}/json',timeout=35) as response:
            meta=json.load(response)
        (DIRECTORY/(name+'.metadata.json')).write_text(json.dumps(meta,indent=2),encoding='utf-8')
        choices=[row for row in meta['urls'] if row['filename'].endswith('.whl') and
                 'manylinux' in row['filename'] and 'x86_64' in row['filename']]
        assert len(choices)==1,(name,len(choices))
        row=choices[0];path=DIRECTORY/row['filename']
        fetch(row['url'],path);assert ops.sha(path)==row['digests']['sha256']
        record=dict(name=name,version=version,filename=path.name,url=row['url'],sha256=ops.sha(path),bytes=path.stat().st_size)
        print('CUDA_RUNTIME_VERIFIED',name,version,record['bytes'],flush=True)
        return record
    with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(package,CUDA.items()))
    with urllib.request.urlopen('https://api.anaconda.org/package/conda-forge/micromamba',timeout=35) as response:
        meta=json.load(response)
    (DIRECTORY/'micromamba.metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    latest=meta['latest_version']
    choices=[row for row in meta['files'] if row['version']==latest and row['basename'].startswith('linux-64/')
             and row['basename'].endswith('.tar.bz2')]
    row=choices[-1];url='https:'+row['download_url'] if row['download_url'].startswith('//') else row['download_url']
    path=DIRECTORY/'micromamba.tar.bz2';fetch(url,path)
    expected=row.get('sha256') or row['attrs'].get('sha256');assert expected and ops.sha(path)==expected
    records.append(dict(name='micromamba',version=latest,filename=path.name,url=url,sha256=expected,bytes=path.stat().st_size))
    ops.save(DIRECTORY/'artifacts.json',dict(files=records,science_versions_unchanged=True,
             runtime_rationale='CUDA12.0 matches driver525 minor compatibility; not a scientific parameter change'))
    print('OFFLINE_ENVIRONMENT_ARTIFACTS_READY',flush=True)

if __name__=='__main__':main()
