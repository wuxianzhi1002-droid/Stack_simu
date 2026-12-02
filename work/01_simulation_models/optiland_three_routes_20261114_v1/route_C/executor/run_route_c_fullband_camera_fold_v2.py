from __future__ import annotations
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import csv,hashlib,importlib.util,json,math,sys,time,traceback
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path.cwd().resolve()
spec=importlib.util.spec_from_file_location('route_c_engine_v15',HERE/'route_c_engine_v15.py');E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E)
OUT=HERE/'checkpoints'/'fullband_camera_fold_v2';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def entry_checkpoint_path(m,node):return OUT/f'm{m:03d}_node{node:02d}.json'
def summarize(scene,rec,m,wave,raw,elapsed,engine_sha):
 labels=['input_after_front_mask']+rec['model_surface_names'];fid=scene['fiber_id'];W=rec['weight_by_surface']
 return {'task_id':E.TASK_ID,'candidate_id':'f75_D25_200mm_camera_fold_150mm_square_once','status':'COMPLETE','order':int(m),'wavelength_nm':float(wave),'native_ray_histories':int(len(fid)),'raw_file':raw.relative_to(ROOT).as_posix(),'raw_bytes':int(raw.stat().st_size),'raw_sha256':sha(raw),'engine_sha256':engine_sha,'elapsed_s':float(elapsed),'surface_names':labels,'per_fiber_full_NA_weight':{str(f):float(scene['full_NA_input_weight'][fid==f].sum()) for f in range(1,6)},'per_fiber_OAP_accepted_weight':{str(f):float(scene['weight_after_OAP'][fid==f].sum()) for f in range(1,6)},'per_fiber_pregrating_weight':{str(f):float(scene['weight_after_front_mask'][fid==f].sum()) for f in range(1,6)},'per_fiber_weight_by_surface':{str(f):[float(W[fid==f,j].sum()) for j in range(W.shape[1])] for f in range(1,6)},'per_fiber_inside_CCD_weight':{str(f):float(W[(fid==f)&rec['ccd_inside'],-1].sum()) for f in range(1,6)},'per_fiber_CCD_inside_ray_count':{str(f):int(np.sum((fid==f)&rec['ccd_inside'])) for f in range(1,6)},'first_loss_reasons':{str(k):int(np.sum(rec['loss_reason']==k)) for k in np.unique(rec['loss_reason'])},'early_CCD_intersections':int(rec['early_CCD_intersection'].sum()),'return_prism_intersections':int(rec['return_prism_intersection'].sum()),'return_entrance_OAP_intersections':int(rec['entrance_OAP_return_intersection'].sum())}
def main():
 engine_sha=sha(HERE/'route_c_engine_v15.py');manifest_sha=sha(HERE/'input_manifest_route_c_v1.json')
 ctx=E.context(200.,camera_fold=True);scene=E.build_scene(ctx);scene_path=E.save_scene(ctx,scene,'fullband_camera_fold_150mm_v2')
 config={'task_id':E.TASK_ID,'candidate_id':'f75_D25_200mm_camera_fold_150mm_square_once','candidate':ctx['candidate'],'ray_sampling':{'fibers':5,'full_core_diameter_um':200,'outer_cladding_diameter_um':400,'core_points_per_fiber':32,'pupil_points_per_core':48,'rays_per_condition':7680,'weight_denominator':'full uniform NA disk, no renormalization after any loss'},'wavelength_grid':'17 samples/order at lambda_min + (lambda_max-lambda_min)*j/17, j=0..16; half-open [min,max); preserve assigned FSR clipping','source_manifest_sha256':manifest_sha,'engine_sha256':engine_sha,'scene_raw':scene_path.relative_to(ROOT).as_posix(),'scene_sha256':sha(scene_path),'orders':[44,131],'threads':1}
 (HERE/'models'/'route_c_fullband_candidate_v1.json').write_text(json.dumps(config,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 pairs=[];count=0;start=time.time()
 with threadpool_limits(limits=1):
  for oi,interval in enumerate(ctx['intervals']):
   m=int(interval['m']);lo=float(interval['lo']);hi=float(interval['hi'])
   waves=np.linspace(lo,hi,17,dtype=float); waves[-1]=np.nextafter(hi,lo)
   order_entries=[]
   for node,wave in enumerate(waves):
    ckpath=entry_checkpoint_path(m,node);raw=HERE/'raw'/'fullband_camera_fold_v2'/f'route_c_routec_fullband_camera_fold_v2_m{m:03d}_{wave:.9f}nm_v2.npz'
    if ckpath.is_file() and raw.is_file():
     try:
      prev=json.loads(ckpath.read_text(encoding='utf-8'))
      if prev.get('status')=='COMPLETE' and prev.get('engine_sha256')==engine_sha and prev.get('raw_sha256')==sha(raw) and abs(prev.get('wavelength_nm',-1)-wave)<1e-12:
       order_entries.append(prev);count+=1;continue
     except Exception:pass
    t=time.time();rec=E.trace_condition(ctx,scene,m,float(wave));raw=E.write_condition_raw(scene,rec,m,float(wave),'routec_fullband_camera_fold_v2');item=summarize(scene,rec,m,float(wave),raw,time.time()-t,engine_sha);ckpath.write_text(json.dumps(item,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');order_entries.append(item);count+=1
    print(json.dumps({'event':'fullband_condition_complete','completed':count,'total':88*17,'order_index':oi+1,'node':node,'elapsed_total_s':time.time()-start,**{k:item[k] for k in ('order','wavelength_nm','raw_bytes','raw_sha256','per_fiber_inside_CCD_weight','first_loss_reasons','return_prism_intersections','return_entrance_OAP_intersections')}},ensure_ascii=False),flush=True)
   order_path=OUT/f'm{m:03d}_order.json';order_path.write_text(json.dumps({'task_id':E.TASK_ID,'order':m,'lambda_min_nm':lo,'lambda_max_nm':hi,'half_open':True,'completed_nodes':len(order_entries),'entries':order_entries},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
   pairs.extend(order_entries)
   (OUT/'progress.json').write_text(json.dumps({'task_id':E.TASK_ID,'candidate_id':config['candidate_id'],'engine_sha256':engine_sha,'completed_conditions':count,'total_conditions':88*17,'elapsed_total_s':time.time()-start,'last_completed_order':m,'current_status':'RUNNING' if count<88*17 else 'COMPLETE'},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 summary={'task_id':E.TASK_ID,'candidate_id':config['candidate_id'],'status':'COMPLETE' if count==1496 else 'INCOMPLETE','conditions_complete':count,'expected_conditions':1496,'native_ray_histories':count*7680,'elapsed_s':time.time()-start,'engine_sha256':engine_sha,'input_manifest_sha256':manifest_sha,'checkpoint_dir':OUT.relative_to(ROOT).as_posix(),'raw_dir':(HERE/'raw'/'fullband_camera_fold_v2').relative_to(ROOT).as_posix()}
 (OUT/'run_summary_v1.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2,ensure_ascii=False),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  (HERE/'logs'/'fullband_camera_fold_v2_exception.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
