"""Encoding-only resumed full-spectrum job; no rerun of qualified forward nodes."""
import argparse,json,subprocess,tarfile
from pathlib import Path
from collect_nodes import HERE,ROOT,OUT,sha,save
from cloud_ops import SSH,ALIAS,REMOTE,run
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['verify','launch','recover-failure']);p.add_argument('--run-id');a=p.parse_args()
    if a.mode=='verify':
        collection=OUT/'smoke_20261020_2048_collection'
        target=OUT/'smoke_20261020_2048_readback.json'
        verifier=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/verify_smoke.py'
        with (OUT/'smoke_20261020_2048_local_verify.stdout').open('xb') as so,(OUT/'smoke_20261020_2048_local_verify.stderr').open('xb') as se:
            r=subprocess.run([__import__('sys').executable,str(verifier),'--collection',str(collection),'--job','smoke_20261020_2048','--output',str(target)],stdout=so,stderr=se)
        assert r.returncode==0 and json.loads(target.read_text())['pass']
        run('confirm_existing_qualification',f"set -e; cd {REMOTE}; echo '{sha(target)}  qualification.json' | sha256sum -c -")
        print(target.read_text(),flush=True)
    elif a.mode=='recover-failure':
        folder=OUT/'fullband_20261020_2048_failure_v2';folder.mkdir(exist_ok=False)
        command=f'cd {REMOTE}; tar -czf - logs/fullband_20261020_2048.started logs/fullband_20261020_2048.stdout logs/fullband_20261020_2048.stderr logs/fullband_20261020_2048.exit output/job_fullband_20261020_2048 workflows/20261020_2048.state workflows/20261020_2048.stderr workflows/20261020_2048.exit'
        with (folder/'output.tar.gz').open('xb') as so,(folder/'collect.stderr').open('xb') as se:
            r=subprocess.run(SSH+[ALIAS,command],stdout=so,stderr=se,timeout=60)
        save(folder/'receipt.json',{'returncode':r.returncode,'command':command,'sha256':sha(folder/'output.tar.gz'),'failure':'ASCII decoding UTF8 metadata','scientific_array_output_created':False})
        assert r.returncode==0
        with tarfile.open(folder/'output.tar.gz') as t:
            for m in t.getmembers():assert not m.name.startswith('/') and '..' not in Path(m.name).parts and not m.issym() and not m.islnk()
            t.extractall(folder,filter='data')
    else:
        assert a.run_id and all(c.isalnum() or c in '_-' for c in a.run_id)
        assert json.loads((OUT/'smoke_20261020_2048_readback.json').read_text())['pass']
        folder=OUT/'utf8_bootstrap_v1';folder.mkdir(exist_ok=False)
        source=HERE/'run_utf8_v1.sh'
        manifest=folder/'utf8_bootstrap_v1.sha256'
        with manifest.open('x',newline='\n') as f:f.write(sha(source)+'  code/run_utf8_v1.sh\n')
        archive=folder/'overlay.tar'
        with tarfile.open(archive,'x') as t:t.add(source,arcname='code/run_utf8_v1.sh');t.add(manifest,arcname=manifest.name)
        save(OUT/(a.run_id+'_launch.json'),{'status':'STARTING_UNKNOWN','remote':REMOTE,'run_id':a.run_id,'repair':'PYTHONUTF8=1, C.UTF-8 locale; science bytes unchanged','prior_run_terminal':'FAILED/exit1','smoke_reused':'smoke_20261020_2048','source_sha256':sha(source)})
        run('upload_utf8_bootstrap',f'set -e; test ! -e {REMOTE}/utf8_bootstrap_v1.tar; dd of={REMOTE}/utf8_bootstrap_v1.tar status=none',input=archive.read_bytes())
        uuid=json.loads((OUT/'current_disk_complete.json').read_text())['uuid']
        command=f"set -e; cd {REMOTE}; test \"$(cat workflows/20261020_2048.exit | cut -d' ' -f1)\" = 1; test -z \"$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)\"; echo '{sha(archive)}  utf8_bootstrap_v1.tar' | sha256sum -c -; tar -xf utf8_bootstrap_v1.tar; sha256sum -c utf8_bootstrap_v1.sha256; test ! -e logs/{a.run_id}.started; tmux new-session -d -s {a.run_id} 'bash {REMOTE}/code/run_utf8_v1.sh {REMOTE} {a.run_id} {uuid} > {REMOTE}/logs/{a.run_id}.bootstrap.stdout 2> {REMOTE}/logs/{a.run_id}.bootstrap.stderr'; sleep 2; cat logs/{a.run_id}.started; if test -f logs/{a.run_id}.exit; then cat logs/{a.run_id}.exit; fi"
        evidence=run('launch_utf8_fullband',command)
        save(OUT/(a.run_id+'_confirmed.json'),{'launched':True,'run_id':a.run_id,'evidence':str(evidence),'source_sha256':sha(source),'original_science_not_modified':True})
