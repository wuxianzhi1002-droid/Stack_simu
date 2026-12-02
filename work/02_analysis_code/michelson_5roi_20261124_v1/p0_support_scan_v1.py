"""Bound RF angular box reaching fixed P0 Nyquist square for saved wavelengths."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'p0_support_scan_01';O.mkdir(parents=True,exist_ok=False)
g=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));p=g['p0_frame'];B0=np.column_stack([p['x_global'],p['y_global'],p['z_global']]);q=np.linspace(-.03,.03,1201);X,Y=np.meshgrid(q,q);K=np.column_stack((X.ravel(),Y.ravel()));rows=[]
for w in [200.,400.,600.]:
 meta=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8'));pl=meta['planes'];B=np.array(pl['15']['R']);n=meta['medium_index'];d=np.column_stack((K/n,-np.sqrt(1-np.sum((K/n)**2,axis=1))))@B.T;n13=np.array(pl['13']['R'])[:,2];n13*=np.sign(np.mean(d@n13));ci=d@n13;t=n*(d-ci[:,None]*n13);d=t+np.sqrt(1-np.sum(t*t,axis=1))[:,None]*n13;n10=np.array(pl['10']['R'])[:,2];d=d-2*(d@n10)[:,None]*n10;out=d@B0;lim=w*1e-9/(2*15.625e-6);mask=(abs(out[:,0])<lim)&(abs(out[:,1])<lim);sel=K[mask];rows.append({'wavelength_nm':w,'p0_nyquist_q':lim,'accepted_rf_qx_range':[float(sel[:,0].min()),float(sel[:,0].max())],'accepted_rf_qy_range':[float(sel[:,1].min()),float(sel[:,1].max())]})
r={'scope':'Coarse deterministic geometrical support probe; sampling 5e-5 k0, not rigorous boundary or all-wavelength guarantee.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
