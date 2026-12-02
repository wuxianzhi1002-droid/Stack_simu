"""Unobscured native-sag TMA with independent secondary/tertiary pose variables."""
from pathlib import Path
import sys,json,hashlib,time
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v33')))
import optimize_clear_tma as clear
b=clear.b;original_prescription=b.prescription
def prescription(x):
 poses,det,R=original_prescription(x[:16]);updated=[]
 for i,(P,Ri,c,k) in enumerate(poses):
  P=P.copy();Ri=Ri.copy()
  if i==1:P+=np.array([x[16],x[17],0]);Ri=Ri@Rotation.from_euler('y',x[20]).as_matrix()
  if i==2:P+=np.array([x[18],x[19],0]);Ri=Ri@Rotation.from_euler('y',x[21]).as_matrix()
  updated.append((P,Ri,c,k))
 return updated,det,R
b.prescription=prescription
calls=0;last=time.time()
def residual(x):
 global calls,last
 calls+=1;r=clear.residual(x)
 if time.time()-last>30:
  OUT.mkdir(parents=True,exist_ok=True);m=b.metrics(x);pen,blocks,*_=clear.physical(x)
  (OUT/'optimization_progress.json').write_text(json.dumps({'task_id':b.old.TASK,'report_id':b.old.REPORT,'function_calls':calls,'x':x.tolist(),'metrics':m,'max_clearance_penalty_mm':float(pen.max()),'block_counts':blocks},indent=2),encoding='utf-8');print(json.dumps({'calls':calls,'cost':float(r@r/2),'worst_rms_mm':m['worst_rms_mm'],'max_clearance_penalty_mm':float(pen.max())}),flush=True);last=time.time()
 return r
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'decentered_tma_search.json').exists():raise FileExistsError('preserve search')
 p=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v33/clear_tma_search.json';seed_report=json.loads(p.read_text(encoding='utf-8'));seed=np.array([*seed_report['best']['x'],0,0,0,0,0,0])
 lo=np.array([-.004,-.02,-.012,-100,-100,-100,180,180,150,-.65,-.35,-.1,150,-30,-.5,-.5,-150,-150,-150,-150,-.35,-.35]);hi=np.array([-.0002,-.0002,-.0002,100,100,100,800,1000,1200,-.25,.15,.6,250,30,.5,.5,150,150,150,150,.35,.35])
 sol=least_squares(residual,seed,bounds=(lo,hi),x_scale='jac',max_nfev=2200,ftol=1e-11,xtol=1e-11,gtol=1e-9)
 x=sol.x;pen,blocks,aper,xy,g,pts,t=clear.physical(x);poses,det,R=b.prescription(x);surfaces=[]
 for i,((P,Ri,c,k),(center,half)) in enumerate(zip(poses,aper),1):surfaces.append({'name':f'Camera_M{i}','P':P.tolist(),'R':Ri.tolist(),'radius':float(1/c),'conic':float(k),'material':'MIRROR','aperture':{'type':'rect','half':half.tolist(),'dx':float(center[0]),'dy':float(center[1])}})
 means=b.old.centroids(xy);shift=(means.max(0)+means.min(0))/2;surfaces.append({'name':'Fixed_8192_detector','P':(det+R[:,:2]@shift).tolist(),'R':R.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 report={'task_id':b.old.TASK,'report_id':b.old.REPORT,'phase':'P1 unobscured3-conic camera shared pose search','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_native_rays_sha256':hashlib.sha256(b.old.INPUT.read_bytes()).hexdigest(),'start_candidate_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'start_x':seed.tolist(),'x':x.tolist(),'cost':float(sol.cost),'optimizer_success':bool(sol.success),'message':sol.message,'nfev':sol.nfev,'function_calls':calls,'metrics':b.metrics(x),'block_counts':blocks,'max_clearance_penalty_mm':float(pen.max()),'camera_local_surface_poses':surfaces,'common_detector_centering_shift_mm':shift.tolist(),'limits':['Shared3 Standard conics, exact native sag branch, rectangle+12mm physical aperture margin.','No full-source native replay/PSF qualification until gate and actual model replay.','Independent M2/M3 poses are fixed for all wave/order/channel; not configuration-dependent motion.']}
 (OUT/'decentered_tma_search.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({k:report[k] for k in ['cost','optimizer_success','nfev','function_calls','metrics','block_counts','max_clearance_penalty_mm']}),flush=True)
if __name__=='__main__':main()
