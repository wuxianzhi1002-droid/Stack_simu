import sys,csv
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;H=np.asarray(F['H']);gb=H@np.asarray(F['R']);g=[None,(np.zeros(3),gb[:,0],gb[:,1],'rect',25.,20.)]
for h,c,e in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);g.append((np.asarray(c),u,v,'rect',25.,20.))
g.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),34.),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',D['pixels'][0]*D['pixel_um']/2000,D['pixels'][1]*D['pixel_um']/2000)])
names=['Input','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];allq={k:[] for k in range(1,6)}
for m in range(44,132):
 a=np.load(ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw'/f'native_kernel_m{m:03d}_v2.npz');pos=a['positions_design_mm'];w=a['weight_by_surface']
 for k in range(1,6):
  c,u,v,typ,A,B=g[k];d=pos[:,:,k]-c;q=np.stack([d@u,d@v],axis=-1);mask=(w[:,:,k-1]>0)&np.isfinite(q).all(-1);z=q[mask]
  if len(z):allq[k].append(z)
 print('read M0.1',m,flush=True)
rows=[]
for k in range(1,6):
 z=np.concatenate(allq[k]);lo=z.min(0);hi=z.max(0);typ=g[k][3];A,B=g[k][4:]
 if typ=='off':rad=np.hypot(z[:,0]-A,z[:,1]);W=Hh=2*rad.max();mu=B-rad.max();mv=np.nan
 else:W=2*max(abs(lo[0]),abs(hi[0]));Hh=2*max(abs(lo[1]),abs(hi[1]));mu=A-max(abs(lo[0]),abs(hi[0]));mv=B-max(abs(lo[1]),abs(hi[1]))
 rows.append({'surface':names[k],'model':'M0.1 all-fiber union','clear_width_or_diameter_mm':2*A if typ=='rect' else 2*B,'clear_height_mm':2*B if typ=='rect' else np.nan,'required_width_or_diameter_mm':W,'required_height_mm':Hh,'margin_width_or_radial_mm':mu,'margin_height_mm':mv,'u_min_mm':lo[0],'u_max_mm':hi[0],'v_min_mm':lo[1],'v_max_mm':hi[1],'scope':'all 5 fibers; old same-ID 88 orders x17 anchors; finite sample'})
with open(HERE/'results_M0p1_all_fiber_union_v1.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(rows)