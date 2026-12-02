"""Actual exploratory spectrum -> web -> Slurm smoke, not accuracy certification."""
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011'
BASE='http://127.0.0.1:8768'
with urllib.request.urlopen(BASE+'/api/gpu/jobs/gpu_88f21f0203b24460a6d8982adfcd6ab8/result',timeout=20) as response:
    source=json.load(response)
p=dict(source['parameters'],check_level='spectral')
body=dict(kind='invert_tmm',parameters=p,observations=dict(parameters=p,validation=source['validation'],
    wavelength_nm=source['wavelength_nm'],spectra=[r['spectrum'] for r in source['roi_channels']],
    roi_ids=[r['id'] for r in source['roi_channels']],roi_centers_um=[[r['x_um'],r['y_um']] for r in source['roi_channels']]))
request=urllib.request.Request(BASE+'/api/gpu/jobs',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=20) as response:receipt=json.load(response)
(OUT/'explore_inverse_live_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(receipt)
