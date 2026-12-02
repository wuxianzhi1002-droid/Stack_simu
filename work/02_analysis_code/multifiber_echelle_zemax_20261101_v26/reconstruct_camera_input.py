"""Recover native camera input rays by reversing the saved physical reflection.

This uses actual native detector positions/directions and the fixed real camera
surface; validation against native camera endpoints is required before reuse.
"""
from pathlib import Path
import json,csv,hashlib
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;OLD=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20';FINITE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v25'
def norm(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def recover(im,cam,det):
 Rc=np.array(cam['R']);Pc=np.array(cam['P']);Rd=np.array(det['R']);o=(im[:,3:6]-Pc)@Rc
 # This native chain has five reflective events. Verify sign with native endpoints below.
 out=-im[:,6:9]@Rd.T@Rc;v=-out;R=cam['radius'];A=np.sum(v[:,:2]**2,axis=1);B=2*np.sum(o[:,:2]*v[:,:2],axis=1)-2*R*v[:,2];D=np.sum(o[:,:2]**2,axis=1)-2*R*o[:,2]
 discr=B*B-4*A*D;roots=np.column_stack(((-B-np.sqrt(np.maximum(discr,0)))/(2*A),(-B+np.sqrt(np.maximum(discr,0)))/(2*A)))
 roots=np.where(roots>0,roots,np.inf);t=roots.min(axis=1);point=o+t[:,None]*v
 normal=norm(np.column_stack((-point[:,0]/R,-point[:,1]/R,np.ones(len(point)))));incoming=out-2*np.sum(out*normal,axis=1)[:,None]*normal
 return point,norm(incoming),t,discr
def main():
 report=json.loads((OLD/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((OLD/'surface_table.json').read_text(encoding='utf-8'));cam=next(q for q in tab if q['name']=='Camera_OAP');det=next(q for q in tab if q['name']=='Fixed_8192_detector');Rc=np.array(cam['R']);Pc=np.array(cam['P']);checks=[]
 for ca in report['cases']:
  if not ca['working_order']:continue
  im=np.array(ca['rays']['Fixed_8192_detector']);point,di,t,disc=recover(im,cam,det);actualcam=(np.array(ca['rays']['Camera_OAP'])[:,3:6]-Pc)@Rc;actualdin=norm((np.array(ca['rays']['Camera_OAP'])[:,3:6]-np.array(ca['rays']['P3_exit'])[:,3:6])@Rc)
  checks.append({'wavelength_nm':ca['wavelength_um']*1000,'point_error_max_mm':float(np.linalg.norm(point-actualcam,axis=1).max()),'incoming_direction_error_max':float(np.linalg.norm(di-actualdin,axis=1).max())})
 if max(q['point_error_max_mm'] for q in checks)>1e-6 or max(q['incoming_direction_error_max'] for q in checks)>1e-7:raise ValueError('reverse native direction/parity reconstruction failed independent native endpoint check')
 OUT.mkdir(parents=True,exist_ok=True);rows=[];inputs={};hashes={}
 for nm in [200,250,300,350,400,450,500,550,600]:
  path=FINITE/f'finite_source_{nm}nm.npz';data=np.load(path);a=data[f'w{nm}_n91'];im=a[:,8:17];p,di,t,disc=recover(im,cam,det);good=(im[:,1]==0)&(im[:,2]==0)&np.isfinite(t)&(disc>=0)
  atplane=p+((-700-p[:,2])/di[:,2])[:,None]*di
  inputs[f'w{nm}']=np.column_stack((atplane,di,a[:,:6],a[:,6:8],good));hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
  for j in range(1,6):
   sel=(a[:,6]==j)&good;orig=a[sel,:3].copy();orig[:,1]-=[-1.6,-.8,0,.8,1.6][j-1];radius=np.linalg.norm(orig[:,:2],axis=1);near=radius<.022;dd=di[sel][near];pp=p[sel][near];center=norm(dd.mean(0));deltas=np.arctan2(np.linalg.norm(np.cross(dd,center),axis=1),dd@center)
   rows.append({'wavelength_nm':nm,'j':j,'native_valid_fraction':float(good[a[:,6]==j].mean()),'nearest_source_point_radius_mm':float(radius.min()),'point_pupil_rays':int(near.sum()),'camera_footprint_full_x_mm':float(np.ptp(p[sel,0])),'camera_footprint_full_y_mm':float(np.ptp(p[sel,1])),'point_pupil_x_mm':float(np.ptp(pp[:,0])),'point_pupil_y_mm':float(np.ptp(pp[:,1])),'incoming_point_direction_rms_rad':float(np.sqrt(np.mean(deltas*deltas))),'incoming_point_direction_max_rad':float(deltas.max()),'incoming_mean_direction_local':json.dumps(center.tolist())})
 np.savez_compressed(OUT/'native_camera_input_rays.npz',**inputs)
 with (OUT/'collimation_and_pupil.csv').open('w',newline='',encoding='utf-8') as f:wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 summary={'task_id':report['task_id'],'report_id':report['report_id'],'phase':'P1 native camera input diagnosis','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'native_endpoint_reconstruction_checks':checks,'input_sha256':hashes,'ray_columns':'camera_input_plane_xyz_mm(z=-700),physical_incoming_lmn,original_source_xyz_mm,original_source_lmn,j,unit_input_weight,valid','camera_source_frame_rotation':cam['R'],'camera_source_frame_origin':cam['P'],'limits':['Reverse geometric ray reconstruction validated against native physical endpoints; not new native PSF.','No incoherent source convolution or PSF inferred from geometric cloud.','Nearest source point used only for collimation diagnostic, full400um retained in arrays.']}
 (OUT/'camera_input_reconstruction.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
