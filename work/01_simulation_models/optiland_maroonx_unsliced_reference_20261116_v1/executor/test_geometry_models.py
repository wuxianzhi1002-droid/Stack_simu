from pathlib import Path
import json,importlib.util,hashlib
root=Path('.')
mat=json.loads(Path('work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/upstream/paper/material_caf2_2014.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('geo','work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/geometry_models_v1.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
for F in [100,500,1000,2000,5000]:
 m=g.prism_map(mat,F);valid=[x for x in m if x['camera_y_mm'] is not None];ys=[x['camera_y_mm'] for x in valid]
 print(F,len(valid),ys[0],ys[-1],min(ys),max(ys),all((ys[i+1]-ys[i])<0 for i in range(len(ys)-1)))
print('n',[(L,g.n_sellmeier(L,mat)) for L in [200,400,600]])
print('science',g.science_orders(54.49,46)[0:1],len(g.science_orders(54.49,46)[1]))
print('parasitic',g.propagating_orders(54.49,46))
