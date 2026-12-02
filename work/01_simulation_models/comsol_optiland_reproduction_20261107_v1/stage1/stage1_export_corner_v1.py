from pathlib import Path
import json,csv
import numpy as np
p=Path(__file__).resolve().parent;f=json.loads((p.parent/'frozen_prescription.json').read_text());s=f['source'];pts=np.asarray(s['pupil_positions_design_mm']);pupil=np.asarray(s['pupil_xy_opt_mm']);fields=np.array([[0.,0.],[-.01,-.015],[-.01,.015],[.01,-.015],[.01,.015]]);th=np.deg2rad(-15);si=np.array(s['incident_direction_design']);ai=np.array(s['slit_main_direction_ai']);ci=np.array(s['slit_cross_direction_ci']);rows=[]
for j,(x,y) in enumerate(fields):
 u=x*np.cos(th)-y*np.sin(th);v=x*np.sin(th)+y*np.cos(th);d=si+u/300*ai+v/300*ci;d/=np.linalg.norm(d)
 for k,P in enumerate(pts):rows.append([j*96+k,*P,*d])
with (p/'stage1_source_corner_v1.txt').open('w',encoding='utf8') as o:
 o.write('% x y z in mm, dx dy dz unit vectors; diagnostic only\n')
 for r in rows:o.write(' '.join(format(x,'.17g') for x in r[1:])+'\n')
with (p/'stage1_source_corner_v1.csv').open('w',encoding='utf8',newline='') as h:
 w=csv.writer(h);w.writerow(['ray_id','x_mm','y_mm','z_mm','dx','dy','dz']);w.writerows(rows)
print('diagnostic rays',len(rows),'no science weights')
