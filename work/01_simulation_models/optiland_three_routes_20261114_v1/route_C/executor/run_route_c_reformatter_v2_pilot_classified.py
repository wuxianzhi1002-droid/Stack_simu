from __future__ import annotations
import csv, hashlib, importlib.util, json, math, sys, time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path.cwd().resolve();SPEC=importlib.util.spec_from_file_location('route_c_engine_v7',HERE/'route_c_engine_v9.py');E=importlib.util.module_from_spec(SPEC);sys.modules[SPEC.name]=E;SPEC.loader.exec_module(E)
def write_centerlines(ctx):
 out=HERE/'results';L=120.;n=1001;z=np.linspace(0,L,n);t=z/L;S=10*t**3-15*t**4+6*t**5;ids=np.arange(-2,3,dtype=float);ia=E.INPUT_ARRAY_AXIS;oa=E.ROW_AXIS;A=ids[:,None]*.8*ia;B=ids[:,None]*.45*oa;local=A[:,None,:]+S[None,:,None]*(B-A)[:,None,:]
 world=ctx['source_center'][None,None,:]+local[:,:,0,None]*ctx['source_ex'][None,None,:]+local[:,:,1,None]*ctx['source_ey'][None,None,:]+(z[None,:,None]-L)*ctx['source_normal'][None,None,:]
 np.savez_compressed(out/'reformatter_centerlines_v2.npz',fiber_id=np.arange(1,6),local_centerline_uvz_mm=np.concatenate([local,np.broadcast_to((z-L)[None,:,None],(5,n,1))],axis=2),centerline_design_xyz_mm=world,input_port_centers_uv_mm=A,output_port_centers_uv_mm=B,core_diameter_mm=np.float64(.2),cladding_outer_diameter_mm=np.float64(.4),array_rotation_deg=np.float64(math.degrees(math.atan2(oa[1],oa[0])-math.atan2(ia[1],ia[0]))),routing_length_mm=np.float64(L))
 p=out/'reformatter_centerlines_v2.csv'
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['fiber_id','z_from_input_mm','local_u_mm','local_v_mm','design_x_mm','design_y_mm','design_z_mm','outer_diameter_mm','input_pitch_mm','output_pitch_mm','array_rotation_deg'])
  ang=math.degrees(math.atan2(oa[1],oa[0])-math.atan2(ia[1],ia[0]))
  for i in range(5):
   for k in range(n):w.writerow([i+1,z[k],local[i,k,0],local[i,k,1],*world[i,k],.4,.8,.45,ang])
 return p

def main():
 ctx=E.context();scene=E.build_scene(ctx);scene_path=E.save_scene(ctx,scene,'intact_fiber_reformatter_pitch045_v2');center=write_centerlines(ctx);rows=[];checks=[];m44=next(x for x in ctx['intervals'] if x['m']==44);w3=float(np.nextafter(m44['hi'],m44['lo']))
 with threadpool_limits(limits=1):
  for no,(m,w) in enumerate([(131,200.0),(65,400.0),(44,w3)],1):
   t0=time.time();rec=E.trace_condition(ctx,scene,m,w);raw=E.write_condition_raw(scene,rec,m,w,'routec_reformatter_v2_classified_pilot');metrics=E.condition_metrics(scene,rec,m,w);rows.extend(metrics)
   k={'task_id':E.TASK_ID,'candidate_id':'intact_fiber_reformatter_pitch045_v2','status':'PILOT_COMPLETE','condition_index':no,'order':m,'wavelength_nm':w,'ray_count':len(scene['fiber_id']),'raw_path':raw.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'elapsed_s':time.time()-t0,'per_fiber_full_NA_input_weight':{str(f):float(scene['full_NA_input_weight'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_front_weight':{str(f):float(scene['weight_after_front_mask'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_CCD_weight':{str(f):float(rec['weight_by_surface'][scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'surface_positive_ray_counts':[int(np.sum(rec['weight_by_surface'][:,j]>0)) for j in range(6)],'first_loss_reason_counts':{str(k):int(np.sum(rec['loss_reason']==k)) for k in np.unique(rec['loss_reason'])},'early_CCD':int(rec['early_CCD_intersection'].sum()),'return_prism':int(rec['return_prism_intersection'].sum()),'return_OAP':int(rec['entrance_OAP_return_intersection'].sum())}
   (HERE/'checkpoints'/f'route_c_reformatter_v2_classified_pilot_{no:02d}.json').write_text(json.dumps(k,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');checks.append(k);print(json.dumps(k,ensure_ascii=False),flush=True)
 with (HERE/'results'/'pilot_per_surface_power_reformatter_v2_classified.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps({'task_id':E.TASK_ID,'scene_path':scene_path.relative_to(ROOT).as_posix(),'scene_sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),'centerline_path':center.relative_to(ROOT).as_posix(),'centerline_sha256':hashlib.sha256(center.read_bytes()).hexdigest(),'ray_histories':len(scene['fiber_id'])*len(checks),'conditions':len(checks)},indent=2),flush=True)
if __name__=='__main__':main()
