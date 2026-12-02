"""Exact original Python package bootstrap if online Conda times out.

Preparation downloads only pinned official conda-forge archives locally.
Installation requires confirmed failed old bootstrap and a nonexistent prefix.
No old environment, science source, or running installation is overwritten.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import time
import tarfile
import urllib.request
import ops

TARGET=ops.OUT/'python_offline_v1'


def prepare():
    records=sorted(ops.PRIOR_OUT.glob('original_python_package_metadata_*.stdout'))
    assert records,'Original Python metadata must be recovered read-only first'
    rows=json.loads(records[-1].read_text(encoding='utf-8'))
    assert next(row for row in rows if row['name']=='python')['version']=='3.11.17'
    assert all(row['url'].startswith('https://conda.anaconda.org/conda-forge/') and
               row['sha256'] and '/' not in row['fn'] for row in rows)
    TARGET.mkdir(exist_ok=False)
    def download(row):
        target=TARGET/row['fn'];started=time.monotonic()
        with urllib.request.urlopen(row['url'],timeout=35) as source,target.open('xb') as output:
            while True:
                block=source.read(1024*1024)
                if not block:break
                output.write(block)
                assert time.monotonic()-started<240
        assert ops.sha(target)==row['sha256'],row['fn']
        print('OFFICIAL_PYTHON_PACKAGE_VERIFIED '+row['fn'],flush=True)
    with ThreadPoolExecutor(max_workers=4) as executor:list(executor.map(download,rows))
    hashes=''.join(row['sha256']+'  python_packages/'+row['fn']+'\n' for row in rows)
    explicit='@EXPLICIT\n'+''.join('file://'+ops.REMOTE+'/python_packages/'+row['fn']+'\n' for row in rows)
    (TARGET/'hashes.sha256').write_bytes(hashes.encode())
    (TARGET/'explicit.txt').write_bytes(explicit.encode())
    archive=TARGET/'python_packages.tar'
    with tarfile.open(archive,'x') as tar:
        for row in rows:tar.add(TARGET/row['fn'],arcname='python_packages/'+row['fn'],recursive=False)
        for name in ['hashes.sha256','explicit.txt']:
            tar.add(TARGET/name,arcname='python_packages/'+name,recursive=False)
    ops.save(TARGET/'manifest.json',dict(packages=rows,archive_sha256=ops.sha(archive),
        archive_bytes=archive.stat().st_size,original_metadata_sha256=ops.sha(records[-1]),
        source_sha256=ops.sha(Path(__file__)),no_environment_reuse=True))
    print('PYTHON_OFFLINE_PREPARED '+str(archive.stat().st_size),flush=True)


def install():
    prior=sorted(ops.OUT.glob('environment_bootstrap_*.json'))
    assert prior and ops.read(prior[-1])['returncode']!=0,'Do not overlap or replace an active/successful bootstrap'
    assert not list(ops.OUT.glob('offline_environment_install_*.json')),'Inspect existing installation first'
    manifest=ops.read(TARGET/'manifest.json');archive=TARGET/'python_packages.tar'
    assert ops.sha(archive)==manifest['archive_sha256']
    ops.upload_file(archive,ops.REMOTE+'/python_packages.tar','python_offline_upload')
    ops.query(f'''set -e
test "$(id -un)" = scxm685
cd {ops.REMOTE}
test ! -e environment
test ! -e PYTHON_OFFLINE_STARTED
printf '%s\n' "$(date -Is)" > PYTHON_OFFLINE_STARTED
printf '%s  python_packages.tar\n' '{ops.sha(archive)}' | sha256sum -c -
tar -xf python_packages.tar --keep-old-files
sha256sum -c python_packages/hashes.sha256
set +u
source /etc/profile
module load {ops.CONFIG['module']}
set -u
export CONDA_PKGS_DIRS={ops.REMOTE}/conda_offline_packages
timeout 600s conda create --yes --offline --prefix {ops.REMOTE}/environment --file python_packages/explicit.txt
environment/bin/python -V
printf '%s\n' "$(date -Is)" > PYTHON_OFFLINE_READY
''','python_offline_bootstrap',timeout=660)
    original_query=ops.query
    def query(script,label,timeout=60):
        if label=='environment_bootstrap':
            return original_query(f'''set -e
test -f {ops.REMOTE}/PYTHON_OFFLINE_READY
{ops.REMOTE}/environment/bin/python -V
''','verified_offline_python_guard',timeout=30)
        return original_query(script,label,timeout)
    ops.query=query
    # Reuse unchanged 23-wheel installer, with only bootstrap replaced by the
    # explicit ready guard. All numerical/GPU gates remain unmodified.
    ops.setup()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','install'])
    globals()[parser.parse_args().action]()
