"""Collect only a terminal cloud run; verify all exact caches using original local readers."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import cloud_ops as ops

def main():
    receipt=json.loads((ops.OUT/'cloud_run_001.receipt.json').read_text());run=receipt['run_id']
    name='result_'+run+'.tar.gz'
    result=json.loads(ops.query('terminal_collect',f'''set -euo pipefail
cd {ops.REMOTE}
test -f run_{run}.exit
python3 - <<'PY'
from pathlib import Path
import hashlib,json,tarfile
root=Path('{ops.REMOTE}');run='{run}';archive=root/'{name}'
exitcode=int((root/('run_'+run+'.exit')).read_text().strip())
if not archive.exists():
    files=[p for p in (root/'payload/output').rglob('*') if p.is_file()]
    files.extend(root/n for n in ['cloud_manifest.json','transfer_hashes.sha256','seed_verified.json','environment.freeze.txt','cuda_layout.json',
                                  'run_'+run+'.stdout','run_'+run+'.stderr','run_'+run+'.receipt.json','run_'+run+'.exit'])
    with tarfile.open(archive,'x:gz') as tar:
        for path in files:
            member='output/'+path.relative_to(root/'payload/output').as_posix() if path.is_relative_to(root/'payload/output') else 'cloud_metadata/'+path.name
            tar.add(path,arcname=member,recursive=False)
print(json.dumps(dict(run_id=run,exitcode=exitcode,archive='{name}',bytes=archive.stat().st_size,
                     sha256=hashlib.sha256(archive.read_bytes()).hexdigest())))
PY
'''))
    target=ops.OUT/('collection_'+run+'_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    target.mkdir();archive=target/name
    command=ops.ssh()+['cat '+ops.REMOTE+'/'+name]
    with archive.open('xb') as stream:
        proc=subprocess.run(command,stdout=stream,stderr=subprocess.PIPE,timeout=240)
    (target/'download.stderr').write_bytes(proc.stderr)
    assert proc.returncode==0 and archive.stat().st_size==result['bytes'] and ops.sha(archive)==result['sha256']
    ops.save(target/'collection.json',result)
    unpack=ops.ROOT/'work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py'
    snapshot=target/'unpacked'
    with (target/'unpack.stdout').open('wb') as out,(target/'unpack.stderr').open('wb') as err:
        subprocess.run([sys.executable,str(unpack),'--archive',str(archive),'--target',str(snapshot)],stdout=out,stderr=err,check=True)
    if result['exitcode']!=0:
        print('EXECUTION_FAILED_FULL_ARTIFACTS_PRESERVED',target,flush=True);return
    local_snapshot=Path('\\\\?\\'+str(snapshot.resolve())) if os.name=='nt' else snapshot
    verifier=ops.ROOT/'work/02_analysis_code/system_realism_stage2_account_migration_20261020_v1/verify_migration.py'
    with (target/'verify.stdout').open('wb') as out,(target/'verify.stderr').open('wb') as err:
        subprocess.run([sys.executable,str(verifier),'--snapshot',str(local_snapshot),'--job',run],stdout=out,stderr=err,check=True)
    cpu=json.loads((local_snapshot/'output'/('cloud_cpu_gpu_'+run+'.json')).read_text());assert cpu['passed']
    finished=json.loads((local_snapshot/'output'/('cloud_finished_'+run+'.json')).read_text());assert finished['passed']
    print('CLOUD_TERMINAL_ARRAYS_VERIFIED',snapshot,flush=True)

if __name__=='__main__':main()
