from pathlib import Path
import json,numpy as np
import design_model_v3 as m
ROOT=Path(__file__).resolve().parent
rows=[dict(wavelength_nm=l,n_measured=n,n_calculated=float(m.caf2(l)),difference=float(m.caf2(l)-n)) for l,n in m.MATERIAL['reference_points']]
r=dict(reference=m.MATERIAL,points=rows,max_error=max(abs(x['difference']) for x in rows),n_200=float(m.caf2(200)),n_600=float(m.caf2(600)))
(ROOT/'results_v3/material_check_v1.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r,indent=2));assert r['max_error']<5e-6
