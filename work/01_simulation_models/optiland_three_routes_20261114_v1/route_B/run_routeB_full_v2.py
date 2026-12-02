from __future__ import annotations
import argparse,csv,hashlib,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4];TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1';BASE=TASK_ROOT/'mother/executor'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE))
import run_routeB_native_v2 as B
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01_B'
SURFACES=['D1','D2','echelle','prism_entry','prism_exit','camera_OAP','CCD']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lambdas(ctx,m,n=17):
 b=next(x for x in ctx['intervals'] if int(x['m'])==int(m));lo=float(b['lo']);hi=float(b['hi']);w=np.linspace(lo,hi,n,dtype=np.float64);w[-1]=np.nextafter(hi,lo);return w
def write_checkpoint(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def save_condition(ctx,scene,m,li,wl,ch,layout,rec):
 name=f'routeB_{layout}_{ch}_m{m:03d}_wl{li:02d}_v1.npz';raw=HERE/'raw'/name;cp=HERE/'checkpoints'/(name.replace('.npz','.json'))
 frac=float(rec['route_nominal_split_fraction']);w0=rec['route_input_weight_full_NA'];d1=rec['splitter_d1_alive'];d2=rec['splitter_d2_alive'];routew=rec['route_geometry_input_weight']
 d1w=w0*frac*d1.astype(float);d2w=d1w*d2.astype(float) if ch=='RED' else d1w
 np.savez_compressed(raw,task_id=np.asarray(TASK),layout=np.asarray(layout),channel=np.asarray(ch),order=np.int16(m),lambda_index=np.int16(li),wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],input_weight_full_NA=scene['input_weight_full_source'],weight_after_common_OAP=scene['weight_after_oap'],route_input_weight_full_NA=w0,route_nominal_split_fraction=np.float64(frac),weight_after_D1=d1w,weight_after_D2=d2w,splitter_D1_position_global_mm=rec['splitter_d1_position_global_mm'],splitter_D1_alive=d1,splitter_D2_position_global_mm=rec['splitter_d2_position_global_mm'],splitter_D2_alive=d2,branch_global_transform_R=rec['branch_global_transform_R'],branch_global_translation_mm=rec['branch_global_translation_mm'],position_module_design_mm=rec['position_design_mm'],position_global_mm=rec['splitter_path_position_global_mm'],direction_module_design=rec['direction_design'],weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['weight_by_surface']>0,early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],ccd_uv_mm=rec['ccd_uv_mm'],ccd_inside=rec['ccd_inside'])
 d={'task_id':TASK,'status':'COMPLETE','layout':layout,'channel':ch,'order':int(m),'lambda_index':int(li),'wavelength_nm':float(wl),'ray_condition_histories':len(scene['fiber_id']),'nominal_geometry_split_fraction':frac,'source_weight_sum_by_fiber':{str(f):float(w0[scene['fiber_id']==f].sum()) for f in range(1,6)},'D1_alive':int(d1.sum()),'D1_weight_by_fiber':{str(f):float(d1w[(scene['fiber_id']==f)].sum()) for f in range(1,6)},'D2_alive':int(d2.sum()),'D2_weight_by_fiber':{str(f):float(d2w[(scene['fiber_id']==f)].sum()) for f in range(1,6)},'surface_positive_counts':{name:int(np.sum(rec['weight_by_surface'][:,i]>0)) for i,name in enumerate(['branch_input','echelle','prism_entry','prism_exit','camera_OAP','CCD'])},'CCD_inside_positive':int(np.sum(rec['ccd_inside'])),'early_CCD_intersection':int(rec['early_CCD_intersection'].sum()),'return_prism_intersection':int(rec['return_prism_intersection'].sum()),'entrance_OAP_return_intersection':int(rec['entrance_OAP_return_intersection'].sum()),'raw_file':name,'sha256':sha(raw)}
 write_checkpoint(cp,d);return d

def rows_for_condition(scene,rec,m,li,wl,ch,frac,layout='wide'):
 out=[];fid=scene['fiber_id'];w0=rec['route_input_weight_full_NA'];d1=rec['splitter_d1_alive'];d2=rec['splitter_d2_alive'];frac=float(frac);surf=rec['weight_by_surface'];inside=rec['ccd_inside'];dw=w0*frac*d1
 for f in range(1,6):
  sel=fid==f
  by=[float((dw*d2)[sel].sum()) if ch=='RED' else float(dw[sel].sum())]
  for si,name in enumerate(['post_D1_path','echelle','prism_entry','prism_exit','camera_OAP','CCD']):
   x=surf[sel,si].sum();row={'layout':layout,'channel':ch,'order':int(m),'lambda_index':int(li),'lambda_nm':float(wl),'fiber_id':f,'surface':name,'full_source_denominator':1.0,'input_after_f75_OAP':float(rec['route_input_weight_full_NA'][sel].sum()),'nominal_routing_fraction_geometry_only':frac,'weight_at_surface_full_NA':float(x),'positive_rays':int(np.sum(surf[sel,si]>0))}
   if name=='post_D1_path': row['weight_at_surface_full_NA']=float(by[0])
   if name=='CCD': row.update({'positive_inside_CCD':int(np.sum(inside[sel])),'positive_outside_CCD':int(np.sum((surf[sel,si]>0)&~inside[sel]))})
   out.append(row)
 return out

def run(selected_orders=None,layout='wide'):
 ctx,scene=B.make_context_and_scene();orders=[int(x['m']) for x in ctx['intervals']]
 if selected_orders is not None:orders=[m for m in orders if m in set(selected_orders)]
 all_manifest=[];tstart=time.time();log=(HERE/'logs'/f'full_{layout}_v1.jsonl').open('a',encoding='utf-8')
 try:
  with threadpool_limits(limits=1):
   for oi,m in enumerate(orders,1):
    t0=time.time();n0=0;condfiles=[];rows=[];waves=lambdas(ctx,m)
    for li,wl in enumerate(waves):
     fractions=B.route_fractions(float(wl));active=[ch for ch,x in fractions.items() if x>1e-12]
     for ch in active:
      name=f'routeB_{layout}_{ch}_m{m:03d}_wl{li:02d}_v1.npz';raw=HERE/'raw'/name;cp=HERE/'checkpoints'/(name.replace('.npz','.json'))
      if raw.exists() and cp.exists():
       old=json.loads(cp.read_text(encoding='utf-8'))
       if old.get('status')=='COMPLETE' and old.get('sha256')==sha(raw) and old.get('wavelength_nm')==float(wl) and old.get('channel')==ch:
        d=old
       else:
        rec=B.trace_split_route(ctx,scene,float(wl),ch,layout);d=save_condition(ctx,scene,m,li,float(wl),ch,layout,rec);rows.extend(rows_for_condition(scene,rec,m,li,wl,ch,fractions[ch],layout))
      else:
       rec=B.trace_split_route(ctx,scene,float(wl),ch,layout);d=save_condition(ctx,scene,m,li,float(wl),ch,layout,rec);rows.extend(rows_for_condition(scene,rec,m,li,wl,ch,fractions[ch],layout))
      condfiles.append(d);n0+=d['ray_condition_histories'];event={'event':'condition_complete','layout':layout,'order':m,'order_index':oi,'order_total':len(orders),'lambda_index':li,'lambda_nm':float(wl),'channel':ch,'nominal_fraction':fractions[ch],'histories':d['ray_condition_histories'],'raw':d['raw_file'],'elapsed_s':time.time()-t0};log.write(json.dumps(event,separators=(',',':'))+'\n');log.flush();print(json.dumps(event,separators=(',',':')),flush=True)
    order={'task_id':TASK,'status':'COMPLETE','layout':layout,'order':m,'wavelength_count':17,'active_conditions':len(condfiles),'native_ray_condition_histories':n0,'raw_checkpoints':[d['raw_file'] for d in condfiles],'elapsed_s':time.time()-t0};write_checkpoint(HERE/'checkpoints'/f'order_{layout}_m{m:03d}_v1.json',order)
    if rows:
     p=HERE/'results'/f'surface_power_{layout}_m{m:03d}_v1.csv';
     with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
    all_manifest.append(order);print(json.dumps({'event':'order_complete','layout':layout,'order':m,'orders_done':oi,'orders_total':len(orders),'histories':n0,'elapsed_s':time.time()-t0},separators=(',',':')),flush=True)
   status={'task_id':TASK,'status':'ALL_SELECTED_ORDERS_COMPLETE','layout':layout,'orders':orders,'order_count':len(orders),'condition_histories':sum(x['native_ray_condition_histories'] for x in all_manifest),'order_checkpoints':[f'order_{layout}_m{m:03d}_v1.json' for m in orders],'elapsed_s':time.time()-tstart};write_checkpoint(HERE/'checkpoints'/f'full_run_{layout}_v1.json',status);print(json.dumps(status,ensure_ascii=False),flush=True);return status
 finally: log.close()
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--order',type=int,action='append');ap.add_argument('--all-orders',action='store_true');ap.add_argument('--layout',choices=['wide','compact'],default='wide');a=ap.parse_args()
 if a.all_orders or a.order is not None: run(a.order,a.layout)
