from pathlib import Path
import json
import numpy as np
R=Path(__file__).resolve().parent
a=json.loads((R/'local_jacobian_budget_v2.json').read_text());rows=[]
for x in a['rows']:
 j=np.array(x['normal_projection_J']);ratios={str(p):float(abs(j[0]/j[1])*np.sqrt((p/.2)**2-1)) for p in [.4,.8]}
 rows.append({'order':x['order'],'wavelength_nm':x['wavelength_nm'],'max_Mdv_over_Mdu_for_local_touch_by_pitch_mm':ratios})
na=a['NA_accept'];budgets=[{'Mdu':mu,'Mdv':mv,'core_image_du_um':200*mu,'core_image_dv_um':200*mv,'ideal_uniform_radiance_fraction_ellipse_approx':mu*mv*(na/.22)**2} for mu,mv in [(.1,.05),(.1,.025),(.2,.05),(.25,.1)]]
result={'task_id':a['task_id'],'scope':'Analytic anisotropic entrance boundary screen only, no physical relay or new native optical model','ratio_ranges':{str(p):[min(x['max_Mdv_over_Mdu_for_local_touch_by_pitch_mm'][str(p)] for x in rows),max(x['max_Mdv_over_Mdu_for_local_touch_by_pitch_mm'][str(p)] for x in rows)] for p in [.4,.8]},'budget':budgets,'rows':rows,'limitations':'Uses baseline local linear projection, no aberration, global interorder packing, NA field dependence or guard. Elliptical angular acceptance is wholly within NA0.22 in listed cases. No rotation or core truncation implied.'}
(R/'anisotropic_boundary_screen.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
