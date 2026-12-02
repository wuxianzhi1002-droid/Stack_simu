import json
from pathlib import Path
import urllib.request
BASE='http://127.0.0.1:8769'
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011'
with urllib.request.urlopen(BASE+'/api/gpu/pilot-observations') as response:data=json.load(response)
p=data['parameters']
payload=dict(kind='invert_unknown',parameters=p,observations=dict(parameters=p,
    wavelength_nm=data['wavelength_nm'],spectra=[r['spectrum'] for r in data['roi_channels']],
    roi_ids=[r['id'] for r in data['roi_channels']],roi_centers_um=[[r['x_um'],r['y_um']] for r in data['roi_channels']]))
req=urllib.request.Request(BASE+'/api/gpu/jobs',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=30) as response:receipt=json.load(response)
(OUT/'live_receipt.json').write_text(json.dumps(receipt),encoding='utf-8')
print(receipt)
