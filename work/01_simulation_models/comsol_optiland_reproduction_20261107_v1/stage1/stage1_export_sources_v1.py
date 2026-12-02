from pathlib import Path
import json,csv,hashlib
import numpy as np
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text(encoding='utf8'));s=f['source'];pos=np.array(s['pupil_positions_design_mm']);dirs=np.array(s['directions_design_per_slit']);wp=np.array(s['pupil_weights']);ws=np.array(s['slit_weights']);out=[]
for i in range(49):
 for j in range(96):out.append((i*96+j,*pos[j],*dirs[i],float(ws[i]*wp[j])))
a=np.array(out);assert a.shape==(4704,8);assert abs(a[:,-1].sum()-1)<1e-12
with (p/'stage1_source_science_v1.txt').open('w',encoding='utf8',newline='') as w:
 w.write('% x y z in mm, dx dy dz unit vectors\n')
 for r in a:w.write(' '.join(format(v,'.17g') for v in r[1:7])+'\n')
with (p/'stage1_source_science_v1.csv').open('w',encoding='utf8',newline='') as h:
 w=csv.writer(h);w.writerow(['ray_id','x_mm','y_mm','z_mm','dx','dy','dz','quadrature_weight']);w.writerows(out)
print('rays',len(a),'weight_sum',a[:,-1].sum())
