import sys,json,csv
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;OUT=HERE;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx;names=['Input','Echelle','Prism entry','Prism exit','OAP','Fixed CCD'];H=np.asarray(F['H']);gb=H@np.asarray(F['R']);G=[(np.zeros(3),np.array([1.,0,0]),np.array([0.,1,0]),'rect',np.inf,np.inf),(np.zeros(3),gb[:,0],gb[:,1],'rect',25.,20.)]
for h,c,e in faces:
 u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);G.append((np.asarray(c),u,v,'rect',25.,20.))
G.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),34.),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',float(D['pixels'][0])*D['pixel_um']/2000,float(D['pixels'][1])*D['pixel_um']/2000)])
def xy(p,k):
 c,u,v,*_=G[k];d=p-c;return np.stack([d@u,d@v],axis=-1)
def calc(p,intensity,fid,k,f):
 mask=(intensity[:,k-1]>0) if k>0 else np.ones(len(fid),bool);mask &= fid==f;q=xy(p[:,k],k)[mask];
 if not len(q):return None
 lo=q.min(0);hi=q.max(0);typ=G[k][3];A,B=G[k][4:]
 if typ=='off':r=np.sqrt((q[:,0]-A)**2+q[:,1]**2);W=Hh=2*r.max();mu=B-r.max();mv=np.nan
 else:W=2*max(abs(lo[0]),abs(hi[0]));Hh=2*max(abs(lo[1]),abs(hi[1]));mu=A-max(abs(lo[0]),abs(hi[0]));mv=B-max(abs(lo[1]),abs(hi[1]))
 return (len(q),lo,hi,W,Hh,mu,mv)
rows=[]
for path in sorted(OUT.glob('raw/M1_local96_*_v1.npz')):
 a=np.load(path);q=json.loads(str(a['condition_json']));mode='virtual' if 'virtual' in path.name else 'formal'
 cr=np.load(OUT/'raw'/f'M1_m{q["order"]:03d}_{mode}_v1.npz');li=int(np.argmin(abs(cr['wavelength_nm']-q['actual_lambda_nm'])));cw=cr['weight'][li];cpos=cr['position'][li]
 for pop,pkey,wkey,fkey in [('interior','interior_position_design_mm','interior_trace_intensity','interior_fiber_id'),('joint_edge_guard','joint_boundary_position_design_mm','joint_boundary_trace_intensity','joint_boundary_fiber_id')]:
  pos=a[pkey];inten=a[wkey];fid=a[fkey]
  for k,nm in enumerate(names):
   for f in range(1,6):
    z=calc(pos,inten,fid,k,f)
    if z is None:continue
    n,lo,hi,W,Hh,mu,mv=z
    # Compare the nearest coarse formal/virtual sample at same order and wavelength.
    cmask=(cw[:,k-1]>0 if k>0 else np.ones(7680,bool))&(cr['fiber']==f);cq=xy(cpos[:,k],k)[cmask]
    if len(cq):
     clo=cq.min(0);chi=cq.max(0)
     if G[k][3]=='off':crad=np.sqrt((cq[:,0]-G[k][4])**2+cq[:,1]**2);cW=cH=2*crad.max()
     else:cW=2*max(abs(clo[0]),abs(chi[0]));cH=2*max(abs(clo[1]),abs(chi[1]))
    else:cW=cH=np.nan
    rows.append({'case':q['tag'],'order':q['order'],'lambda_nm':q['actual_lambda_nm'],'mode':mode,'population':pop,'surface':nm,'fiber_id':f,'incoming_rays':n,'required_width_mm':W,'required_height_mm':Hh,'width_or_radial_margin_mm':mu,'height_margin_mm':mv,'coarse_required_width_mm':cW,'coarse_required_height_mm':cH,'delta_width_mm':W-cW,'delta_height_mm':Hh-cH})
with open(OUT/'results_local96_vs_coarse_v1.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(json.dumps({'rows':len(rows),'cases':sorted(set(x['case'] for x in rows)),'example_max':max(rows,key=lambda r:max(r['required_width_mm'],r['required_height_mm']))},indent=2))