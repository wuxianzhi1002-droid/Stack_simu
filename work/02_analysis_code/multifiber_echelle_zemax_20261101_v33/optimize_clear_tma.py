"""Native-sag folded TMA optimization with physical first-obstruction residuals."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.optimize import least_squares
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v30')))
import optimize_native_branch_tma as helper
b=helper.base
SUB=np.arange(0,len(b.O),7)
def physical(x,return_all=False):
 xy,g,points,times=b.trace(x);poses,det,Rdet=b.prescription(x);verts=[b.O,*points];apertures=[]
 # Actual finite rectangular mirrors, sized to all optimization rays plus12mm margin.
 for (P,R,c,k),pp in zip(poses,points):
  pl=(pp-P)@R;lo=pl[:,:2].min(0);hi=pl[:,:2].max(0);apertures.append(((lo+hi)/2,(hi-lo)/2+12))
 prev=points[-2];incoming=b.old.norm(points[-1]-prev);P,R,c,k=poses[-1];local=(points[-1]-P)@R;n=b.old.norm(np.column_stack((c*local[:,0],c*local[:,1],(1+k)*c*local[:,2]-1)))@R.T;out=incoming-2*np.sum(incoming*n,axis=1)[:,None]*n;verts.append(points[-1]+times[-1,:,None]*out)
 penalties=[];blocked=[]
 for seg in range(4):
  start,end=verts[seg][SUB],verts[seg+1][SUB];dire=b.old.norm(end-start);length=np.linalg.norm(end-start,axis=1)
  for num,(P,R,c,k) in enumerate(poses):
   if num in [seg-1,seg]:continue
   pl,dl,t,valid=helper.intersect((start-P)@R,dire@R,np.zeros(3),c,k);center,half=apertures[num];inside=half-np.abs(pl[:,:2]-center);margin=np.min(inside,axis=1);between=valid&(t>1e-5)&(t<length-1e-5)
   pen=np.where(between,np.maximum(margin+8,0),0);penalties.extend(pen);blocked.append((seg,num,int(np.sum(between&(margin>0)))))
 return np.array(penalties),blocked,apertures,xy,g,points,times
def residual(x):
 pen,blocked,aper,xy,g,points,t=physical(x);xy=np.clip(np.nan_to_num(xy,nan=1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);means=b.old.centroids(xy);spot=xy-means[b.G];field=.1*((means-means[13])-(b.T-b.T[13]));bad=(~g).astype(float)*100+np.maximum(5-t.min(axis=0),0)*10
 return np.concatenate((spot.ravel(),field.ravel(),bad,pen))
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'clear_tma_search.json').exists():raise FileExistsError('preserve search')
 lo=np.array([-.004,-.02,-.012,-100,-100,-100,180,180,150,-.65,-.35,-.1,150,-30,-.5,-.5]);hi=np.array([-.0002,-.0002,-.0002,100,100,100,800,1000,1200,-.25,.15,.6,250,30,.5,.5])
 seeds=[[-.001,-.00625,-.0025,0,0,0,300,400,450,*np.deg2rad([-20,-5,15]),200,0,0,0],[-.001,-.004,-.0025,-1,-2,-1,400,500,600,*np.deg2rad([-25,-8,17]),200,0,0,0]]
 rows=[]
 for seed in seeds:
  sol=least_squares(residual,seed,bounds=(lo,hi),x_scale='jac',max_nfev=1200,ftol=1e-10,xtol=1e-10,gtol=1e-9);pen,blocks,aper,xy,g,pts,t=physical(sol.x);row={'x':sol.x.tolist(),'cost':float(sol.cost),'success':bool(sol.success),'message':sol.message,'nfev':sol.nfev,'metrics':b.metrics(sol.x),'block_counts':blocks,'max_clearance_penalty_mm':float(pen.max())}
  rows.append(row);(OUT/'clear_tma_checkpoint.json').write_text(json.dumps({'task_id':b.old.TASK,'report_id':b.old.REPORT,'candidates':rows},indent=2),encoding='utf-8');print(json.dumps({'cost':row['cost'],'nfev':sol.nfev,'worst_rms_mm':row['metrics']['worst_rms_mm'],'max_clearance_penalty_mm':row['max_clearance_penalty_mm'],'blocks':blocks}),flush=True)
 best=min(rows,key=lambda q:q['cost']);x=np.array(best['x']);poses,det,Rdet=b.prescription(x);pen,blocks,aper,xy,g,pts,t=physical(x);surfaces=[]
 for i,((P,R,c,k),(center,half)) in enumerate(zip(poses,aper),1):surfaces.append({'name':f'Camera_M{i}','P':P.tolist(),'R':R.tolist(),'radius':float(1/c),'conic':float(k),'material':'MIRROR','aperture':{'type':'rect','half':half.tolist(),'dx':float(center[0]),'dy':float(center[1])}})
 means=b.old.centroids(xy);shift=(means.max(0)+means.min(0))/2;surfaces.append({'name':'Fixed_8192_detector','P':(det+Rdet[:,:2]@shift).tolist(),'R':Rdet.tolist(),'radius':None,'conic':0,'material':'','aperture':{'type':'rect','half':[36.864,36.864]}})
 report={'task_id':b.old.TASK,'report_id':b.old.REPORT,'phase':'P1 clear fixed3-conic camera search','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(b.old.INPUT.read_bytes()).hexdigest(),'candidates':rows,'best':best,'camera_local_surface_poses':surfaces,'common_detector_centering_shift_mm':shift.tolist(),'limits':['Native sag branch and sampled first-obstruction residual enforced.','Full pupil/field aperture/obstruction audit plus native replay still required.','Not Huygens/LSF/0.020nm qualification.']}
 (OUT/'clear_tma_search.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
