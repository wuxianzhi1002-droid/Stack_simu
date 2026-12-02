"""Unique single-GPU submission and collection for the versioned offline entry."""
import argparse,json,subprocess,tarfile
from pathlib import Path
from build import OUT,OLD,REMOTE,SSH,sha,save
from ops import query
SCRIPT='code/remote_batch_offline_v2.sbatch'

def submit():
    receipt=OUT/'smoke_submission.json'
    if receipt.exists():raise RuntimeError('Existing receipt: reconcile first, never blindly retry')
    active=query('source /etc/profile; timeout 10s squeue -u scvk030 -h -o "%i|%j|%T"','offline_active_pre_submit')
    if active.strip():raise RuntimeError('Other live account job: no second science allocation')
    query(f'cd {REMOTE} && test -f ENVIRONMENT_02_READY && sha256sum -c code.sha256 && sha256sum -c offline_v2.sha256 && sha256sum -c smoke_data.sha256 && sha256sum -c environment_02.sha256','offline_final_hashes',60)
    query(f'source /etc/profile; cd {REMOTE} && timeout 15s sbatch --test-only {SCRIPT}','offline_access_test')
    state={'status':'SUBMITTING_UNKNOWN','remote':REMOTE,'alias':'Paratera-scvk030','partition':'gpu','account':'n50r5',
           'cpus':8,'gpus':1,'time_limit':'01:00:00','mode':'smoke','entry':SCRIPT,'environment':'offline_v2',
           'code_checksums_sha256':sha(OUT/'code.sha256'),'additional_checksums_sha256':sha(OUT/'offline_v2.sha256'),
           'CPU_reference_sha256':sha(OLD/'cpu_smoke_01/reference.npz')}
    save(receipt,state)
    raw=query(f'source /etc/profile; cd {REMOTE} && test ! -e smoke_submit_receipt.txt && set -o pipefail && sbatch --parsable {SCRIPT} | tee smoke_submit_receipt.txt','offline_submit')
    job=raw.strip().split(';')[0]
    if not job.isdigit():raise RuntimeError('Unknown submit response: inspect saved remote receipt, no retry')
    state.update(status='SUBMITTED',job_id=job);receipt.write_text(json.dumps(state,indent=2),encoding='utf-8');print(json.dumps(state),flush=True)

def status():
    state=json.loads((OUT/'smoke_submission.json').read_text());job=state['job_id']
    query(f'source /etc/profile; timeout 12s sacct -j {job} -P -o JobID,State,ExitCode,Submit,Start,End,Elapsed; timeout 10s squeue -j {job} -o "%i|%T|%r"; cd {REMOTE}; if test -f commercial_{job}.out; then tail -c 5000 commercial_{job}.out commercial_{job}.err; fi','offline_status')

def collect():
    state=json.loads((OUT/'smoke_submission.json').read_text());job=state['job_id']
    raw=query(f'source /etc/profile; timeout 10s sacct -X -j {job} -n -P -o JobID,State,ExitCode','offline_collect_terminal')
    rows=[r.split('|') for r in raw.splitlines() if r.startswith(job+'|')]
    if len(rows)!=1 or rows[0][1] not in ('COMPLETED','FAILED','TIMEOUT','OUT_OF_MEMORY','CANCELLED','NODE_FAIL'):raise RuntimeError('No confirmed terminal; preserve current state')
    result=subprocess.run(SSH+['Paratera-scvk030',f'cd {REMOTE} && tar -czf - output/job_{job} commercial_{job}.out commercial_{job}.err environment_02.txt code.sha256 offline_v2.sha256'],capture_output=True,timeout=60)
    archive=OUT/f'smoke_job_{job}.tar.gz';archive.write_bytes(result.stdout);(OUT/f'smoke_job_{job}.stderr').write_bytes(result.stderr)
    if result.returncode:raise RuntimeError('Collection incomplete; preserve failed archive')
    folder=OUT/f'smoke_job_{job}';folder.mkdir(exist_ok=False)
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            if member.name.startswith('/') or '..' in Path(member.name).parts or member.issym() or member.islnk():raise ValueError('Unsafe archive')
        tar.extractall(folder,filter='data')
    save(folder/'collection.json',{'terminal':rows[0],'archive_sha256':sha(archive),'scientific_pass_not_assumed':True})
    print(folder,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('submit','status','collect'));args=parser.parse_args()
    {'submit':submit,'status':status,'collect':collect}[args.action]()
