from pathlib import Path
import json,importlib.util
from scipy.interpolate import PchipInterpolator
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('p',T/'review/geometric_reference_profile_v1.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
rows=P.read(T/'executor/c1b_full17/results/C1b_case_index_v1.json')['cases'];row=next(r for r in rows if r['arm']=='red' and r['order']==41 and r['node_index_17']==0);cal=P.chief_calibration(rows,'red',41);levels=[]
for n in [3,5,9,17]:
 step=16//(n-1);c=dict(cal,interpolator=PchipInterpolator(cal['wavelength_nm'][::step],cal['chief_uv_mm'][::step],axis=0));r=P.reference_case(row,c);levels.append(dict(nodes=n,result=r));print(n,[f['levels'][-1]['FWHM_nm'] for f in r['fibers']],flush=True)
out=dict(levels=levels,scope='Chief calibration derivative-node sensitivity for red591.89 only; no source refinement, native or camera change.');(T/'review/C2_red_calibration_gradient_levels_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
