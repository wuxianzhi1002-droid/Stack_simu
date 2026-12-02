"""Start exactly one direct-cloud numerical run with persistent intent and receipt."""
import datetime as dt
import json
import cloud_ops as ops

def main():
    authority=ops.OUT/'launch_authority_001.json'
    assert not authority.exists(),'Existing launch intent must be reconciled before any retry'
    run=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H%M%S')
    ops.upload(ops.HERE/'run_cloud.sh','run_cloud.sh')
    ops.save(authority,dict(run_id=run,host=ops.HOST,root=ops.REMOTE,scheduler='none',
             created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='INTENT_BEFORE_SSH',
             command=['nohup','timeout','-k','10s','3550s','bash','run_cloud.sh',run],
             run_script_sha256=ops.sha(ops.HERE/'run_cloud.sh'),maximum_wait_seconds=3600))
    result=ops.query('launch_cloud_once',f'''set -euo pipefail
cd {ops.REMOTE}
test -f ENVIRONMENT_READY
test ! -e SCIENCE_LAUNCH_INTENT
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"
(set -C; printf '%s\\n' '{run}' > SCIENCE_LAUNCH_INTENT)
bash -n run_cloud.sh
nohup timeout -k 10s 3550s bash run_cloud.sh {run} > run_{run}.stdout 2> run_{run}.stderr < /dev/null &
pid=$!
printf '%s\\n' "$pid" > run_{run}.pid
python3 -c 'import json,socket,time;json.dump(dict(run_id="{run}",pid=int("'"$pid"'"),host=socket.gethostname(),started_epoch=time.time(),scheduler="none"),open("run_{run}.receipt.json","x"),indent=2)'
cat run_{run}.receipt.json
''')
    ops.save(ops.OUT/'cloud_run_001.receipt.json',json.loads(result))
    print(result,flush=True)

if __name__=='__main__':main()
