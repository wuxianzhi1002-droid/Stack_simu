from pathlib import Path
p=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/routeA_alias_validation_v1.py')
source=r'''from __future__ import annotations
import os,sys,json,hashlib,time
from pathlib import Path
import numpy as np
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
TASK=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'
sys.path.insert(0,str(HERE))
import route_A_native_v6 as R
from threadpoolctl import threadpool_limits

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False,default=lambda y:y.tolist() if isinstance(y,np.ndarray) else y.item() if isinstance(y,np.generic) else str(y))+'\n',encoding='utf-8')
def main():
 ctx=R.N.make_context(); scene_path=HERE/'raw'/'routeA_source_population_fullNA_v1.npz'
 if not scene_path.exists():
  with threadpool_limits(limits=1): scene=R.C.make_scene(ctx,4,8,2,24)
  np.savez_compressed(scene_path,task_id=np.asarray(R.TASK_ID),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_target_design_mm=scene['mirror_target_design_mm'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_hit_parent_xyz_mm=scene['mirror_hit_parent_xyz_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],fullNA_direction_q=scene['full_NA_direction_q'],source_weight_fullNA=scene['input_weight_full_source'],weight_after_entrance=scene['weight_after_oap'],weight_after_front_obstruction=scene['weight_after_checked_front_obstructions'],native_entrance_accepted=scene['native_mirror_accepted'],loss_reason_before_echelle=scene['loss_reason'])
  print(json.dumps({'event':'source_population_saved','histories':len(scene['fiber_id']),'sha256':sha(scene_path)},separators=(',',':')),flush=True)
 else:
  d=np.load(scene_path,allow_pickle=False); scene={'fiber_id':d['fiber_id'],'core_id':d['core_id'],'mirror_id':d['pupil_id'],'source_position_design_mm':d['source_position_design_mm'],'source_direction_design':d['source_direction_design'],'mirror_target_design_mm':d['mirror_target_design_mm'],'mirror_hit_design_mm':d['mirror_hit_design_mm'],'mirror_hit_parent_xyz_mm':d['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':d['mirror_output_direction_design'],'full_NA_direction_q':d['fullNA_direction_q'],'input_weight_full_source':d['source_weight_fullNA'],'weight_after_oap':d['weight_after_entrance'],'weight_after_checked_front_obstructions':d['weight_after_front_obstruction'],'native_mirror_accepted':d['native_entrance_accepted'],'loss_reason':d['loss_reason_before_echelle']}
 # Bind the sidecar to actual full branch ID/weight arrays before reusing it.
 ref=np.load(HERE/'raw'/'routeA_formal_v6_d25_q+1_m065_wl08.npz',allow_pickle=False)
 for a,b in [('fiber_id','fiber_id'),('core_id','core_id'),('pupil_id','mirror_id'),('source_weight_fullNA','input_weight_full_source'),('weight_after_entrance','weight_after_oap'),('weight_after_front_obstruction','weight_after_checked_front_obstructions')]:
  if not np.array_equal(ref[a],scene[b]):raise RuntimeError('source population does not match formal branch: '+a)
 layout=json.loads((HERE/'models'/'routeA_candidate_d25_v6.json').read_text(encoding='utf-8'))
 by={int(x['m']):x for x in ctx['intervals']}; out=[]
 with threadpool_limits(limits=1):
  for ml in range(44,66):
   ms=2*ml; short=by[ms]; long=by[ml]
   qlo=max(ms*float(short['lo']),ml*float(long['lo'])); qhi=min(ms*float(short['hi']),ml*float(long['hi']))
   if qhi<=qlo:raise RuntimeError(f'no alias interval m={ms}/{ml}')
   qmid=.5*(qlo+qhi); ls=qmid/ms; ll=qmid/ml
   pair={'short_order':ms,'long_order':ml,'short_wavelength_nm':ls,'long_wavelength_nm':ll,'echelle_product_nm':qmid,'cross_orders':[2,1],'raw_files':[]}
   records=[]
   for m,wl,cq,label in [(ms,ls,2,'short_q2'),(ml,ll,1,'long_q1')]:
    rawname=f'routeA_alias_{label}_m{m:03d}_wl{wl:.9f}.npz'; cp=HERE/'checkpoints'/f'routeA_alias_{label}_m{m:03d}_v1.json'; raw=HERE/'raw'/rawname
    if raw.exists() and cp.exists() and json.loads(cp.read_text(encoding='utf-8')).get('sha256')==sha(raw): rec=json.loads(cp.read_text(encoding='utf-8'))
    else:
     rec=R.run_condition(ctx,scene,m,wl,25.,cq,layout,True,rawname); rec['sha256']=sha(raw); dump(cp,rec)
    records.append(rec);pair['raw_files'].append(rawname)
   ra=np.load(HERE/'raw'/pair['raw_files'][0],allow_pickle=False); rb=np.load(HERE/'raw'/pair['raw_files'][1],allow_pickle=False)
   ia=ra['ccd_active']&(ra['weight_by_surface'][:,-1]>0); ib=rb['ccd_active']&(rb['weight_by_surface'][:,-1]>0)
   pa=np.unique(ra['pixel_index'][ia],axis=0);pb=np.unique(rb['pixel_index'][ib],axis=0);inter=set(map(tuple,pa))&set(map(tuple,pb))
   if ia.any() and ib.any():
    da=ra['position_design_mm'][ia,-1,:]; db=rb['position_design_mm'][ib,-1,:]
    from scipy.spatial import cKDTree
    mind=float(np.min(cKDTree(db).query(da,k=1)[0]))
   else:mind=None
   pair['sampled_q2_q1_shared_pixels']=len(inter);pair['sampled_q2_q1_min_point_distance_mm']=mind
   pair['q2_inside_CCD_full_source_by_fiber']=records[0]['inside_CCD'];pair['q1_inside_CCD_full_source_by_fiber']=records[1]['inside_CCD'];pair['q2_nonpropagating_rays']=records[0]['nonprop_rays'];pair['q1_nonpropagating_rays']=records[1]['nonprop_rays']
   out.append(pair);print(json.dumps({'event':'alias_pair_complete',**pair},separators=(',',':')),flush=True)
 dump(HERE/'results'/'routeA_alias_witness_native_v1.json',out)
 summary={'task_id':R.TASK_ID,'status':'COMPLETE','alias_pairs':len(out),'native_condition_histories':len(out)*2*len(scene['fiber_id']),'source_population_file':scene_path.name,'source_population_sha256':sha(scene_path),'candidate_density_lines_mm':25.0,'candidate_qshort_qlong':[2,1],'pairs_with_shared_sampled_ccd_pixels':sum(x['sampled_q2_q1_shared_pixels']>0 for x in out),'minimum_q2_q1_sampled_distance_mm':min((x['sampled_q2_q1_min_point_distance_mm'] for x in out if x['sampled_q2_q1_min_point_distance_mm'] is not None),default=None)}
 dump(HERE/'results'/'routeA_alias_witness_native_summary_v1.json',summary);print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
'''
p.write_text(source,encoding='utf-8'); print(p,p.stat().st_size)
