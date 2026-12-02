"""Submit one actual web TMM job from previously generated spatial observations."""
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011'
BASE='http://127.0.0.1:8768'
def get(path):
    with urllib.request.urlopen(BASE+path,timeout=20) as r:return json.load(r)
source=get('/api/gpu/jobs/gpu_a13a3eae366d472f97d7657aad7610f2/result')
p=dict(source['parameters'],check_level='spectral')
body=dict(kind='invert_tmm',parameters=p,observations=dict(parameters=p,wavelength_nm=source['wavelength_nm'],
    spectra=[c['spectrum'] for c in source['roi_channels']],roi_ids=[c['id'] for c in source['roi_channels']],
    roi_centers_um=[[c['x_um'],c['y_um']] for c in source['roi_channels']]))
request=urllib.request.Request(BASE+'/api/gpu/jobs',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=20) as r:receipt=json.load(r)
(OUT/'tmm_live_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(receipt)
