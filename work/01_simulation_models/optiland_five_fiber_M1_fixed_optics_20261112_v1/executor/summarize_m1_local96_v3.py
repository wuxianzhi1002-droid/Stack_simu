import sys,json,csv
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;names=['Input','Echelle','Prism entry','Prism exit','OAP','Fixed CCD'];H=np.asarray(F['H']);gb=H@np.asarray(F['R']);G=[(np.zeros(3),[1.,0,0],[0.,1,0],'rect',np.inf,np.inf),(np.zeros(3),gb[:,0],gb[:,1],'rect',25.,20.)]
for h,c,e in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);G.append((np.asarray(c),u,v,'rect',25.,20.))
G.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),34.),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',D['pixels'][0]*D['pixel_um']/2000,D['pixels'][1]*D['pixel_um']/2000)])
def xy(p,k):c,u,v,*_=G[k];d=p-c;return np.stack([d@u,d@v],axis=-1)
def metric(p,inten,fid,k,f):
 alive=np.ones(len(fid),bool) if k==0 else inten[:,k-1]>0;z=xy(p[:,k],k)[alive&(fid==f)]
 if not len(z):return None
 lo=z.min(0);hi=z.max(0)
 if G[k][3]=='off':r=np.hypot(z[:,0]-G[k][4],z[:,1]);W=Ht=2*r.max()
 else:W=2*max(abs(lo[0]),abs(hi[0]));Ht=2*max(abs(lo[1]),abs(hi[1]))
 return len(z),W,Ht
support=json.loads((HERE/'checkpoints/local32_exact_support_v1.json').read_text());sup={(r['condition'],r['mode']):r for r in support};rows=[]
for path in sorted((HERE/'raw').glob('M1_local96_*_v1.npz')):
 a=np.load(path);cond=json.loads(str(a['condition_json']));mode='virtual' if 'virtual' in path.name else 'formal';sr=sup[(cond['tag'],mode)]
 if sr['exact_match']:
  o=np.load(HERE/'raw'/f'M1_m{cond["order"]:03d}_{mode}_v1.npz');li=int(sr['anchor_index']);cp=o['position'][li];ci=o['weight'][li];cf=o['fiber']
 else:
  o=np.load(ROOT/sr['raw_path']);cp=o['position'];ci=o['weight'];cf=o['fiber']
 for pop,pk,wk,fk in [('96x96_interior','interior_position_design_mm','interior_trace_intensity','interior_fiber_id'),('joint_edge_guard_zero_weight','joint_boundary_position_design_mm','joint_boundary_trace_intensity','joint_boundary_fiber_id')]:
  p=a[pk];inten=a[wk];fid=a[fk]
  for k,nm in enumerate(names):
   for f in range(1,6):
    x=metric(p,inten,fid,k,f);y=metric(cp,ci,cf,k,f)
    if x is None or y is None:continue
    rows.append({'case':cond['tag'],'order':cond['order'],'lambda_nm':cond['actual_lambda_nm'],'coarse_lambda_nm':cond['actual_lambda_nm'],'coarse_origin':sr['origin'],'mode':mode,'population':pop,'surface':nm,'fiber_id':f,'sample_count':x[0],'required_width_or_diameter_mm':x[1],'required_height_mm':x[2],'coarse_same_wavelength_width_mm':y[1],'coarse_same_wavelength_height_mm':y[2],'footprint_support_delta_width_mm':x[1]-y[1],'footprint_support_delta_height_mm':x[2]-y[2],'interpretation':'finite-sample footprint support change; not quadrature convergence'})
with open(HERE/'results_local96_same_wavelength_v3.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(json.dumps({'rows':len(rows),'exact_coarse_new_rays':sum(not r['exact_match'] for r in support),'cases':sorted(set(r['case'] for r in rows)),'largest_support':max(rows,key=lambda r:max(float(r['required_width_or_diameter_mm']),float(r['required_height_mm'])))},indent=2))