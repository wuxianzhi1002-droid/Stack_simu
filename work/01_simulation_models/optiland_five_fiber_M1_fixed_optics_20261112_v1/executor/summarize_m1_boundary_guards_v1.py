import sys,csv,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;H=np.asarray(F['H']);gb=H@np.asarray(F['R']);G=[(np.zeros(3),np.array([1.,0.,0.]),np.array([0.,1.,0.]),'rect',25.,20.),(np.zeros(3),gb[:,0],gb[:,1],'rect',25.,20.)]
for h,c,e in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);G.append((np.asarray(c),u,v,'rect',25.,20.))
G.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),34.),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',D['pixels'][0]*D['pixel_um']/2000,D['pixels'][1]*D['pixel_um']/2000)])
NAMES=['Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];rows=[]
for m in range(44,132):
 a=np.load(HERE/'raw'/f'M1_m{m:03d}_boundary_guard_v1.npz');p=a['position_design_mm'];inten=a['trace_intensity'];fid=a['fiber_id'];
 # dims (lambda, mode, ray, surface, xyz)
 for k,nm in enumerate(NAMES,start=1):
  c,u,v,typ,A,B=G[k];d=p[:,:, :,k,:]-c;q=np.stack([d@u,d@v],axis=-1)
  prev=np.ones(inten.shape[:3],bool) if k==0 else inten[:,:,:,k-1]>0
  for mode,gname in enumerate(['core_edge_with_center_pupil','pupil_edge_with_center_core']):
   for f in range(1,6):
    mask=prev[:,mode,:]&(fid[mode]==f)&np.isfinite(q[:,mode]).all(axis=-1);z=q[:,mode][mask]
    if not len(z):continue
    lo=z.min(0);hi=z.max(0)
    if typ=='off':r=np.sqrt((z[:,0]-A)**2+z[:,1]**2);W=Ht=2*r.max();mu=B-r.max();mv=np.nan
    else:W=2*max(abs(lo[0]),abs(hi[0]));Ht=2*max(abs(lo[1]),abs(hi[1]));mu=A-max(abs(lo[0]),abs(hi[0]));mv=B-max(abs(lo[1]),abs(hi[1]))
    rows.append({'order':m,'guard_kind':gname,'fiber_id':f,'surface':nm,'required_fixed_center_width_mm':W,'required_fixed_center_height_mm':Ht,'margin_width_or_radial_mm':mu,'margin_height_mm':mv,'surviving_geometry_samples':int(len(z))})
out=HERE/'results_boundary_guard_extents_v1.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
summary=[]
for nm in NAMES:
 for gn in ['core_edge_with_center_pupil','pupil_edge_with_center_core']:
  rr=[r for r in rows if r['surface']==nm and r['guard_kind']==gn];z=max(rr,key=lambda r:max(r['required_fixed_center_width_mm'],r['required_fixed_center_height_mm']))
  summary.append({'surface':nm,'guard_kind':gn,'max_width_or_diameter_mm':max(r['required_fixed_center_width_mm'] for r in rr),'max_height_mm':max(r['required_fixed_center_height_mm'] for r in rr),'worst_order':z['order'],'worst_fiber':z['fiber_id'],'minimum_width_or_radial_margin_mm':min(r['margin_width_or_radial_mm'] for r in rr),'minimum_height_margin_mm':min([r['margin_height_mm'] for r in rr if np.isfinite(r['margin_height_mm'])],default=np.nan)})
with open(HERE/'results_boundary_guard_summary_v1.csv','w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
print(json.dumps({'rows':len(rows),'unique_orders':len(set(r['order'] for r in rows)),'summary':summary},indent=2))