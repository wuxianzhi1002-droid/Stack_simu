"""Terminal-only complete collection; gzip/streaming and a 900s transfer budget.

No scientific evaluation or remote writes. Preserve partial archives and raw
errors. Only a confirmed successful complete stream becomes a usable archive.
Frozen science/old ops are never edited.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import platform
import shlex
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SCIENCE='system_realism_stage2_modes_run_20261019_v1'
OUT=ROOT/'work/04_results_and_datasets'/SCIENCE
MANIFEST='2b7dca79e84dae407dc03944410471ab036f7a5acbaa591aef7ba4219314bad6'
REMOTE_ROOT='/data/run01/scxl838/'+SCIENCE
SSH=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes',
     '-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
TRANSFER_TIMEOUT=900
OUTER_TIMEOUT=1010

REMOTE=r'''
import hashlib,json,subprocess,sys,time
from pathlib import Path
root=Path(DEST);out=root/'output'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def query(args):
    r=subprocess.run(['timeout','20s']+args,capture_output=True,text=True,timeout=25)
    assert r.returncode==0,(args,r.returncode,r.stderr)
    return r.stdout
assert sha(root/'deployment_manifest.json')==EXPECTED
manifest=json.loads((root/'deployment_manifest.json').read_text())
for relative,digest in manifest['files'].items():assert sha(root/relative)==digest
accounting=query(['sacct','-j',JOB,'-X','-n','-P','-o','JobID,State,ExitCode'])
rows=[line.split('|') for line in accounting.splitlines() if line.startswith(JOB+'|')]
assert len(rows)==1 and rows[0][1:] == ['COMPLETED','0:0'],accounting
queue=query(['squeue','-u','scxl838','-h','-o','%i|%T|%j'])
assert not any('realism' in line.lower() for line in queue.splitlines()),'An active realism job can modify output'
continuation=json.loads((out/'continuation.json').read_text());assert continuation['job_id']==JOB
marker=sha(out/'continuation.json')
print('REMOTE_METADATA='+json.dumps(dict(job_id=JOB,accounting=accounting,queue=queue,
      continuation=continuation,continuation_sha256=marker,manifest_sha256=EXPECTED)),file=sys.stderr,flush=True)
run=subprocess.run(['timeout',str(TRANSFER_LIMIT)+'s','tar','-czf','-','output',
                    'stage2_'+JOB+'.out','stage2_'+JOB+'.err',
                    'deployment_manifest.json','code_hashes.sha256'],cwd=root)
assert run.returncode==0,('tar_returncode',run.returncode)
assert sha(out/'continuation.json')==marker,'Output changed during complete collection'
print('REMOTE_COMPLETE='+json.dumps(dict(job_id=JOB,continuation_sha256=marker)),file=sys.stderr,flush=True)
'''


def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda:stream.read(1024*1024),b''):digest.update(data)
    return digest.hexdigest()


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def validate_receipt(path):
    assert path.resolve().parent==OUT.resolve(),'Explicit scientific receipt only'
    receipt=read(path);assert str(receipt['job_id']).isdigit() and receipt['remote']==REMOTE_ROOT
    assert receipt['status']=='SUBMITTED' and receipt['manifest_sha256']==MANIFEST
    deployment=OUT/'deployment_manifest.json';assert sha(deployment)==MANIFEST
    for relative,expected in read(deployment)['files'].items():
        assert sha(ROOT/read(deployment)['local_origins'][relative])==expected,'Frozen scientific file changed'
    return receipt


def parse_attestation(text,job):
    initial=[json.loads(row.split('=',1)[1]) for row in text.splitlines() if row.startswith('REMOTE_METADATA=')]
    final=[json.loads(row.split('=',1)[1]) for row in text.splitlines() if row.startswith('REMOTE_COMPLETE=')]
    assert len(initial)==len(final)==1,'Incomplete terminal/archive attestation'
    before,after=initial[0],final[0]
    assert before['job_id']==after['job_id']==job
    assert before['continuation_sha256']==after['continuation_sha256']
    assert before['manifest_sha256']==MANIFEST
    return before


def collect(receipt_path):
    receipt=validate_receipt(receipt_path);job=receipt['job_id']
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    partial=OUT/f'partial_archive_{job}_{stamp}.tar.gz'
    target=OUT/f'full_archive_{job}_{stamp}.tar.gz'
    assert not partial.exists() and not target.exists()
    body='JOB='+repr(job)+'\nDEST='+repr(REMOTE_ROOT)+'\nEXPECTED='+repr(MANIFEST)+'\nTRANSFER_LIMIT='+str(TRANSFER_TIMEOUT)+'\n'+REMOTE
    command='/data/home/scxl838/.conda/envs/tmm5090/bin/python -c '+shlex.quote(body)
    prefix=OUT/f'long_collection_{job}_{stamp}'
    with prefix.with_suffix('.request.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(receipt=str(receipt_path.resolve()),receipt_sha256=sha(receipt_path),job_id=job,
            command=SSH+[command],source_sha256=sha(Path(__file__)),python=sys.version,platform=platform.platform(),
            cwd=str(ROOT),transfer_timeout_seconds=TRANSFER_TIMEOUT,outer_timeout_seconds=OUTER_TIMEOUT,
            no_remote_write=True,no_scientific_evaluation=True),stream,indent=2)
    started=time.monotonic();timed_out=False
    print('COLLECTION_STARTED='+json.dumps(dict(job_id=job,partial=str(partial))),flush=True)
    with partial.open('xb') as destination,prefix.with_suffix('.stderr').open('xb') as errors:
        process=subprocess.Popen(SSH+[command],stdout=destination,stderr=errors)
        while True:
            try:rc=process.wait(timeout=30);break
            except subprocess.TimeoutExpired:
                print('TRANSFER_PROGRESS='+json.dumps(dict(job_id=job,bytes=partial.stat().st_size,seconds=round(time.monotonic()-started,1))),flush=True)
                if time.monotonic()-started>OUTER_TIMEOUT:
                    process.terminate();rc=process.wait(timeout=15);timed_out=True;break
    raw_error=prefix.with_suffix('.stderr').read_text(encoding='utf-8',errors='replace')
    outcome=dict(job_id=job,returncode=rc,timed_out=timed_out,bytes=partial.stat().st_size,
        sha256=sha(partial),elapsed_seconds=time.monotonic()-started,partial_preserved=str(partial))
    with prefix.with_suffix('.outcome.json').open('x',encoding='utf-8') as stream:json.dump(outcome,stream,indent=2)
    if rc or timed_out:
        print(raw_error[-2000:],file=sys.stderr,flush=True)
        # These are transport/packing timeouts only; no science job is retried.
        return 75 if rc==255 or timed_out or "('tar_returncode', 124)" in raw_error else 71
    evidence=parse_attestation(raw_error,job)
    assert partial.stat().st_size>0
    # Only a single validated file rename, both exact paths within this OUT.
    assert partial.resolve().parent==target.resolve().parent==OUT.resolve()
    partial.rename(target)
    with target.with_suffix('.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(job_id=job,bytes=target.stat().st_size,sha256=outcome['sha256'],
            remote_evidence=evidence,source_sha256=sha(Path(__file__)),receipt_sha256=sha(receipt_path),
            collection_outcome=str(prefix.with_suffix('.outcome.json'))),stream,indent=2)
    print('ARCHIVE_PATH='+str(target),flush=True)
    return 0


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True)
    args=parser.parse_args();raise SystemExit(collect(args.receipt))


if __name__=='__main__':main()
