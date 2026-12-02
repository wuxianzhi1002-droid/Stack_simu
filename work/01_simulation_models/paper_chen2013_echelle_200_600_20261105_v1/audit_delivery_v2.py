from pathlib import Path
import json,hashlib,sys,platform
import numpy as np,scipy,matplotlib
import design_model_v2 as m
ROOT=Path(__file__).resolve().parent
pairs=[(184.95,1.51056),(193.37,1.50144),(206.27,1.49033),(248.35,1.46792),(365.12,1.44490),(486.30,1.43702),(587.60,1.43386),(632.98,1.43290)]
rows=[dict(wavelength_nm=l,manufacturer_rounded_n=n,calculated_n=float(m.caf2(l)),difference=float(m.caf2(l)-n)) for l,n in pairs]
a=json.loads((ROOT/'results_v2/validation_v1.json').read_text());b=json.loads((ROOT/'results_v2/validation_v2.json').read_text());par=json.loads((ROOT/'results_v2/system_parameters_v2.json').read_text())
res=dict(material_reference='Corning OptiGrade CaF2 June2024 p2, relative nitrogen at20C',material_table_checks=rows,max_material_table_difference=max(abs(r['difference']) for r in rows),n_200=float(m.caf2(200)),n_600=float(m.caf2(600)),refinement=dict(spectral_samples=[a['wavelength_order_samples'],b['wavelength_order_samples']],FWHM_max_change_nm=b['ideal_FWHM_nm_range'][1]-a['ideal_FWHM_nm_range'][1],pupil_rays=[a['finite_pupil']['rays'],b['finite_pupil']['rays']],collector_radius_change_mm=b['finite_pupil']['max_half_extents_mm']['collector_radius']-a['finite_pupil']['max_half_extents_mm']['collector_radius'],edge_gap_change_mm=b['refined_min_geometric_edge_gap_mm']-par['worst_slit_edge_gaps'][0]['min_slit_edge_gap_mm']),environment=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,platform=platform.platform(),random_seed='none'))
print(json.dumps(res,indent=2))
assert res['max_material_table_difference']<1e-5
assert b['ideal_FWHM_nm_range'][1]<.04 and b['minimum_FWHM_pixels']>=2 and b['finite_pupil']['failed_geometric_acceptance']==0
assert b['refined_min_geometric_edge_gap_mm']>.0135
(ROOT/'results_v2/final_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res,indent=2))
