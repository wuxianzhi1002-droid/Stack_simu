from __future__ import annotations
import argparse,csv,hashlib,json,pathlib,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import build_entrance_native_isolated_v1 as N
import baseline_coarse_native_v1 as C
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01'
SURFACES=['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def lambda_grid(ctx,m,n=17):
 b=next(x for x in ctx['intervals'] if int(x['m'])==int(m));lo=float(b['lo']);hi=float(b['hi']);w=np.linspace(lo,hi,n,dtype=np.float64);w[-1]=np.nextafter(hi,lo);return w
def ensure_scene(ctx):
 p=HERE/'checkpoints'/'baseline_source_scene_32core_48mirror_v1.json';raw=HERE/'raw'/'baseline_source_scene_32core_48mirror_v1.npz'
 if p.exists() and raw.exists():
  d=json.loads(p.read_text(encoding='utf-8'))
  if d.get('sha256')==sha(raw): return np.load(raw,allow_pickle=False)
 scene=C.make_scene(ctx,4,8,2,24);C.save_scene(ctx,scene,raw.name,4,8,2,24)
 cp={'task_id':TASK,'status':'COMPLETE','ray_count':len(scene['fiber_id']),'core_points_per_fiber':32,'mirror_points_per_core':48,'input_weight_sum_per_fiber':{str(f):float(scene['input_weight_full_source'][scene['fiber_id']==f].sum()) for f in range(1,6)},'oap_accepted_fraction_per_fiber':{str(f):float(scene['weight_after_oap'][scene['fiber_id']==f].sum()) for f in range(1,6)},'after_front_mask_fraction_per_fiber':{str(f):float(scene['weight_after_checked_front_obstructions'][scene['fiber_id']==f].sum()) for f in range(1,6)},'collision_counts':scene['collision_counts'],'raw_file':raw.name,'sha256':sha(raw)}
 p.write_text(json.dumps(cp,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return np.load(raw,allow_pickle=False)
def add_ccd_mapping(ctx,rec):
 D=ctx['detector'];pos=np.asarray(rec['position_design_mm'][:,-1],float);delta=pos-np.asarray(D['center_design_mm'],float);u=delta@N.unit(D['main_axis_design']);v=delta@N.unit(D['cross_axis_design']);uv=np.column_stack([u,v]);pix=float(D['pixel_um'])/1000.;nx,ny=map(int,D['pixels']);finite=np.all(np.isfinite(uv),axis=1);ix=np.full(len(uv),-1,dtype=np.int32);iy=np.full(len(uv),-1,dtype=np.int32);ix[finite]=np.floor(u[finite]/pix+nx/2).astype(np.int32);iy[finite]=np.floor(v[finite]/pix+ny/2).astype(np.int32);alive=np.asarray(rec['weight_by_surface'][:,-1])>0;inside=finite&alive&(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny);rec['ccd_uv_mm']=uv;rec['pixel_index']=np.column_stack([ix,iy]);rec['ccd_inside']=inside;return rec
def trace_one(ctx,scene,m,wl,li):
 rec=add_ccd_mapping(ctx,C.direct_scene_trace(ctx,scene,float(wl),int(m)));raw=HERE/'raw'/f'baseline_m{int(m):03d}_wl{li:02d}_v1.npz';cp=HERE/'checkpoints'/f'baseline_m{int(m):03d}_wl{li:02d}_v1.json'
 np.savez_compressed(raw,task_id=np.asarray(TASK),order=np.int16(m),wavelength_index=np.int16(li),wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],input_weight_full_source=scene['input_weight_full_source'],weight_after_oap=scene['weight_after_oap'],weight_after_front_mask=scene['weight_after_checked_front_obstructions'],front_loss_reason=scene['loss_reason'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['weight_by_surface']>0,early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'])
 d={'task_id':TASK,'order':int(m),'wavelength_index':int(li),'wavelength_nm':float(wl),'status':'COMPLETE','ray_count':len(scene['fiber_id']),'surface_count':int(rec['weight_by_surface'].shape[1]),'raw_file':raw.name,'sha256':sha(raw),'alive_CCD_rays':int(np.sum(rec['weight_by_surface'][:,-1]>0)),'inside_CCD_alive':int(np.sum((rec['weight_by_surface'][:,-1]>0)&rec['ccd_inside'])),'early_CCD_count':int(np.sum(rec['early_CCD_intersection'])),'return_prism_count':int(np.sum(rec['return_prism_intersection'])),'entrance_OAP_return_count':int(np.sum(rec['entrance_OAP_return_intersection']))}
 cp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return rec,d
def load_one(scene,m,wl,li):
 raw=HERE/'raw'/f'baseline_m{int(m):03d}_wl{li:02d}_v1.npz';cp=HERE/'checkpoints'/f'baseline_m{int(m):03d}_wl{li:02d}_v1.json'
 if not raw.exists() or not cp.exists(): return None
 d=json.loads(cp.read_text(encoding='utf-8'))
 if d.get('status')!='COMPLETE' or d.get('sha256')!=sha(raw) or d.get('wavelength_nm')!=float(wl): return None
 a=np.load(raw,allow_pickle=False);return ({k:a[k] for k in a.files},d)
def rows_for(scene,data,m,wl,li):
 rows=[];fid=scene['fiber_id'];weights=data['weight_by_surface'];inside=data['ccd_inside']
 for f in range(1,6):
  sel=fid==f;src=float(data['input_weight_full_source'][sel].sum());front=float(data['weight_after_front_mask'][sel].sum());mirror=float(data['weight_after_oap'][sel].sum())
  for si,name in enumerate(SURFACES):
   w=float(weights[sel,si].sum());positive=(weights[sel,si]>0);row={'order':int(m),'lambda_index':int(li),'lambda_nm':float(wl),'fiber_id':f,'surface':name,'complete_NA_source_denominator':1.0,'native_source_quadrature_weight':src,'entrance_OAP_weight':mirror,'front_path_valid_weight':front,'surface_weight_full_source':w,'conditional_to_mirror':w/mirror if mirror else 0.0,'conditional_to_valid_front':w/front if front else 0.0,'positive_rays':int(positive.sum())}
   if name=='fixed_CCD':row.update({'positive_inside_CCD':int(np.sum(positive&inside[sel])),'positive_outside_CCD':int(np.sum(positive&~inside[sel]))})
   rows.append(row)
 return rows
def pilots(ctx,scene):
 picks=[('uv_m131_200',131,200.0),('middle_m65_400',65,400.0),('red_m44_599p9',44,599.9),('m44_first_588p241733770277',44,588.241733770277)];out=[]
 with threadpool_limits(limits=1):
  for tag,m,w in picks:
   path=HERE/'raw'/f'pilot_{tag}_v1.npz';cp=HERE/'checkpoints'/f'pilot_{tag}_v1.json'
   if path.exists() and cp.exists() and json.loads(cp.read_text(encoding='utf-8')).get('sha256')==sha(path):out.append(json.loads(cp.read_text(encoding='utf-8')));continue
   rec=add_ccd_mapping(ctx,C.direct_scene_trace(ctx,scene,w,m))
   np.savez_compressed(path,task_id=np.asarray(TASK),condition_id=np.asarray(tag),order=np.int16(m),wavelength_nm=np.float64(w),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],input_weight_full_source=scene['input_weight_full_source'],weight_after_oap=scene['weight_after_oap'],weight_after_front_mask=scene['weight_after_checked_front_obstructions'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['weight_by_surface']>0,early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'])
   row={'task_id':TASK,'condition_id':tag,'order':m,'wavelength_nm':w,'status':'COMPLETE','ray_count':len(scene['fiber_id']),'raw_file':path.name,'sha256':sha(path),'alive_CCD':int(np.sum(rec['weight_by_surface'][:,-1]>0)),'inside_CCD':int(np.sum((rec['weight_by_surface'][:,-1]>0)&rec['ccd_inside']))};cp.write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');out.append(row);print(json.dumps(row),flush=True)
 return out
def run_all(ctx,scene):
 order_index=0;orders=[int(x['m']) for x in ctx['intervals']]
 with threadpool_limits(limits=1):
  for m in orders:
   waves=lambda_grid(ctx,m,17);order_rows=[];t0=time.time()
   for li,w in enumerate(waves):
    loaded=load_one(scene,m,w,li)
    if loaded is None:
     rec,d=trace_one(ctx,scene,m,w,li);data={k:v for k,v in rec.items()}
    else:data,d=loaded
    data.setdefault('input_weight_full_source',scene['input_weight_full_source'])
    data.setdefault('weight_after_oap',scene['weight_after_oap'])
    data.setdefault('weight_after_front_mask',scene['weight_after_checked_front_obstructions'])
    order_rows.extend(rows_for(scene,data,m,w,li))
    print(json.dumps({'event':'wavelength_checkpoint','order':m,'order_index':order_index+1,'order_count':88,'lambda_index':li,'lambda_nm':float(w),'status':d['status'],'inside_CCD_alive':d.get('inside_CCD_alive',d.get('inside_CCD',0)),'elapsed_order_s':time.time()-t0},separators=(',',':')),flush=True)
   out=HERE/'checkpoints'/f'baseline_m{m:03d}_order_v1.json';orderinfo={'task_id':TASK,'order':m,'status':'COMPLETE','wavelength_count':len(waves),'wavelength_nm':waves.tolist(),'ray_condition_histories':int(len(waves)*len(scene['fiber_id'])),'per_wavelength_checkpoint_files':[f'baseline_m{m:03d}_wl{i:02d}_v1.json' for i in range(len(waves))],'elapsed_seconds':time.time()-t0};out.write_text(json.dumps(orderinfo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
   csvpath=HERE/'results'/f'baseline_m{m:03d}_surface_power_v1.csv';csvpath.parent.mkdir(exist_ok=True)
   fieldnames=list(dict.fromkeys(k for row in order_rows for k in row))
   with csvpath.open('w',encoding='utf-8-sig',newline='') as f:wri=csv.DictWriter(f,fieldnames=fieldnames,extrasaction='raise');wri.writeheader();wri.writerows(order_rows)
   order_index+=1;print(json.dumps({'event':'order_complete','order':m,'orders_complete':order_index,'native_histories':orderinfo['ray_condition_histories'],'elapsed_s':orderinfo['elapsed_seconds']},separators=(',',':')),flush=True)
 allrows=[]
 for m in orders:
  f=HERE/'results'/f'baseline_m{m:03d}_surface_power_v1.csv'
  if f.exists():
   with f.open(encoding='utf-8-sig',newline='') as h:allrows.extend(list(csv.DictReader(h)))
 if allrows:
  fieldnames=list(dict.fromkeys(k for row in allrows for k in row))
  with (HERE/'results_per_surface_power_17wl_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:wri=csv.DictWriter(f,fieldnames=fieldnames,extrasaction='raise');wri.writeheader();wri.writerows(allrows)
 summary={'task_id':TASK,'orders':orders,'order_count':88,'wavelengths_per_order':17,'rays_per_wavelength':len(scene['fiber_id']),'native_ray_condition_histories':sum(json.loads((HERE/'checkpoints'/f'baseline_m{m:03d}_order_v1.json').read_text(encoding='utf-8'))['ray_condition_histories'] for m in orders if (HERE/'checkpoints'/f'baseline_m{m:03d}_order_v1.json').exists()),'raw_ray_arrays':'One file per order/wavelength, preserving source and every surface hit/direction/weight/mask, including invalid states.','per_surface_rows':len(allrows)}
 (HERE/'results'/'baseline_execution_summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return summary
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--pilots',action='store_true');ap.add_argument('--all-orders',action='store_true');args=ap.parse_args()
 with threadpool_limits(limits=1):ctx=N.make_context();scene=ensure_scene(ctx)
 if args.pilots:pilots(ctx,scene)
 if args.all_orders:print(json.dumps(run_all(ctx,scene),ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':main()