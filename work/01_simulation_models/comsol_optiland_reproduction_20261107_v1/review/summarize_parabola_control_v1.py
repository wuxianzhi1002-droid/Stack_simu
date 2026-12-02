from pathlib import Path
import json,numpy as np
p=Path('work/01_simulation_models/comsol_optiland_reproduction_20261107_v1')
g=json.loads((p/'frozen_prescription.json').read_text(encoding='utf-8'))['camera']['native_geometry']
f=np.array(g['vertex_design_mm'])-g['f_parent_mm']*np.array(g['axis'])
print('expected_parent_focus_design_mm',f.tolist())
for k in [1,2]:
 log=p/f'stage1/stage1_parabola_control_v{k}_stdout.log'
 rows=[list(map(float,l.split(',')[2:])) for l in log.read_text(errors='replace').splitlines() if l.startswith('RAY,')]
 a=np.array(rows);d=a[:,3:]-a[:,:3];d/=np.linalg.norm(d,axis=1)[:,None];t=((f-a[:,:3])*d).sum(axis=1);miss=np.linalg.norm(a[:,:3]+t[:,None]*d-f,axis=1)
 print(k,len(rows),'max_focus_miss_mm',float(miss.max()),'rms',float(np.sqrt(np.mean(miss**2))))
