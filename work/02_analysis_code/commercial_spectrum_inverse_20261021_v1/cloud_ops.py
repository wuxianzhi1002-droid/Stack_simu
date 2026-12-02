"""Bounded SSH, immutable allowlist upload, one tmux run and non-destructive collection."""
import argparse,datetime,hashlib,json,subprocess,tarfile,time
from common import HERE,OUT,sha,save
REMOTE='/mnt/stack_simu_data/STACK_simu/commercial_spectrum_inverse_20261021_v1'
SSH=['ssh','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','-o','HostKeyAlias=36.103.199.179','-o','StrictHostKeyChecking=yes','GPU-cloud4090']
def call(label,command,timeout=30,payload=None):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    folder=OUT/'operations'/f'{stamp}_{label}';folder.mkdir(parents=True)
    start=time.monotonic()
    try:
        p=subprocess.run(SSH+[command],input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        (folder/'stdout.bin').write_bytes(p.stdout);(folder/'stderr.bin').write_bytes(p.stderr)
        save(folder/'receipt.json',dict(command=command,seconds=time.monotonic()-start,returncode=p.returncode))
        print(p.stdout[-8000:].decode('utf-8',errors='replace') if label!='collect' else f'Archive bytes {len(p.stdout)}',flush=True)
        print(p.stderr[-2000:].decode('utf-8',errors='replace'),flush=True)
        if p.returncode:raise RuntimeError(f'SSH rc {p.returncode}; receipt {folder}')
        return p.stdout
    except subprocess.TimeoutExpired as e:
        (folder/'stdout.bin').write_bytes(e.stdout or b'');(folder/'stderr.bin').write_bytes(e.stderr or b'')
        save(folder/'receipt.json',dict(command=command,seconds=time.monotonic()-start,state='UNKNOWN_timeout'))
        raise RuntimeError(f'Status UNKNOWN; inspect before retry: {folder}')
def deploy():
    call('preflight',"hostname; date -Ins; findmnt /mnt/stack_simu_data; df -h /mnt/stack_simu_data; nvidia-smi --query-gpu=name,uuid,memory.free --format=csv; nvidia-smi --query-compute-apps=pid,process_name --format=csv; tmux list-sessions 2>&1 || true")
    pairs=[(p,'data/'+p.name) for p in sorted((OUT/'data').iterdir()) if p.is_file()]
    pairs += [(p,'frozen/'+p.name) for p in sorted((OUT/'frozen').iterdir()) if p.is_file()]
    pairs += [(HERE/name,'code/'+name) for name in ('inverse_backend_v2.py','qualification_v2.py','run_inverse_v2.py','source_bridge.py')]
    pairs += [(HERE/'launch.sh','launch.sh')]
    manifest=OUT/'SHA256SUMS'
    with manifest.open('x',encoding='ascii',newline='\n') as f:
        f.write(''.join(f'{sha(p)}  {name}\n' for p,name in pairs))
    bundle=OUT/'deploy_bundle.tar.gz'
    with tarfile.open(bundle,'x:gz') as t:
        for p,name in pairs:t.add(p,arcname=name)
        t.add(manifest,arcname='SHA256SUMS')
    call('upload',f'test ! -e {REMOTE} && mkdir {REMOTE} && tar -xzf - -C {REMOTE} && cd {REMOTE} && sha256sum -c SHA256SUMS',120,bundle.read_bytes())
    save(OUT/'submission_intent.json',dict(remote_root=REMOTE,session='commercial_inverse_20261021_v1',bundle_sha256=sha(bundle),seed=2026102101,duplicate_policy='Check receipts/session/exit before any retry'))
    call('launch',f"cd {REMOTE} && test ! -e submission.txt && date -Ins > submission.txt && tmux new-session -d -s commercial_inverse_20261021_v1 'bash launch.sh > console.log 2>&1'; cat {REMOTE}/submission.txt",20)
def status():
    call('status',f"date -Ins; tmux list-sessions 2>&1 || true; cd {REMOTE} && {{ cat exit_code.txt finished.txt 2>/dev/null || true; cat output/run01/progress.json 2>/dev/null || true; tail -n 18 console.log; }}")
def collect():
    blob=call('collect',f'cd {REMOTE} && tar -czf - output console.log started.txt command.txt submission.txt exit_code.txt finished.txt SHA256SUMS',120)
    stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S');path=OUT/f'collection_{stamp}.tar.gz'
    with path.open('xb') as f:f.write(blob)
    folder=OUT/f'collection_{stamp}';folder.mkdir()
    with tarfile.open(path) as t:
        assert all(not p.name.startswith('/') and '..' not in p.name.split('/') and not p.issym() and not p.islnk() for p in t.getmembers())
        t.extractall(folder)
    print(folder,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['deploy','status','collect']);args=p.parse_args()
    globals()[args.action]()
