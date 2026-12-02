"""Compare adaptive-band P0 to wide-band saved fields, identical 16mm grid."""
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p0_adaptive_audit_01';O.mkdir(parents=True,exist_ok=False);rows=[]
for wav,mode,ad,wide in [(200,'0_0','p0_200_mode00_adaptive_01','p0_200_mode00_16mm_01'),(600,'2_2','p0_600_mode22_adaptive_01','p0_600_mode22_16mm_01')]:
 with np.load(R/ad/'p0_main_field.npz') as z:a=z['fields'].copy()
 with np.load(R/wide/'p0_main_field.npz') as z:b=z['fields'].copy()
 rows.append({'wavelength_nm':wav,'mode':mode,'relative_l2':[float(np.linalg.norm(a[i]-b[i])/np.linalg.norm(b[i])) for i in range(2)]})
r={'scope':'Discrete P0 support-window equality for two wavelengths/modes, same 16mm plane and output sample. Does not validate upstream/physical apertures.','rows':rows};(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
