"""Physical layout geometry and fast forward-only finite-body candidate screen."""
from pathlib import Path
import sys,json,math
import numpy as np
from scipy.spatial import ConvexHull
C=Path(__file__).resolve().parent;ROOT=C.parents[2];IN=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v16'
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v8')))
from native_common import index
def norm(d):return d/np.linalg.norm(d,axis=-1,keepdims=True)
def snell(d,n,ni,nt):
 d=np.asarray(d);dot=d@n;t=(np.asarray(ni)/np.asarray(nt))[...,None]*(d-dot[...,None]*n);val=1-np.sum(t*t,axis=-1)
 return t+np.sqrt(np.maximum(val,0))[...,None]*n,np.min(val)
def axes(n,xhint):
 z=norm(n);x=norm(xhint-z*(xhint@z));return np.column_stack((x,np.cross(z,x),z))
def load():
 r=json.loads((IN/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((IN/'surface_table.json').read_text(encoding='utf-8'));T={q['name']:q for q in tab}
 Rs=np.array(r['geometry']['source_local_to_physical_rotation']);rot=np.array(r['geometry']['layout_repair']['spectrometer_rigid_rotation']);seed=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v12/format_seed_search.json').read_text(encoding='utf-8'))
 faces=[(Rs.T@rot@np.array(a),Rs.T@rot@np.array(b)) for a,b in seed['fixed_prism_normals']]
 ref=Rs.T@rot@np.array(seed['camera_reference_direction']);ex=Rs.T@rot@np.array(seed['camera_dispersion_axis']);ey=Rs.T@rot@np.array(seed['camera_cross_axis'])
 Rg=np.array(T['Echelle_79lpm']['R']);d0=Rg@np.array([0,-np.sin(np.deg2rad(63.435))+57*.4*.079,np.sqrt(1-(-np.sin(np.deg2rad(63.435))+57*.4*.079)**2)])
 starts=[];dirs=[];waves=[];meta=[];upstream=[]
 for ca in r['cases']:
  if ca['order']!=round(2*np.sin(np.deg2rad(63.435))/(ca['wavelength_um']*.079)):continue
  for j in range(5):
   p=np.array(ca['rays']['Echelle_79lpm'][j][3:6]);pre=np.array(ca['rays']['C_spectrometer_OAP'][j][3:6]);incoming=norm(p-pre);dl=Rg.T@incoming;t=dl[:2].copy();t[1]+=ca['order']*ca['wavelength_um']*.079
   outgoing=Rg@np.array([*t,-np.sign(dl[2])*np.sqrt(max(0,1-t@t))]);starts.append(p);dirs.append(outgoing);waves.append(ca['wavelength_um']);meta.append([ca['wavelength_um'],ca['order'],j+1])
   ps=[np.array([0,[-1.6,-.8,0,.8,1.6][j],0])]+[np.array(ca['rays'][name][j][3:6]) for name in ['R1_relay_OAP','R2_relay_OAP','C_spectrometer_OAP','Echelle_79lpm']]
   upstream.append(ps)
 return {'report':r,'tab':tab,'T':T,'faces':faces,'ref':ref,'ex':ex,'ey':ey,'d0':d0,'start':np.array(starts),'dir':np.array(dirs),'wave':np.array(waves),'meta':meta,'upstream':np.array(upstream)}
DATA=load();N=np.array([index(DATA['report']['geometry']['material'],w) for w in DATA['wave']]);N0=index(DATA['report']['geometry']['material'],.4)
def volume_intersections(eq,a,b):
 f=a@eq[:,:3].T+eq[:,3];v=(b-a)@eq[:,:3].T
 lo=np.zeros(len(a));hi=np.ones(len(a));valid=np.ones(len(a),dtype=bool)
 for k in range(len(eq)):
  vv=v[:,k];ff=f[:,k];valid &= ~((np.abs(vv)<1e-10)&(ff>1e-6));t=-ff/np.where(np.abs(vv)>1e-10,vv,1)
  lo=np.maximum(lo,np.where(vv< -1e-10,t,-np.inf));hi=np.minimum(hi,np.where(vv>1e-10,t,np.inf))
 return valid&(np.minimum(hi,1-1e-7)-np.maximum(lo,1e-7)>1e-7)
def layout(x):
 # x = first gap, three internal chief lengths, second/third air gaps.
 gap=[x[0],x[4],x[5]];lengths=x[1:4];P=np.array(DATA['T']['Echelle_79lpm']['P']);ref=DATA['d0'].copy();a=DATA['start'].copy();d=DATA['dir'].copy()
 bodies=[];points=[a.copy()];poses=[];segments=[];forward=[];bad=0
 for k,(n1,n2) in enumerate(DATA['faces']):
  entry=P+gap[k]*ref;inside,_=snell(ref,n1,1,N0);exit=entry+lengths[k]*inside;out,_=snell(inside,n2,N0,1)
  t=((entry-a)@n1)/(d@n1);enter=a+t[:,None]*d;forward.append(t);segments.append((f'gap{k+1}',a.copy(),enter.copy()))
  di,v1=snell(d,n1,1,N);tt=((exit-enter)@n2)/(di@n2);leave=enter+tt[:,None]*di;forward.append(tt);segments.append((f'P{k+1}_inside',enter.copy(),leave.copy()))
  do,v2=snell(di,n2,N,1);bad+=int(v1<0 or v2<0)
  axis=norm(np.cross(n1,n2));apex=np.linalg.solve(np.vstack((n1,n2,axis)),[n1@entry,n2@exit,axis@entry]);u1=norm(entry-apex);u2=norm(exit-apex)
  span1=(enter-apex)@u1;span2=(leave-apex)@u2
  # Keep full projected 62.5mm pupil plus an explicit margin around all chief fields.
  L1=max(float(span1.max())+90,float(np.linalg.norm(entry-apex))+90);L2=max(float(span2.max())+90,float(np.linalg.norm(exit-apex))+90)
  E=240.;vertices=np.array([apex+v+e*axis for v in [np.zeros(3),L1*u1,L2*u2] for e in [-E/2,E/2]])
  if min(span1.min(),span2.min())<80:bad+=1
  eq=ConvexHull(vertices).equations;bodies.append({'prism':k+1,'vertices':vertices,'equations':eq,'entry':entry,'exit':exit,'normals':[n1,n2],'L':[L1,L2],'edge':E,'inside_length':lengths[k]})
  for name,pos,no,mat,u,L in [('entry',entry,n1,'SUPRASIL_1_2A',u1,L1),('exit',exit,n2,'',u2,L2)]:
   R=axes(no,axis);center=R.T@(apex+L/2*u-pos);poses.append({'name':f'P{k+1}_{name}','P':pos,'R':R,'material':mat,'aperture':{'type':'rect','half':[E/2,L/2],'dx':float(center[0]),'dy':float(center[1])}})
  points += [enter.copy(),leave.copy()];a=leave;d=do;P=exit;ref=out
 collisions=0;by=[]
 for body in bodies:
  eq=body['equations'];num=body['prism']
  for label,aa,bb in segments:
   if label==f'P{num}_inside':continue
   hits=volume_intersections(eq,aa,bb);collisions+=int(hits.sum())
   if hits.any():by.append([f'P{num}_body',label,int(hits.sum())])
  up=DATA['upstream']
  for k in range(up.shape[1]-1):
   hits=volume_intersections(eq,up[:,k,:],up[:,k+1,:]);collisions+=int(hits.sum())
   if hits.any():by.append([f'P{num}_body',f'upstream{k}',int(hits.sum())])
 # Camera real f350 offaxis200, enough forward distance to place final plane after P3.
 Rc=np.column_stack((DATA['ex'],DATA['ey'],DATA['ref']));f=350.;off=200.;dist=700.;chief=P+dist*ref;sag=-off*off/(4*f);parent=chief-off*DATA['ex']-sag*DATA['ref'];focus=parent-f*DATA['ref']
 poses += [{'name':'Camera_OAP','P':parent,'R':Rc,'material':'MIRROR','radius':-700,'conic':-1,'aperture':{'type':'circle','radius':260,'dx':off}},
           {'name':'Fixed_8192_detector','P':focus+Rc@np.array([10.7253877,18.2277041,0]),'R':Rc,'material':'','radius':None,'conic':0,'aperture':{'type':'rect','half':[36.864,36.864]}}]
 return {'bodies':bodies,'poses':poses,'segments':segments,'forward':np.array(forward),'bad':bad,'collisions':collisions,'collision_summary':by,'points':points,'last_dir':d}
def objective(x):
 try:q=layout(x)
 except Exception:return 1e10
 negative=np.minimum(q['forward']-5,0);bad=q['bad'];collision=q['collisions'];sizes=sum(sum(p['L']) for p in q['bodies'])
 return 1e5*collision+1e6*bad+1e3*np.sum(negative*negative)+.001*sum(x)+.0001*sizes
