"""Actual HTTP->Slurm->GPU->HTTP return audit; does not submit an inverse."""
import json
import time
import urllib.request
from pathlib import Path
import numpy as np
from remote_tasks import ROOT,BASELINE,read_upload
URL='http://127.0.0.1:8768'
JID='gpu_a13a3eae366d472f97d7657aad7610f2'
def api(path,body=None):
    request=urllib.request.Request(URL+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=30) as response:return json.load(response)
job=api('/api/gpu/jobs/'+JID)
assert job['state']=='done'
result=api('/api/gpu/jobs/'+JID+'/result')
spectra=np.array([c['spectrum'] for c in result['roi_channels']])
assert spectra.shape==(5,20001) and np.all(np.isfinite(spectra))
with np.load(ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz',allow_pickle=False) as a:
    difference=float(np.max(abs(spectra-a['spectra'])))
assert difference<1e-9
with urllib.request.urlopen(URL+'/api/gpu/jobs/'+JID+'/download/npz') as response: raw=response.read()
p,(axis,reloaded)=read_upload(raw)
assert np.array_equal(reloaded,spectra)
# Exercise retained CPU route with a cheap narrow-band parallel TMM case.
cpu=api('/api/jobs',dict(BASELINE,mode='plane',start_nm=400.,stop_nm=402.))
for _ in range(60):
    state=api('/api/jobs/'+cpu['id'])
    if state['state'] in ('done','error','cancelled'):break
    time.sleep(.5)
assert state['state']=='done',state
cpu_result=api('/api/jobs/'+cpu['id']+'/result')
assert np.all(np.isfinite(cpu_result['spectrum']))
report=dict(web_job=JID,slurm_job=job['slurm_id'],state=job['state'],GPU_seconds=result['elapsed_seconds'],
            fullband_max_abs_vs_CPU=difference,NPZ_download_reimport_exact=True,CPU_retained_route='passed',
            browser_visual_QA='not completed: browser automation timeout',
            new_web_inverse_full_run='not repeated; runner1686841 completed; API/contract regression passed')
target=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011/live_audit.json'
target.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
