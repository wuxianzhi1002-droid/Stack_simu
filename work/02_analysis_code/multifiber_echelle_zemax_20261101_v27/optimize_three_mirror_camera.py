"""Independent three-real-conic camera seed optimization using native entrance rays.

No Gaussian/ideal lens is used. This is a geometric prescription search which
must be replayed with native surfaces and Huygens before any spectral claim.
"""
from pathlib import Path
import json,hashlib,math,csv
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;INPUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v26/native_camera_input_rays.npz'
TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01';REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
def norm(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def intersect_conic(o,d,center,curv,conic):
 q=o-center;K=1+conic
 A=curv*(d[:,0]**2+d[:,1]**2+K*d[:,2]**2);B=2*curv*(q[:,0]*d[:,0]+q[:,1]*d[:,1]+K*q[:,2]*d[:,2])-2*d[:,2];D=curv*(q[:,0]**2+q[:,1]**2+K*q[:,2]**2)-2*q[:,2]
 disc=B*B-4*A*D;sq=np.sqrt(np.maximum(disc,0));q0=-.5*(B+np.where(B>=0,1,-1)*sq)
 with np.errstate(divide='ignore',invalid='ignore'):
  t1=q0/A;t2=D/q0
  linear=-D/B;t1=np.where(np.abs(A)<1e-14,linear,t1)
 t1=np.where(t1>1e-6,t1,np.inf);t2=np.where(t2>1e-6,t2,np.inf);t=np.minimum(t1,t2);valid=(disc>=0)&np.isfinite(t)
 t=np.where(valid,t,1000.);p=o+t[:,None]*d;l=p-center
 normal=norm(np.column_stack((curv*l[:,0],curv*l[:,1],K*curv*l[:,2]-1)))
 return p,norm(d-2*np.sum(d*normal,axis=1)[:,None]*normal),t,valid
def parameters(x):
 c1,c2,c3,k1,k2,k3,d12,fraction,dist,axisx,axisy,tx,ty=x
 z3=-d12*fraction;centers=[np.array([axisx,axisy,0]),np.array([axisx,axisy,-d12]),np.array([axisx,axisy,z3])]
 R=Rotation.from_euler('xy',[tx,ty]).as_matrix();det=np.array([axisx,axisy,z3-dist])
 return centers,[c1,c2,c3],[k1,k2,k3],det,R
def trace(x,o,d):
 centers,curvs,ks,det,R=parameters(x);a=o.copy();v=d.copy();points=[];times=[];valid=np.ones(len(o),bool)
 for p,c,k in zip(centers,curvs,ks):
  a,v,t,good=intersect_conic(a,v,p,c,k);points.append(a.copy());times.append(t);valid &= good
 den=v@R[:,2];t=((det-a)@R[:,2])/den;valid &= t>1e-6;hit=a+t[:,None]*v;xy=(hit-det)@R[:,:2];times.append(t)
 return xy,valid,points,np.array(times)
def samples():
 f=np.load(INPUT);orig=[];dire=[];groups=[];target=[];metas=[];gid=0
 for nm in [200,250,300,350,400,450,500,550,600]:
  a=f[f'w{nm}']
  for j in [1,3,5]:
   mask=(a[:,12]==j)&(a[:,14]>0);q=a[mask];src=q[:,6:8].copy();src[:,1]-=[-1.6,-.8,0,.8,1.6][j-1];rr=np.linalg.norm(src,axis=1);sel=rr<rr.min()+1e-9;q=q[sel]
   orig.extend(q[:,:3]);dire.extend(q[:,3:6]);groups.extend([gid]*len(q));d=norm(q[:,3:6].mean(0));target.append(350*d[:2]/d[2]);metas.append([nm,j]);gid+=1
 return np.array(orig),np.array(dire),np.array(groups),np.array(target),metas
O,D,G,T,M=samples();COUNTS=np.bincount(G);NGR=len(COUNTS)
def centroids(xy):return np.column_stack([np.bincount(G,weights=xy[:,k],minlength=NGR)/COUNTS for k in [0,1]])
def residual(x):
 xy,valid,points,times=trace(x,O,D);xy=np.clip(np.nan_to_num(xy,nan=1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);means=centroids(xy);spot=xy-means[G]
 # Enforce common f~350 image scale/relative field geometry; no collapse-to-one-spot solution.
 ideal=T-T[13];centered=means-means[13]
 field=.3*(centered-ideal)
 bad=(~valid).astype(float)*100+np.maximum(2-times.min(axis=0),0)*10
 return np.concatenate((spot.ravel(),field.ravel(),bad))
LOW=np.array([-.004,-.006,-.008,-20,-20,-20,80,.05,10,30,-120,-.5,-.5])
HIGH=np.array([-.0005,-.0002,.008,20,20,20,400,.95,500,220,120,.5,.5])
def metrics(x):
 xy,valid,points,t=trace(x,O,D);means=centroids(xy);rr=np.linalg.norm(xy-means[G],axis=1);rms=np.sqrt(np.bincount(G,weights=rr*rr)/COUNTS)
 return {'valid_fraction':float(valid.mean()),'rms_radius_mm':rms.tolist(),'worst_rms_mm':float(rms.max()),'centroids_mm':means.tolist(),'span_mm':np.ptp(means,axis=0).tolist(),'minimum_forward_mm':float(t.min()),'field_identity_nm_j':M}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'camera_search.json').exists():raise FileExistsError('preserve search')
 seeds=[[-.002,-1/700,0,-1,-2,0,150,1/3,40,100,0,0,0],[-.0025,-.0025,.0005,-1,-3,-1,130,.3,70,120,20,0,0],[-.0015,-.001,0,-1,-3,0,220,.4,60,100,0,0,0]]
 candidates=[]
 for seed in seeds:
  initial=metrics(np.array(seed));sol=least_squares(residual,seed,bounds=(LOW,HIGH),x_scale='jac',max_nfev=450,ftol=1e-9,xtol=1e-9,gtol=1e-8,verbose=0)
  row={'x':sol.x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'message':sol.message,'nfev':sol.nfev,'initial':initial,'metrics':metrics(sol.x)};candidates.append(row)
  (OUT/'camera_search_checkpoint.json').write_text(json.dumps({'task_id':TASK,'report_id':REPORT,'candidates':candidates},indent=2),encoding='utf-8');print(json.dumps({'candidate':len(candidates),'cost':row['cost'],'nfev':row['nfev'],'worst_rms_mm':row['metrics']['worst_rms_mm'],'valid_fraction':row['metrics']['valid_fraction']}),flush=True)
 best=min(candidates,key=lambda q:q['cost']);x=np.array(best['x']);centers,curvs,ks,det,R=parameters(x);xy,valid,points,t=trace(x,O,D)
 prescription=[]
 for i,(center,curv,k,p) in enumerate(zip(centers,curvs,ks,points),1):
  chiefmean=p.mean(0);radius=float(np.linalg.norm(p[:,:2]-chiefmean[:2],axis=1).max()+50)
  prescription.append({'name':f'Camera_M{i}','parent_vertex_camera_frame_mm':center.tolist(),'rotation_camera_frame':np.eye(3).tolist(),'curvature_per_mm':float(curv),'radius_mm':float(1/curv) if abs(curv)>1e-12 else None,'conic':float(k),'finite_aperture_center_local_xy_mm':(chiefmean[:2]-center[:2]).tolist(),'finite_aperture_radius_mm':radius})
 report={'task_id':TASK,'report_id':REPORT,'phase':'P1 independent three-conic geometric seed','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(INPUT.read_bytes()).hexdigest(),'parameter_names':['c1','c2','c3','K1','K2','K3','d12','z3_fraction','detector_distance','axis_x','axis_y','det_tilt_x_rad','det_tilt_y_rad'],'candidates':candidates,'best':best,'prescription':prescription,'detector_plane_camera_frame':{'origin_mm':det.tolist(),'rotation':R.tolist()},'limits':['Independent geometric search only, native replay/positive finite body checks mandatory.','No full-source Huygens or spectral linewidth claim.','Optimization targets single source point perj1/3/5; full400um/NA input retained for final replay.','No candidate passing conclusion from optimizer.success alone.']}
 (OUT/'camera_search.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
