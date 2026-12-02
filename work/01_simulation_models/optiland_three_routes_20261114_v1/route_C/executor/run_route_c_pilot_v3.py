from __future__ import annotations
import csv, hashlib, importlib.util, json, math, sys, time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=Path.cwd().resolve()
ENGINE=HERE/'route_c_engine_v3.py'
spec=importlib.util.spec_from_file_location('route_c_engine_v3',ENGINE);E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E)

def write_reformatter_paths(ctx):
 p=HERE/'results'/'reformatter_centerlines_v1.csv';rows=[]; L=120.; n=121
 theta0=math.radians(-15.); theta1=math.atan2(E.ROW_AXIS[1],E.ROW_AXIS[0])
 for i in range(5):
  c=(-1.6,-.8,0.,.8,1.6)[i]
  for k,z in enumerate(np.linspace(0,L,n)):
   t=z/L; smooth=3*t*t-2*t*t*t; a=theta0+(theta1-theta0)*smooth
   x=c*math.cos(a);y=c*math.sin(a)
   rows.append({'fiber_id':i+1,'z_mm':z,'center_x_mm':x,'center_y_mm':y,'outer_diameter_mm':.4,'fiber_pitch_input_mm':.8,'fiber_pitch_output_mm':E.OUTPUT_FIBER_PITCH_MM,'twist_angle_deg':math.degrees(theta1-theta0)})
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 return p

def main():
 ctx=E.context(); scene=E.build_scene(ctx); scene_path=E.save_scene(ctx,scene,'intact_fiber_pitch045')
 path_csv=write_reformatter_paths(ctx)
 summary={'task_id':E.TASK_ID,'status':'SCENE_COMPLETE','candidate_id':'intact_fiber_reformatter_pitch045','ray_count':int(len(scene['fiber_id'])),'ray_grid':{'fibers':5,'core_nodes_per_fiber':32,'pupil_nodes_per_core':48},'reformatter':{'intact_fibers':5,'input_core_diameter_um':200,'input_outer_diameter_um':400,'output_pitch_mm':E.OUTPUT_FIBER_PITCH_MM,'fiber_twist_deg':math.degrees(E.FIBER_TWIST_RAD),'fiber_path_length_mm':120.,'all_core_and_NA_population_retained':True,'split_channels':0},'per_fiber_full_source_weight_sum':{str(f):float(scene['full_NA_input_weight'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_OAP_weight_sum':{str(f):float(scene['weight_after_OAP'][scene['fiber_id']==f].sum()) for f in range(1,6)},'per_fiber_front_valid_weight_sum':{str(f):float(scene['weight_after_front_mask'][scene['fiber_id']==f].sum()) for f in range(1,6)},'loss_counts':{str(k):int(np.sum(scene['loss_reason']==k)) for k in np.unique(scene['loss_reason'])},'scene_file':str(scene_path.relative_to(ROOT)).replace('\\','/'),'scene_sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),'centerline_file':str(path_csv.relative_to(ROOT)).replace('\\','/'),'centerline_sha256':hashlib.sha256(path_csv.read_bytes()).hexdigest()}
 print(json.dumps({'event':'scene_ready',**summary},ensure_ascii=False),flush=True)
 intervals=ctx['intervals'];m44=next(x for x in intervals if x['m']==44);waves=[(131,200.),(65,400.),(44,float(np.nextafter(m44['hi'],m44['lo'])))]
 rows=[];records=[]
 with threadpool_limits(limits=1):
  for i,(m,w) in enumerate(waves,1):
   t=time.time();rec=E.trace_condition(ctx,scene,m,w);p=E.write_condition_raw(scene,rec,m,w,'intact_pitch045_pilot');metrics=E.condition_metrics(scene,rec,m,w);rows.extend(metrics)
   cp={'task_id':E.TASK_ID,'status':'COMPLETE','candidate_id':'intact_fiber_reformatter_pitch045','condition_index':i,'order':m,'wavelength_nm':w,'ray_count':int(len(scene['fiber_id'])),'raw_file':str(p.relative_to(ROOT)).replace('\\','/'),'raw_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'elapsed_s':time.time()-t,'per_fiber_CCD_full_source_fraction':{str(f):float(rec['weight_by_surface'][scene['fiber_id']==f,-1].sum()) for f in range(1,6)},'per_fiber_inside_CCD_fraction':{str(f):float(scene['weight_after_front_mask'][(scene['fiber_id']==f)&rec['ccd_inside']].sum()) for f in range(1,6)},'surface_live_counts':[int(x) for x in np.sum(rec['alive_by_surface'],axis=0)],'early_CCD_count':int(np.sum(rec['early_CCD_intersection'])),'return_prism_count':int(np.sum(rec['return_prism_intersection'])),'return_entrance_OAP_count':int(np.sum(rec['entrance_OAP_return_intersection']))}
   out=HERE/'checkpoints'/f'route_c_intact_pitch045_pilot_{i:02d}_v1.json';out.write_text(json.dumps(cp,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');records.append(cp);print(json.dumps({'event':'pilot_complete',**cp},ensure_ascii=False),flush=True)
 with (HERE/'results'/'pilot_per_surface_power_intact_pitch045_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 config=ctx['candidate'];config['ray_sampling']={'core_radial':4,'core_azimuthal':8,'pupil_radial':4,'pupil_azimuthal':12,'ray_conditions_per_wavelength':int(len(scene['fiber_id'])),'weight_denominator':'full uniform NA disk and complete 200um core; no renormalization after loss'};config['channel_geometry']=E.slice_geometry();config['pilot_results']=records
 p=HERE/'models'/'route_c_intact_fiber_reformatter_pitch045_v1.json';p.write_text(json.dumps(config,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'event':'pilot_stage_complete','native_histories':int(len(scene['fiber_id'])*(len(waves)+1)),'conditions':len(waves)},ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__': main()
