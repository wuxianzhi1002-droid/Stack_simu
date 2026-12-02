"""Verify actual web remote completion and exported five-channel data."""
import io
import json
from pathlib import Path
import urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011'
jid=json.loads((OUT/'tmm_live_receipt.json').read_text())['id']
BASE='http://127.0.0.1:8768'
def read(path):
    with urllib.request.urlopen(BASE+path,timeout=30) as r:return r.read()
job=json.loads(read('/api/gpu/jobs/'+jid));assert job['state']=='done'
d=json.loads(read('/api/gpu/jobs/'+jid+'/result'))
pred=np.array([r['spectrum'] for r in d['roi_channels']]);obs=np.array(d['observed_spectra']);res=np.array(d['residual_spectra'])
assert pred.shape==obs.shape==res.shape==(5,20001)
assert np.array_equal(pred-obs,res)
assert d['inverse_summary']['spatial_forward_calls']==0 and d['task_kind']=='invert_tmm'
with np.load(io.BytesIO(read('/api/gpu/jobs/'+jid+'/download/npz')),allow_pickle=False) as a:
    assert np.array_equal(a['roi_spectra'],pred)
    assert np.array_equal(a['observed_spectra'],obs)
    assert np.array_equal(a['residual_spectra'],res)
    assert a['roi_ids'].tolist()==['C','X-','X+','Y-','Y+']
    assert a['wavelength_nm'].shape==(20001,)
csv=np.loadtxt(io.BytesIO(read('/api/gpu/jobs/'+jid+'/download/csv')),delimiter=',',skiprows=1)
assert csv.shape==(20001,6) and np.allclose(csv[:,1:].T,pred,rtol=1e-10,atol=1e-11)
export=json.loads(read('/api/gpu/jobs/'+jid+'/download/json'));assert export['task_kind']=='invert_tmm'
source=json.loads(read('/api/gpu/jobs/gpu_a13a3eae366d472f97d7657aad7610f2/result'))
assert np.array_equal(obs,np.array([c['spectrum'] for c in source['roi_channels']]))
record=dict(job_id=jid,slurm_id=job['slurm_id'],status='passed',shape=[5,20001],
    summary=d['inverse_summary'],observation_exact_match=True,npz_roundtrip_exact=True,csv_checked=True,json_checked=True,
    browser_visual_QA=False)
(OUT/'tmm_live_audit.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record,indent=2))
