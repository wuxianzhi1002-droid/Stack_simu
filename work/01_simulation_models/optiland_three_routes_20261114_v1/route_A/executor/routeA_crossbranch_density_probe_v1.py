from pathlib import Path
import json,hashlib,numpy as np,sys
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import route_A_native_v6 as R
d=np.load(HERE/'raw'/'routeA_source_population_fullNA_v1.npz',allow_pickle=False)
scene={'fiber_id':d['fiber_id'],'core_id':d['core_id'],'mirror_id':d['pupil_id'],'source_position_design_mm':d['source_position_design_mm'],'source_direction_design':d['source_direction_design'],'mirror_target_design_mm':d['mirror_target_design_mm'],'mirror_hit_design_mm':d['mirror_hit_design_mm'],'mirror_hit_parent_xyz_mm':d['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':d['mirror_output_direction_design'],'full_NA_direction_q':d['fullNA_direction_q'],'input_weight_full_source':d['source_weight_fullNA'],'weight_after_oap':d['weight_after_entrance'],'weight_after_checked_front_obstructions':d['weight_after_front_obstruction'],'native_mirror_accepted':d['native_entrance_accepted'],'loss_reason':d['loss_reason_before_echelle']}
ctx=R.N.make_context();density=100.;layout=json.loads((HERE/'models'/'routeA_candidate_d100_v9.json').read_text(encoding='utf-8'));ctx['_routeA_grating_pos']=layout['cross_grating_position_design_mm']
cases=[('q0_q1',[(44,591.1813003277078,0),(87,299.16293888888384,1)]),('q2_q1',[(65,405.8411961670904,2),(44,594.1208668851386,1)])]
out={'task_id':R.TASK_ID,'density_lines_mm':density,'scope':'two reviewer-provided q-branch A1 witness pairs, native geometric spot checks at d100; not full-band qualification','pairs':[]}
with threadpool_limits(limits=1):
 for tag,items in cases:
  paths=[]
  for m,wl,q in items:
   name=f'routeA_crossbranch_probe_d100_{tag}_m{m:03d}_q{q:+d}_{wl:.6f}.npz'
   R.run_condition(ctx,scene,m,wl,density,q,layout,True,name);paths.append(HERE/'raw'/name)
  a,b=[np.load(x,allow_pickle=False) for x in paths]
  ia=np.flatnonzero(a['ccd_active']&(a['weight_by_surface'][:,-1]>0));ib=np.flatnonzero(b['ccd_active']&(b['weight_by_surface'][:,-1]>0))
  sh=sorted(set(map(tuple,a['pixel_index'][ia]))&set(map(tuple,b['pixel_index'][ib])))
  x=a['ccd_uv_mm'][ia];y=b['ccd_uv_mm'][ib];dist,ix=cKDTree(y).query(x,k=1);j=int(np.argmin(dist));k=int(ix[j])
  out['pairs'].append({'pair':tag,'branch_order_lambda':[{'q':q,'m':m,'lambda_nm':wl} for m,wl,q in items],'shared_sampled_pixels':len(sh),'sampled_min_positive_point_distance_mm':float(dist[j]) if len(dist) else None,'nearest_fibers':[int(a['fiber_id'][ia[j]]),int(b['fiber_id'][ib[k]])] if len(dist) else None,'nearest_uv_mm':[x[j].tolist(),y[k].tolist()] if len(dist) else None,'nearest_ray_indices':[int(ia[j]),int(ib[k])] if len(dist) else None,'positive_detector_ray_counts':[int(len(ia)),int(len(ib))],'raw_files':[p.name for p in paths],'raw_sha256':[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],'ccd_weight_by_fiber':[ {str(f):float(a['weight_by_surface'][:,-1][(a['fiber_id']==f)&a['ccd_active']].sum()) for f in range(1,6)}, {str(f):float(b['weight_by_surface'][:,-1][(b['fiber_id']==f)&b['ccd_active']].sum()) for f in range(1,6)}]})
out['threshold_mm']=0.027
p=HERE/'results'/'routeA_crossbranch_d100_probes_v1.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False,indent=2))
