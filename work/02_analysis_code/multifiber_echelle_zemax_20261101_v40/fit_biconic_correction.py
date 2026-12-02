"""Explicit native-sag X-direction correction on a fixed physically clear TMA."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from scipy.optimize import least_squares
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v35')))
import optimize_decentered_tma as pose
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v38')))
import biconic_native_gate as bic
b=pose.b
SEEDPATH=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v36/scaled_tma_search.json';SEED=json.loads(SEEDPATH.read_text(encoding='utf-8'));BASE=np.array(SEED['x']);SUB=np.arange(0,len(b.O),7)
def trace(x):
 poses,det,Rd=b.prescription(BASE);a=b.O.copy();v=b.D.copy();good=np.ones(len(a),bool);points=[];times=[]
 for i,(P,R,cy,ky) in enumerate(poses):
  pl,vl,t,g=bic.intersect((a-P)@R,v@R,x[i],cy,x[3+i],ky);a=pl@R.T+P;v=vl@R.T;good &=g;points.append(a.copy());times.append(t)
 t=((det-a)@Rd[:,2])/(v@Rd[:,2]);hit=a+t[:,None]*v;good &=t>0;times.append(t);return (hit-det)@Rd[:,:2],good,points,np.array(times),hit
def physical(x):
 xy,g,pts,times,hit=trace(x);poses,det,Rd=b.prescription(BASE);verts=[b.O,*pts,hit];ap=[]
 for (P,R,c,k),p in zip(poses,pts):q=(p-P)@R;lo=q[:,:2].min(0);hi=q[:,:2].max(0);ap.append(((lo+hi)/2,(hi-lo)/2+12))
 penalties=[];blocks=[]
 for seg in range(4):
  a,z=verts[seg][SUB],verts[seg+1][SUB];d=b.old.norm(z-a);length=np.linalg.norm(z-a,axis=1)
  for i,(P,R,c,k) in enumerate(poses):
   if i in [seg-1,seg]:continue
   pp,vv,t,valid=bic.intersect((a-P)@R,d@R,x[i],c,x[3+i],k);center,half=ap[i];margin=np.min(half-np.abs(pp[:,:2]-center),axis=1);between=valid&(t>1e-5)&(t<length-1e-5);penalties.extend(np.where(between,np.maximum(margin+8,0),0));blocks.append([seg,i,int(np.sum(between&(margin>0)))])
 return np.array(penalties),blocks,ap,xy,g,pts,times
def residual(x):
 pen,blocks,ap,xy,g,pts,t=physical(x);means=b.old.centroids(xy);spot=xy-means[b.G];field=.1*((means-means[13])-(b.T-b.T[13]));bad=(~g).astype(float)*100+np.maximum(5-t.min(0),0)*10
 return np.concatenate((spot.ravel(),field.ravel(),bad,pen))
STEP=np.array([1e-8]*3+[1e-4]*3)
def jac(x):
 cols=[]
 for i,step in enumerate(STEP):a=x.copy();z=x.copy();a[i]+=step;z[i]-=step;cols.append((residual(a)-residual(z))/(2*step))
 return np.column_stack(cols)
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'biconic_correction.json').exists():raise FileExistsError('preserve search')
 x0=np.array([*BASE[:3],*BASE[3:6]]);J=jac(x0);r0=residual(x0);diagnostic={'jacobian_column_norm':np.linalg.norm(J,axis=0).tolist(),'cost_gradient':(J.T@r0).tolist(),'cost':float(r0@r0/2)}
 (OUT/'derivative_diagnostic.json').write_text(json.dumps(diagnostic,indent=2),encoding='utf-8')
 sol=least_squares(residual,x0,jac=jac,bounds=([-.004,-.02,-.012,-100,-100,-100],[-.0002,-.0002,-.0002,100,100,100]),x_scale=[.001,.003,.003,10,10,10],max_nfev=500,ftol=1e-10,xtol=1e-10,gtol=1e-9);x=sol.x;pen,blocks,ap,xy,g,pts,t=physical(x);means=b.old.centroids(xy);rr=np.linalg.norm(xy-means[b.G],axis=1);rms=np.sqrt(np.bincount(b.G,weights=rr*rr)/b.old.COUNTS);poses,det,Rd=b.prescription(BASE);surfaces=[]
 for i,((P,R,c,k),(center,half)) in enumerate(zip(poses,ap)):surfaces.append({'name':f'Camera_M{i+1}','type':'Biconic','P':P.tolist(),'R':R.tolist(),'YRadius':float(1/c),'YConic':float(k),'XRadius':float(1/x[i]),'XConic':float(x[3+i]),'material':'MIRROR','aperture':{'type':'rect','half':half.tolist(),'dx':float(center[0]),'dy':float(center[1])}})
 shift=(means.max(0)+means.min(0))/2;surfaces.append({'name':'Fixed_8192_detector','type':'Standard','P':(det+Rd[:,:2]@shift).tolist(),'R':Rd.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 out={'task_id':b.old.TASK,'report_id':b.old.REPORT,'phase':'P1 fixed-clear-TMA Biconic correction','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'base_geometry_sha256':hashlib.sha256(SEEDPATH.read_bytes()).hexdigest(),'base_x':BASE.tolist(),'initial_x':x0.tolist(),'x':x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'nfev':sol.nfev,'diagnostic':diagnostic,'worst_rms_mm':float(rms.max()),'rms_radius_mm':rms.tolist(),'valid_fraction':float(g.mean()),'blocks':blocks,'clearance_penalty_mm':float(pen.max()),'min_forward_mm':float(t.min()),'camera_local_surface_poses':surfaces,'limits':['Native-gated exact Biconic geometric seed, not native camera replay/PSF qualification.','All physical rectangles contain working sampled footprints+12mm; no stop tightening.']}
 (OUT/'biconic_correction.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps({k:out[k] for k in ['cost','success','nfev','diagnostic','worst_rms_mm','valid_fraction','blocks','clearance_penalty_mm']}))
if __name__=='__main__':main()
