"""Build an exact scientific environment on login-node local scratch, pack it.

No physical evaluations here. Persistent output is one hash-verified archive;
compute-node unpacking/relocation is a new, separately frozen Slurm entry.
"""
from pathlib import Path
import json
import tarfile
import urllib.request
import ops
import offline_python


def main():
    previous=sorted(ops.OUT.glob('python_offline_bootstrap_*.json'))
    assert previous and ops.read(previous[-1])['returncode']=='UNKNOWN_TIMEOUT'
    target=ops.OUT/'node_environment_v3';target.mkdir(exist_ok=False)
    with urllib.request.urlopen('https://pypi.org/pypi/conda-pack/json',timeout=25) as response:
        metadata=json.load(response)
    ops.save(target/'conda_pack_metadata.json',metadata)
    row=next(row for row in metadata['urls'] if row['filename'].endswith('-py3-none-any.whl'))
    wheel=target/row['filename']
    with urllib.request.urlopen(row['url'],timeout=35) as source,wheel.open('xb') as output:
        output.write(source.read())
    assert ops.sha(wheel)==row['digests']['sha256']
    rows=ops.read(offline_python.TARGET/'manifest.json')['packages']
    science=ops.read(ops.PRIOR_OUT/'offline_environment_v4/wheel_manifest.json')['files']
    bootstrap=ops.PRIOR_OUT/'legacy_import_finish_v6/setuptools-80.9.0-py3-none-any.whl'
    assert ops.sha(bootstrap)==ops.read(ops.PRIOR_OUT/'legacy_import_finish_v6/upload.json')['sha256']
    (target/'requirements.lock').write_bytes(''.join(r['package']+'=='+r['version']+'\n' for r in science).encode())
    # Setuptools is deliberately installed by the original 80.9 wheel, not
    # overwritten after a conda-owned 84 install (keeps conda-pack consistent).
    (target/'explicit_template.txt').write_bytes(('@EXPLICIT\n'+''.join(
        'file://@TEMP@/python_packages/'+r['fn']+'\n' for r in rows if r['name']!='setuptools')).encode())
    ops.save(target/'provenance.json',dict(packaging_tool=metadata['info']['version'],
        packaging_wheel_sha256=ops.sha(wheel),scientific_wheels_manifest_sha256=ops.sha(ops.PRIOR_OUT/'offline_environment_v4/wheel_manifest.json'),
        python_packages_manifest_sha256=ops.sha(offline_python.TARGET/'manifest.json'),
        source_sha256=ops.sha(Path(__file__)),scientific_versions_unchanged=True))
    archive=target/'node_fix.tar'
    with tarfile.open(archive,'x') as tar:
        for path in [wheel,bootstrap,target/'requirements.lock',target/'explicit_template.txt',target/'provenance.json']:
            tar.add(path,arcname='node_fix/'+path.name,recursive=False)
    ops.upload_file(archive,ops.REMOTE+'/node_fix_v3.tar','node_fix_upload')
    science_archive=ops.PRIOR_OUT/'offline_environment_v4/wheels.tar'
    assert ops.sha(science_archive)==ops.read(ops.PRIOR_OUT/'offline_environment_v4/upload.json')['sha256']
    ops.upload_file(science_archive,ops.REMOTE+'/wheels_node_v3.tar','node_science_wheels_upload',timeout=420)
    script=(ops.HERE/'build_node_environment_v3.sh').read_text().replace('@ROOT@',ops.REMOTE)
    script=script.replace('@FIX_SHA@',ops.sha(archive)).replace('@WHEELS_SHA@',ops.sha(science_archive))
    script=script.replace('@PYTHON_SHA@',ops.read(offline_python.TARGET/'manifest.json')['archive_sha256'])
    script=script.replace('@PACK_WHEEL@',wheel.name).replace('@SETUPTOOLS_WHEEL@',bootstrap.name)
    ops.query(script,'build_packed_node_environment',timeout=1500)


if __name__=='__main__':main()
