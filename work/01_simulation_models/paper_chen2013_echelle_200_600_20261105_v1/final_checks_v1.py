from pathlib import Path
import json,sys,platform
import numpy as np,scipy,matplotlib
import design_model_v3 as m
import validate_model_v3 as v
ROOT=Path(__file__).resolve().parent;O=ROOT/'results_v3'
fine=json.loads((O/'validation_v3.json').read_text())
coarse=[]
for order,lo,hi in m.intervals():
 for l in np.linspace(lo,hi,11):coarse.append(v.line_width(l,order))
jchanges=[]
for l in [200.,400.,600.]:
 order=int(np.floor(m.K()/l+.5))
 j1=m.fieldjac(l,order,step=1e-4);j2=m.fieldjac(l,order,step=5e-5)
 jchanges.append(float(np.max(np.abs(j1-j2))))
material=json.loads((O/'material_check_v1.json').read_text())
r=dict(coarse_sample_count=len(coarse),fine_sample_count=fine['wavelength_order_samples'],coarse_max_fwhm_nm=max(x['fwhm_nm'] for x in coarse),fine_max_fwhm_nm=fine['ideal_FWHM_nm_range'][1],max_FWHM_change_nm=abs(max(x['fwhm_nm'] for x in coarse)-fine['ideal_FWHM_nm_range'][1]),source_jacobian_step_halving_max_changes=jchanges,material_max_reference_error=material['max_error'],environment=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,platform=platform.platform(),random_seed='none'))
assert material['max_error']<5e-6
assert fine['ideal_FWHM_nm_range'][1]<.04 and fine['minimum_FWHM_pixels']>2
assert fine['finite_pupil']['failed_geometric_acceptance']==0
assert fine['refined_min_geometric_edge_gap_mm']>.0135
(O/'final_checks_v1.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r,indent=2))
