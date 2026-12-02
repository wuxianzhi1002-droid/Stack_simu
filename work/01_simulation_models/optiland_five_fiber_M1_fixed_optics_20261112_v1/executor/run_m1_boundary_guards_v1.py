import sys,math,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import run_m1_native_v1 as K
ROOT=K.ROOT;OUT=HERE
angles=np.arange(96)*2*np.pi/96
core_edge=np.column_stack([.1*np.cos(angles),.1*np.sin(angles)])
pupil_edge=np.column_stack([12.5*np.cos(angles),12.5*np.sin(angles)])
def trace(ctx,m,wl,kind):
 P,Dp,mat,F,ints,faces,cam,D=ctx
 if kind=='core_edge':
  core=np.tile(core_edge,(5,1)); centers=np.repeat(np.array([-1.6,-.8,0,.8,1.6]),96); fields=np.column_stack([centers+core[:,0],core[:,1]]); pup=np.array([[0.,0.]])
  fid=np.repeat(np.arange(1,6,dtype=np.int8),96); cid=np.tile(np.arange(96,dtype=np.int16),5); pid=np.full(480,-1,np.int16)
 else:
  core=np.zeros((5,2));centers=np.array([-1.6,-.8,0,.8,1.6]);fields=np.column_stack([centers,np.zeros(5)]);pup=pupil_edge
  fid=np.repeat(np.arange(1,6,dtype=np.int8),96);cid=np.full(480,-1,np.int16);pid=np.tile(np.arange(96,dtype=np.int16),5)
 r=K.CM.make_rays(F,Dp,P,float(wl),pup,fields);r.w[:]=float(wl)/1000.;r.i[:]=1.
 H=np.asarray(F['H']);ps=[];ds=[];ws=[];model=K.make_model(ctx,m,False)
 with __import__('warnings').catch_warnings():
  __import__('warnings').simplefilter('ignore',RuntimeWarning)
  for sf in model.surfaces:
   sf.trace(r);p,d=K.CM.positions_dirs(r);ps.append((H@p.T).T);ds.append(K.unit((H@d.T).T));ws.append(np.asarray(r.i,float).copy())
 return np.stack(ps,axis=1),np.stack(ds,axis=1),np.stack(ws,axis=1),fid,cid,pid
with threadpool_limits(limits=4):
 b,fi,ctx=K.load()
 for oi,row in enumerate(ctx[4]):
  m=int(row['m']);lo=float(row['lo']);hi=float(row['hi']);lams=np.linspace(lo,hi,17);lams[-1]=np.nextafter(hi,lo); P=[];D=[];W=[]
  for li,wl in enumerate(lams):
   node=[]
   for kind in ['core_edge','pupil_edge']: node.append(trace(ctx,m,wl,kind))
   P.append([x[0] for x in node]);D.append([x[1] for x in node]);W.append([x[2] for x in node])
  out=OUT/'raw'/f'M1_m{m:03d}_boundary_guard_v1.npz'
  np.savez_compressed(out,wavelength_nm=lams.astype(np.float64),position_design_mm=np.asarray(P),direction_design=np.asarray(D),trace_intensity=np.asarray(W),power_weight=np.zeros((17,2,480),np.float64),fiber_id=np.stack([trace(ctx,m,lams[0],k)[3] for k in ['core_edge','pupil_edge']]),core_boundary_index=np.stack([trace(ctx,m,lams[0],k)[4] for k in ['core_edge','pupil_edge']]),pupil_boundary_index=np.stack([trace(ctx,m,lams[0],k)[5] for k in ['core_edge','pupil_edge']]),guard_kind=np.array(['core_edge_with_center_pupil','pupil_edge_with_center_core']))
  print(json.dumps({'order':m,'status':'saved','nodes':17,'guard_rays_per_node':960,'out':str(out.relative_to(ROOT))}),flush=True)