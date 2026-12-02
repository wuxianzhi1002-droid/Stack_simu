"""Terminal-only collection with current guard/manifest and original array readers."""
from pathlib import Path
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import cloud_ops as ops
from resume_cloud_v3 import paths


def main(sequence):
    manifest,_,receipt=paths(sequence)
    run=json.loads(receipt.read_text())['run_id'];name='result_'+run+'.tar.gz'
    result=json.loads(ops.query('resume_'+sequence+'_terminal_collect',f'''set -euo pipefail
cd {ops.REMOTE}
test -f run_{run}.exit
test -f guard_{run}.exit
python3 - <<'PY'
from pathlib import Path
import hashlib,json,tarfile
root=Path.cwd();run='{run}';archive=root/'{name}'
exitcode=int((root/f'run_{{run}}.exit').read_text().strip())
guard_exit=int((root/f'guard_{{run}}.exit').read_text().strip())
if not archive.exists():
    files=[p for p in (root/'payload/output').rglob('*') if p.is_file()]
    files.extend(root/n for n in ['cloud_manifest.json','transfer_hashes.sha256','seed_verified.json',
        'environment.freeze.txt','cuda_layout.json','{manifest.name}','resume_guard_v3.sh',
        f'run_{{run}}.stdout',f'run_{{run}}.stderr',f'run_{{run}}.receipt.json',f'run_{{run}}.exit',f'guard_{{run}}.exit'])
    with tarfile.open(archive,'x:gz') as tar:
        for path in files:
            member='output/'+path.relative_to(root/'payload/output').as_posix() if path.is_relative_to(root/'payload/output') else 'cloud_metadata/'+path.name
            tar.add(path,arcname=member,recursive=False)
print(json.dumps(dict(run_id=run,exitcode=exitcode,guard_exit=guard_exit,archive=archive.name,
    bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest())))
PY
'''))
    target=ops.OUT/('collection_'+run+'_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    target.mkdir();archive=target/name
    with archive.open('xb') as stream:
        proc=subprocess.run(ops.ssh()+['cat '+ops.REMOTE+'/'+name],stdout=stream,stderr=subprocess.PIPE,timeout=240)
    (target/'download.stderr').write_bytes(proc.stderr)
    assert proc.returncode==0 and archive.stat().st_size==result['bytes'] and ops.sha(archive)==result['sha256']
    ops.save(target/'collection.json',result)
    unpack=ops.ROOT/'work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py'
    ordinary=target/'unpacked'
    with (target/'unpack.stdout').open('wb') as out,(target/'unpack.stderr').open('wb') as err:
        subprocess.run([sys.executable,str(unpack),'--archive',str(archive),'--target',str(ordinary)],stdout=out,stderr=err,check=True)
    assert result['exitcode']==result['guard_exit']==0,'Failure artifacts preserved; investigate before continuation'
    snapshot=Path('\\\\?\\'+str(ordinary.resolve())) if os.name=='nt' else ordinary
    verifier=ops.ROOT/'work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/verify_migration.py'
    with (target/'verify.stdout').open('wb') as out,(target/'verify.stderr').open('wb') as err:
        subprocess.run([sys.executable,str(verifier),'--snapshot',str(snapshot),'--job',run],stdout=out,stderr=err,check=True)
    for name in [f'cloud_cpu_gpu_{run}.json',f'cloud_finished_{run}.json']:
        assert json.loads((snapshot/'output'/name).read_text())['passed']
    print('CLOUD_RESUME_TERMINAL_ARRAYS_VERIFIED',ordinary,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sequence',required=True)
    main(p.parse_args().sequence)
