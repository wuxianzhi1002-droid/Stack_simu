"""Run the existing complete-array gate, then upload only the verified qualification."""
import argparse,json,subprocess,sys
from collect_nodes import ROOT,OUT,sha,save
from cloud_ops import REMOTE,run
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args()
    assert all(c.isalnum() or c in '_-' for c in a.run_id)
    collection=OUT/(a.run_id+'_collection')
    assert (collection/'logs'/f'{a.run_id}.exit').read_text().split()[0]=='0'
    output=OUT/(a.run_id+'_readback.json')
    validator=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685/verify_smoke.py'
    r=subprocess.run([sys.executable,str(validator),'--collection',str(collection),'--job',a.run_id,'--output',str(output)],capture_output=True)
    (OUT/(a.run_id+'_verification.stdout')).write_bytes(r.stdout)
    (OUT/(a.run_id+'_verification.stderr')).write_bytes(r.stderr)
    assert r.returncode==0,(r.stdout,r.stderr)
    report=json.loads(output.read_text());assert report['pass'] and report['job_id']==a.run_id
    run('upload_qualified_smoke',f'set -e; cd {REMOTE}; test ! -e qualification.json; dd of=qualification.json status=none; echo "{sha(output)}  qualification.json" | sha256sum -c -',input=output.read_bytes())
    print(json.dumps({k:v for k,v in report.items() if k not in ('arrays','device')}),flush=True)
