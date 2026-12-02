"""Joint conic TMA optimization from a documented local Zemax three-mirror seed."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v27')))
import optimize_three_mirror_camera as old
O,D,G,T,M=old.O,old.D,old.G,old.T,old.M
SOURCE=Path(r'D:\Users\wuxianzhi\Documents\Zemax\Samples\Short course\Advanced Optical System Design Using OpticStudio\sc_TMA_Spherical_Rectangular_Apertures.zmx')
def prescription(x):
 cs=x[:3];ks=x[3:6];L=x[6:9];angles=x[9:12];P1=np.array([x[12],x[13],0.]);poses=[];chief=np.array([0.,0.,1.]);point=P1
 for i,(c,k,ang) in enumerate(zip(cs,ks,angles)):
  R=Rotation.from_euler('x',ang).as_matrix();poses.append((point.copy(),R,c,k));n=R[:,2];chief=chief-2*(chief@n)*n
  if i<2:point+=L[i]*chief
 det=point+L[2]*chief;normal=-chief;Rdet=old.norm(np.cross([1.,0.,0.],normal));Rdet=np.column_stack(([1.,0.,0.],-Rdet,normal));Rdet=Rdet@Rotation.from_euler('xy',x[14:16]).as_matrix()
 return poses,det,Rdet
def trace(x):
 poses,det,Rdet=prescription(x);a=O.copy();v=D.copy();good=np.ones(len(O),bool);points=[];times=[]
 for P,R,c,k in poses:
  pl,vl,t,g=old.intersect_conic((a-P)@R,v@R,np.zeros(3),c,k);a=pl@R.T+P;v=vl@R.T;good &=g;points.append(a.copy());times.append(t)
 t=((det-a)@Rdet[:,2])/(v@Rdet[:,2]);good &=t>1e-6;hit=a+t[:,None]*v;xy=(hit-det)@Rdet[:,:2];times.append(t)
 return xy,good,points,np.array(times)
def metrics(x):
 xy,g,p,t=trace(x);centers=old.centroids(xy);rr=np.linalg.norm(xy-centers[G],axis=1);rms=np.sqrt(np.bincount(G,weights=rr*rr)/old.COUNTS)
 return {'valid_fraction':float(g.mean()),'worst_rms_mm':float(rms.max()),'rms_radius_mm':rms.tolist(),'centroids_mm':centers.tolist(),'span_mm':np.ptp(centers,axis=0).tolist(),'min_forward_mm':float(t.min())}
def residual(x):
 xy,g,p,t=trace(x);xy=np.clip(np.nan_to_num(xy,nan=1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);means=old.centroids(xy);spot=xy-means[G]
 # Folded native seed flips cross-dispersion parity relative to the original single mirror.
 ideal=(T-T[13])*[1,-1];relative=means-means[13];field=.04*(relative-ideal)
 bad=(~g).astype(float)*100+np.maximum(5-t.min(axis=0),0)*10
 return np.concatenate((spot.ravel(),field.ravel(),bad))
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'folded_tma_search.json').exists():raise FileExistsError('preserve search')
 if hashlib.sha256(SOURCE.read_bytes()).hexdigest()!='6b43fa889bc74991b60418759bb93e776c5e482dfe1f9f16e1cdab78ec9194b4':raise ValueError('vendor seed changed')
 lo=np.array([-.004,-.015,-.012,-100,-100,-100,80,80,80,-.7,-.7,-.7,100,-100,-.5,-.5]);hi=np.array([-.0003,-.0003,-.0003,100,100,100,700,800,900,.7,.7,.7,300,150,.5,.5])
 seed=np.array([-.001,-.00625,-.0025,0,0,0,250,300,383.5603328999,*np.deg2rad([-12,-2,10]),200,0,0,0])
 initial=metrics(seed);rows=[]
 for maxn,weight in [(800,1),(800,2)]:
  sol=least_squares(residual,seed,bounds=(lo,hi),x_scale='jac',max_nfev=maxn,ftol=1e-11,xtol=1e-11,gtol=1e-9)
  row={'x':sol.x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'nfev':sol.nfev,'message':sol.message,'metrics':metrics(sol.x)};rows.append(row);seed=sol.x
  (OUT/'folded_tma_checkpoint.json').write_text(json.dumps({'task_id':old.TASK,'report_id':old.REPORT,'initial':initial,'candidates':rows},indent=2),encoding='utf-8');print(json.dumps({'cost':row['cost'],'nfev':sol.nfev,'metrics':row['metrics']}),flush=True)
 best=min(rows,key=lambda q:q['cost']);poses,det,R=prescription(np.array(best['x']));xy,g,points,t=trace(np.array(best['x']));surfaces=[]
 for i,((P,Ri,c,k),pp) in enumerate(zip(poses,points),1):
  local=(pp-P)@Ri;center=local[:,:2].mean(0);radius=float(np.linalg.norm(local[:,:2]-center,axis=1).max()+12)
  surfaces.append({'name':f'Camera_M{i}','P':P.tolist(),'R':Ri.tolist(),'radius':float(1/c),'conic':float(k),'material':'MIRROR','aperture':{'type':'circle','radius':radius,'dx':float(center[0]),'dy':float(center[1])}})
 surfaces.append({'name':'Fixed_8192_detector','P':det.tolist(),'R':R.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 out={'task_id':old.TASK,'report_id':old.REPORT,'phase':'P1 folded conic TMA geometric seed','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(old.INPUT.read_bytes()).hexdigest(),'vendor_seed':{'path':str(SOURCE),'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'actual_types':'three Standard spherical MIRROR surfaces, no freeform','original_field_deg':[-1,1]},'initial':initial,'candidates':rows,'best':best,'camera_local_surface_poses':surfaces,'limits':['Geometric seed only, not native qualification.','All physical apertures and field/pupil obstruction must be audited before native PSF.','Complete400um/NA/fullband native replay still required.']}
 (OUT/'folded_tma_search.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
if __name__=='__main__':main()
