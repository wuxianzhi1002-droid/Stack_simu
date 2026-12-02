"""Audit completed exploratory inverse plus JSON/NPZ/CSV unverified labels."""
import io
import json
from pathlib import Path
import urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011'
BASE='http://127.0.0.1:8768'
receipt=json.loads((OUT/'explore_inverse_live_receipt.json').read_text())
url=BASE+'/api/gpu/jobs/'+receipt['id']
with urllib.request.urlopen(url,timeout=20) as response:job=json.load(response)
if job['state']!='done':raise RuntimeError('Not yet completed: '+job['state']+' '+job['message'])
with urllib.request.urlopen(url+'/result',timeout=20) as response:data=json.load(response)
assert data['task_kind']=='invert_tmm_explore'
assert data['checks']['status']==data['validation']['status']=='unverified'
assert data['parameters']['hsq_nm']==32. and data['parameters']['pss_nm']==12.
pred=np.asarray([r['spectrum'] for r in data['roi_channels']]);obs=np.asarray(data['observed_spectra'])
assert pred.shape==(1,51) and np.isfinite(pred).all()
assert np.allclose(np.asarray(data['residual_spectra']),pred-obs,rtol=0,atol=1e-15)
assert data['inverse_summary']['estimated_parameters']==['L_um']
assert data['parameters']['beta_x_deg']==data['parameters']['beta_y_deg']==0.
with urllib.request.urlopen(url+'/download/npz',timeout=20) as response:raw=response.read()
with np.load(io.BytesIO(raw),allow_pickle=False) as a:
    assert json.loads(str(a['validation_json'].item()))['status']=='unverified'
    assert np.array_equal(a['roi_spectra'],pred)
    assert np.array_equal(a['observed_spectra'],obs)
with urllib.request.urlopen(url+'/download/csv',timeout=20) as response:
    assert response.read().decode().startswith('# UNVERIFIED')
with urllib.request.urlopen(url+'/download/json',timeout=20) as response:
    assert json.load(response)['validation']['status']=='unverified'
audit=dict(passed=True,web_id=job['id'],slurm_id=job['slurm_id'],shape=list(pred.shape),
           summary=data['inverse_summary'],limits='Single narrowband smoke; not uniqueness or precision certification')
(OUT/'explore_inverse_live_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
