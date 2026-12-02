import io
import json
from pathlib import Path
import urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011'
BASE='http://127.0.0.1:8769'
jid=json.loads((OUT/'live_receipt.json').read_text())['id']
url=BASE+'/api/gpu/jobs/'+jid
with urllib.request.urlopen(url,timeout=20) as r:job=json.load(r)
if job['state']!='done':raise RuntimeError('Not completed: '+job['state']+' '+job['message'])
with urllib.request.urlopen(url+'/result',timeout=20) as r:result=json.load(r)
assert result['task_kind']=='invert_unknown' and len(result['unknown_film_parameters'])==7
pred=np.asarray([c['spectrum'] for c in result['roi_channels']]);obs=np.asarray(result['observed_spectra'])
assert pred.shape==obs.shape==(5,20001) and np.isfinite(pred).all()
assert np.array_equal(np.asarray(result['residual_spectra']),pred-obs)
with urllib.request.urlopen(url+'/download/npz',timeout=20) as r:raw=r.read()
with np.load(io.BytesIO(raw),allow_pickle=False) as a:
    assert np.array_equal(a['roi_spectra'],pred)
    p=json.loads(str(a['parameters_json'].item()))
    for k in ['hsq_nm','pss_nm','soc_nm','tio2_nm']:assert p[k]==result['unknown_film_parameters'][k]
    assert json.loads(str(a['validation_json'].item()))['status']=='unknown_film_pilot'
with urllib.request.urlopen(url+'/download/json',timeout=20) as r:
    assert json.load(r)['unknown_film_parameters']==result['unknown_film_parameters']
with urllib.request.urlopen(url+'/download/csv',timeout=20) as r:
    assert r.read().decode().startswith('# UNVERIFIED')
summary=result['inverse_summary']
audit=dict(passed=True,web_id=jid,slurm_id=job['slurm_id'],shape=list(pred.shape),
           parameters=result['unknown_film_parameters'],RMSE=summary['joint']['RMSE'],
           compute_seconds=summary['elapsed_seconds'],total_seconds=summary['total_seconds'],
           limits='Web pipeline audit for original noise-free pilot; not general unknown-film accuracy certification')
(OUT/'live_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
