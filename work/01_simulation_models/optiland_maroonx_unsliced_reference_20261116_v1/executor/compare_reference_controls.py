from pathlib import Path
import json,importlib.util,math
T=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1');E=T/'executor';R=T/'review'
spec=importlib.util.spec_from_file_location('geo',E/'geometry_models_v1.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
mat=json.loads((E/'caf2_source_reference.json').read_text(encoding='utf-8'))
# Compare required fixed-geometry endpoints against independent review controls.
ref=json.loads((R/'prism_grism_reference_controls_v1.json').read_text(encoding='utf-8'))
for model in ref['models']:
 print(model['geometry']['name'],[(x['lambda_nm'],x['science_camera_y_over_f']) for x in [model['rows'][0],model['rows'][200],model['rows'][400]]])
# Direct q enumeration check at 200nm for normal 600 l/mm transmission surface.
print('bare q at 200', [q for q in range(-20,21) if q!=0 and abs(q*200e-6*600)<=1])
