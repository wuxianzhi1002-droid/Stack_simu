"""Explicit physical finite-difference steps for clear22-variable TMA optimization."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from scipy.optimize import least_squares
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v35')))
import optimize_decentered_tma as previous
clear=previous.clear;b=previous.b
LO=np.array([-.004,-.02,-.012,-100,-100,-100,180,180,150,-.65,-.35,-.1,150,-30,-.5,-.5,-150,-150,-150,-150,-.35,-.35]);HI=np.array([-.0002,-.0002,-.0002,100,100,100,800,1000,1200,-.25,.15,.6,250,30,.5,.5,150,150,150,150,.35,.35])
STEP=np.array([1e-8]*3+[1e-4]*3+[1e-3]*3+[1e-6]*3+[1e-3]*2+[1e-6]*2+[1e-3]*4+[1e-6]*2)
SCALE=np.array([.001,.003,.003,10,10,10,300,400,400,.3,.2,.3,200,30,.3,.1,50,50,50,50,.1,.1])
calls=0;last=time.time()
def fun(x):
 global calls,last
 calls+=1;r=clear.residual(x)
 if time.time()-last>30:
  pen,blocks,*_=clear.physical(x);summary={'task_id':b.old.TASK,'report_id':b.old.REPORT,'x':x.tolist(),'calls':calls,'cost':float(r@r/2),'metrics':b.metrics(x),'max_clearance_penalty_mm':float(pen.max()),'blocks':blocks};OUT.mkdir(parents=True,exist_ok=True);(OUT/'progress.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps({k:summary[k] for k in ['calls','cost','max_clearance_penalty_mm']}),flush=True);last=time.time()
 return r
def jac(x):
 columns=[]
 for i,step in enumerate(STEP):
  hi=x.copy();lo=x.copy();hi[i]=min(HI[i],x[i]+step);lo[i]=max(LO[i],x[i]-step);columns.append((fun(hi)-fun(lo))/(hi[i]-lo[i]))
 return np.column_stack(columns)
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'scaled_tma_search.json').exists():raise FileExistsError('preserve search')
 p=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v35/decentered_tma_search.json';start=json.loads(p.read_text(encoding='utf-8'));x=np.array(start['x']);sol=least_squares(fun,x,jac=jac,bounds=(LO,HI),x_scale=SCALE,max_nfev=1200,ftol=1e-11,xtol=1e-11,gtol=1e-10)
 x=sol.x;pen,blocks,aper,xy,g,pts,t=clear.physical(x);poses,det,R=b.prescription(x);surfaces=[]
 for i,((P,Ri,c,k),(center,half)) in enumerate(zip(poses,aper),1):surfaces.append({'name':f'Camera_M{i}','P':P.tolist(),'R':Ri.tolist(),'radius':float(1/c),'conic':float(k),'material':'MIRROR','aperture':{'type':'rect','half':half.tolist(),'dx':float(center[0]),'dy':float(center[1])}})
 means=b.old.centroids(xy);shift=(means.max(0)+means.min(0))/2;surfaces.append({'name':'Fixed_8192_detector','P':(det+R[:,:2]@shift).tolist(),'R':R.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 report={'task_id':b.old.TASK,'report_id':b.old.REPORT,'phase':'P1 clear22-variable camera optimization','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'start_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'start_x':start['x'],'x':x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'message':sol.message,'nfev':sol.nfev,'function_calls':calls,'finite_difference_steps':STEP.tolist(),'parameter_scales':SCALE.tolist(),'metrics':b.metrics(x),'blocks':blocks,'max_clearance_penalty_mm':float(pen.max()),'camera_local_surface_poses':surfaces,'limits':['Shared native sag conics, complete rectangular working footprint+12mm, physical first-obstruction margin in objective.','No native/PSF/linewidth qualification from seed metrics.']}
 (OUT/'scaled_tma_search.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({k:report[k] for k in ['cost','success','nfev','function_calls','metrics','blocks','max_clearance_penalty_mm']}),flush=True)
if __name__=='__main__':main()
