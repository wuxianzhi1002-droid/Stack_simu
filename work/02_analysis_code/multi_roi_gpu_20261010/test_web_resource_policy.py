"""Offline API/script contract tests: no SSH submissions or simulations."""
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import numpy as np

os.environ['OPTICS_WEB_NO_RESUME']='1'
root=Path(__file__).resolve().parents[3]
folder=root/'work/02_analysis_code'/sys.argv[1]
sys.path.insert(0,str(folder))
spec=importlib.util.spec_from_file_location('tested_web_app',folder/'app.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
import remote_tasks as remote
from web_gpu_policy import choose_partition, transfer_pending
def resources(n5090,n4090):
    return f'Partition free total\ngpu_5090 {n5090} 248\ngpu_4090 {n4090} 248\nhp_5090 0 408\nhp_4090 0 272\n'
assert choose_partition('available_first',lambda _:resources(1,1))=='gpu_5090'
assert choose_partition('available_first',lambda _:resources(0,1))=='gpu_4090'
assert choose_partition('available_first',lambda _:resources(0,0))=='gpu_5090'
for state in ['CANCELLED','RUNNING','PENDING']:
    commands=[];scripts=[]
    job=dict(gpu_policy='available_first',selected_partition='gpu_5090',slurm_id='123')
    def ssh(command):
        commands.append(command)
        if command.startswith('sinfo'): return resources(0,1)
        if command.startswith('sacct'): return state+'|'
        if command.startswith('scancel'): return ''
        if 'sbatch --parsable' in command: return '456'
        raise AssertionError(command)
    def update(**fields):job.update(fields)
    changed=transfer_pending('/remote',None,job,ssh,None,update,scripts.append)
    assert changed==(state=='CANCELLED')
    assert sum('sbatch --parsable' in x for x in commands)==int(state=='CANCELLED')
    assert ('scancel --state=PENDING 123' in commands)==(state=='PENDING')
    if changed: assert job['slurm_id']=='456' and scripts==['gpu_4090']
calls=[]
def capture(kind,p,observations=None,gpu_policy='available_first'):
    calls.append((kind,gpu_policy))
    return m.jsonify(kind=kind,gpu_policy=gpu_policy),202
m.create=capture
client=m.app.test_client()
p=dict(remote.BASELINE)
axis=p['start_nm']+np.arange(20001)*p['output_step_nm']
observed=dict(parameters=p,wavelength_nm=axis.tolist(),spectra=np.zeros((5,20001)).tolist(),
              roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS.tolist())
for policy,partition in remote.GPU_POLICIES.items():
    for kind in ('simulate_explore','invert_tmm_explore','invert_tmm','invert'):
        script=remote.script(kind,remote.REMOTE+'/web_jobs/test_policy',policy)
        assert '#SBATCH --partition='+partition in script
        assert '#SBATCH --time=01:00:00' in script
        assert '#SBATCH --time=04:00:00' not in script
        assert '#SBATCH --cpus-per-task='+str(6 if partition=='gpu_4090' else 8) in script
        assert '/web_device_gate.py --original ' in script
        assert '/device_qualification.json' in script
    for candidate in remote.PARTITIONS:
        s=remote.script('simulate_explore',remote.REMOTE+'/web_jobs/test_policy',policy,candidate)
        assert '#SBATCH --partition='+candidate in s
        assert '#SBATCH --cpus-per-task='+str(remote.PARTITION_CPUS[candidate]) in s
        if candidate.startswith('hp_'):assert '#SBATCH --account='+remote.PARTITION_ACCOUNTS[candidate] in s
    for kind in ['simulate','invert_tmm']+(['invert_unknown','invert_tmm_high_tilt'] if 'unknown_film' in sys.argv[1] else []):
        response=client.post('/api/gpu/jobs',json=dict(kind=kind,parameters=p,observations=observed,gpu_policy=policy))
        assert response.status_code==202,(kind,response.json)
        assert calls[-1][1]==policy
    # Upload pathway separately preserves resource choice.
    m.read_upload=lambda *a,**k: (p,(axis,np.zeros((5,20001))),{})
    response=client.post('/api/gpu/upload-inverse',data=dict(file=(io.BytesIO(b'test'),'test.npz'),kind='invert_tmm',gpu_policy=policy))
    assert response.status_code==202,response.json
    assert calls[-1][1]==policy
assert client.post('/api/gpu/jobs',json=dict(parameters=p,gpu_policy='shell injection')).status_code==400
assert client.post('/api/gpu/jobs',json=dict(parameters=p)).json['gpu_policy']=='available_first'
print(json.dumps(dict(page=sys.argv[1],passed=True,captured_routes=len(calls),
                      scope='Offline routing, upload, defaults, whitelist, per-allocation gate and Slurm script only')))
