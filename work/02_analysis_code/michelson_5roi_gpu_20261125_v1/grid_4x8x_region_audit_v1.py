"""Guard 4x/8x phase ratio differences with location and edge-excluded regions."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';P=R/'grid_guard_4x8x_01';O=R/'grid_4x8x_region_audit_01'
if O.exists():raise FileExistsError(O)
z=np.load(P/'data.npz');f=z['rfft_frequency_m_inv'];w=np.divide(1e9,f,out=np.full_like(f,np.inf),where=f>0);m=z['reference_mask'];a=z['ratio_phase_calibrated_4x'];b=z['ratio_phase_calibrated_8x'];rows=[]
for i in range(5):
 d=abs(a[i]-b[i]);j=np.nanargmax(d);e={'channel':i,'max_abs':float(d[j]),'max_wavelength_nm':float(w[j]),'regions':{}}
 for margin in (0.,.15,.5,2.):
  keep=m[i]&(w>=200+margin)&(w<=600-margin)&np.isfinite(d);e['regions'][str(margin)]={'max_abs':float(np.max(d[keep])),'rms':float(np.sqrt(np.mean(d[keep]**2))),'count':int(keep.sum())}
 rows.append(e)
O.mkdir();report={'scope':'Same fixed optical model; 4x vs 8x spectral integration grid and same 200000-sample FFT. Not a test of upstream sampling or spectral-node interpolation.','input_sha256':hashlib.sha256((P/'data.npz').read_bytes()).hexdigest(),'rows':rows};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
