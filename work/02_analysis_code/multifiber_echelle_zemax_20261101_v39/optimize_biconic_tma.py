"""Three native-gated Biconic mirrors, fixed finite rectangles and obstruction merit."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from scipy.optimize import least_squares
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v38')))
import biconic_native_gate as bic
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v33')))
import optimize_clear_tma as clear
b=clear.b;SUB=np.arange(0,len(b.O),7)
def trace(x):
 poses,det,Rd=b.prescription(x[:16]);a=b.O.copy();v=b.D.copy();good=np.ones(len(a),bool);points=[];times=[];dirs=[]
 for i,(P,R,cy,ky) in enumerate(poses):
  pl,vl,t,g=bic.intersect((a-P)@R,v@R,x[16+i],cy,x[19+i],ky);a=pl@R.T+P;v=vl@R.T;points.append(a.copy());times.append(t);dirs.append(v.copy());good &=g
 t=((det-a)@Rd[:,2])/(v@Rd[:,2]);good &=t>0;hit=a+t[:,None]*v;times.append(t);xy=(hit-det)@Rd[:,:2]
 return xy,good,points,np.array(times),dirs,hit
def physical(x):
 xy,g,pts,times,dirs,hit=trace(x);poses,det,Rd=b.prescription(x[:16]);verts=[b.O,*pts,hit];aper=[]
 for (P,R,cy,ky),p in zip(poses,pts):
  q=(p-P)@R;lo=q[:,:2].min(0);hi=q[:,:2].max(0);aper.append(((lo+hi)/2,(hi-lo)/2+12))
 pen=[];blocks=[]
 for seg in range(4):
  a,z=verts[seg][SUB],verts[seg+1][SUB];d=b.old.norm(z-a);length=np.linalg.norm(z-a,axis=1)
  for num,(P,R,cy,ky) in enumerate(poses):
   if num in [seg-1,seg]:continue
   pp,vv,t,g0=bic.intersect((a-P)@R,d@R,x[16+num],cy,x[19+num],ky);center,half=aper[num];margin=np.min(half-np.abs(pp[:,:2]-center),axis=1);between=g0&(t>1e-5)&(t<length-1e-5);pen.extend(np.where(between,np.maximum(margin+8,0),0));blocks.append([seg,num,int(np.sum(between&(margin>0)))])
 return np.array(pen),blocks,aper,xy,g,pts,times
calls=0;last=time.time()
def residual(x):
 global calls,last
 calls+=1;pen,blocks,aper,xy,g,pts,t=physical(x);xy=np.clip(np.nan_to_num(xy,nan=1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);means=b.old.centroids(xy);spot=xy-means[b.G];field=.1*((means-means[13])-(b.T-b.T[13]));bad=(~g).astype(float)*100+np.maximum(5-t.min(axis=0),0)*10;r=np.concatenate((spot.ravel(),field.ravel(),bad,pen))
 if time.time()-last>30:
  rr=np.linalg.norm(spot,axis=1);rms=np.sqrt(np.bincount(b.G,weights=rr*rr)/b.old.COUNTS);summary={'task_id':b.old.TASK,'report_id':b.old.REPORT,'x':x.tolist(),'calls':calls,'cost':float(r@r/2),'worst_rms_mm':float(rms.max()),'clearance_penalty_mm':float(pen.max()),'blocks':blocks};OUT.mkdir(parents=True,exist_ok=True);(OUT/'progress.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps({k:summary[k] for k in ['calls','cost','worst_rms_mm','clearance_penalty_mm']}),flush=True);last=time.time()
 return r
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'biconic_search.json').exists():raise FileExistsError('preserve search')
 native=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v38/native_biconic_gate.json').read_text(encoding='utf-8'))
 if not native.get('sag_gate_pass') or not native.get('normal_gate_pass') or native['errors']:raise ValueError('native Biconic gate not passed')
 p=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v33/clear_tma_search.json';seedreport=json.loads(p.read_text(encoding='utf-8'));seed=np.array([*seedreport['best']['x'],*seedreport['best']['x'][:3],*seedreport['best']['x'][3:6]])
 lo=np.array([-.004,-.02,-.012,-100,-100,-100,180,180,150,-.65,-.35,-.1,150,-30,-.5,-.5,-.004,-.02,-.012,-100,-100,-100]);hi=np.array([-.0002,-.0002,-.0002,100,100,100,800,1000,1200,-.25,.15,.6,250,30,.5,.5,-.0002,-.0002,-.0002,100,100,100])
 sol=least_squares(residual,seed,bounds=(lo,hi),x_scale='jac',diff_step=1e-4,max_nfev=700,ftol=1e-10,xtol=1e-10,gtol=1e-9);x=sol.x;pen,blocks,aper,xy,g,pts,t=physical(x);poses,det,Rd=b.prescription(x[:16]);means=b.old.centroids(xy);rr=np.linalg.norm(xy-means[b.G],axis=1);rms=np.sqrt(np.bincount(b.G,weights=rr*rr)/b.old.COUNTS);surfaces=[]
 for i,((P,R,cy,ky),(center,half)) in enumerate(zip(poses,aper)):surfaces.append({'name':f'Camera_M{i+1}','type':'Biconic','P':P.tolist(),'R':R.tolist(),'YRadius':float(1/cy),'YConic':float(ky),'XRadius':float(1/x[16+i]),'XConic':float(x[19+i]),'material':'MIRROR','aperture':{'type':'rect','half':half.tolist(),'dx':float(center[0]),'dy':float(center[1])}})
 shift=(means.max(0)+means.min(0))/2;surfaces.append({'name':'Fixed_8192_detector','type':'Standard','P':(det+Rd[:,:2]@shift).tolist(),'R':Rd.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 report={'task_id':b.old.TASK,'report_id':b.old.REPORT,'phase':'P1 three-native-Biconic fixed camera search','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_rays_sha256':hashlib.sha256(b.old.INPUT.read_bytes()).hexdigest(),'native_gate_sha256':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v38/native_biconic_gate.json').read_bytes()).hexdigest(),'start_x':seed.tolist(),'x':x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'message':sol.message,'nfev':sol.nfev,'calls':calls,'worst_rms_mm':float(rms.max()),'rms_radius_mm':rms.tolist(),'valid_fraction':float(g.mean()),'min_forward_mm':float(t.min()),'blocks':blocks,'max_clearance_penalty_mm':float(pen.max()),'camera_local_surface_poses':surfaces,'limitations':['Native Biconic sag/normal independently verified; this optimizer is still geometric only.','3 physical reflectors and one common plane, no freeform polynomial terms.','Actual native full-source/field/PSF replay mandatory before linewidth qualification.']}
 (OUT/'biconic_search.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({k:report[k] for k in ['cost','success','nfev','calls','worst_rms_mm','valid_fraction','blocks','max_clearance_penalty_mm']}),flush=True)
if __name__=='__main__':main()
