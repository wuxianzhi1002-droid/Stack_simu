from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import route_A_native_v6 as R
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_scene():
 d=np.load(HERE/'raw'/'routeA_source_population_fullNA_v1.npz',allow_pickle=False)
 return {'fiber_id':d['fiber_id'],'core_id':d['core_id'],'mirror_id':d['pupil_id'],'source_position_design_mm':d['source_position_design_mm'],'source_direction_design':d['source_direction_design'],'mirror_target_design_mm':d['mirror_target_design_mm'],'mirror_hit_design_mm':d['mirror_hit_design_mm'],'mirror_hit_parent_xyz_mm':d['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':d['mirror_output_direction_design'],'full_NA_direction_q':d['fullNA_direction_q'],'input_weight_full_source':d['source_weight_fullNA'],'weight_after_oap':d['weight_after_entrance'],'weight_after_checked_front_obstructions':d['weight_after_front_obstruction'],'native_mirror_accepted':d['native_entrance_accepted'],'loss_reason':d['loss_reason_before_echelle']}
ctx=R.N.make_context();scene=load_scene();out={'task_id':R.TASK_ID,'scope':'one native A1 witness wavelength pair (m44 wl04, m45 wl00), full 4x8 core by 2x24 pupil ray population per fiber, geometric only'}
for density in (25,50,75,100):
 if density in (25,50):
  paths=[HERE/'raw'/f'routeA_formal_v6_d{density}_q+1_m044_wl04.npz',HERE/'raw'/f'routeA_formal_v6_d{density}_q+1_m045_wl00.npz']
 else:
  layout_path=HERE/'models'/f'routeA_candidate_d{density}_v9.json';layout=json.loads(layout_path.read_text(encoding='utf-8'));ctx['_routeA_grating_pos']=layout['cross_grating_position_design_mm']
  paths=[]
  with threadpool_limits(limits=1):
   for m,li in ((44,4),(45,0)):
    temp=np.load(HERE/'raw'/f'routeA_formal_v6_d25_q+1_m{m:03d}_wl{li:02d}.npz',allow_pickle=False);wl=float(temp['wavelength_nm'])
    name=f'routeA_density_probe_v9_d{density}_q+1_m{m:03d}_wl{li:02d}.npz'
    R.run_condition(ctx,scene,m,wl,float(density),1,layout,True,name)
    paths.append(HERE/'raw'/name)
 zs=[np.load(p,allow_pickle=False) for p in paths];a,b=zs
 ia=np.flatnonzero(a['ccd_active']&(a['weight_by_surface'][:,-1]>0));ib=np.flatnonzero(b['ccd_active']&(b['weight_by_surface'][:,-1]>0))
 shared=sorted(set(map(tuple,a['pixel_index'][ia]))&set(map(tuple,b['pixel_index'][ib])))
 xa=a['ccd_uv_mm'][ia];xb=b['ccd_uv_mm'][ib];dist,idx=cKDTree(xb).query(xa,k=1);j=int(np.argmin(dist));k=int(idx[j])
 out[str(density)]={'density_lines_mm':density,'wavelengths_nm':[float(a['wavelength_nm']),float(b['wavelength_nm'])],'orders':[44,45],'nearest_positive_sample_distance_mm':float(dist[j]),'nearest_pair_fibers':[int(a['fiber_id'][ia[j]]),int(b['fiber_id'][ib[k]])],'nearest_pair_uv_mm':[xa[j].tolist(),xb[k].tolist()],'nearest_pair_ray_ids':[int(ia[j]),int(ib[k])],'shared_sampled_pixels':len(shared),'active_point_counts':[len(ia),len(ib)],'ccd_weights_by_fiber':[ {str(f):float(a['weight_by_surface'][:,-1][(a['fiber_id']==f)&a['ccd_active']].sum()) for f in range(1,6)}, {str(f):float(b['weight_by_surface'][:,-1][(b['fiber_id']==f)&b['ccd_active']].sum()) for f in range(1,6)} ],'raw_files':[p.name for p in paths],'raw_sha256':[sha(p) for p in paths]}
out['A1_threshold_mm']=0.027
out['note']='Selected exact counterexample pair only. Shared sampled pixels refute A1 for a candidate; absence in a probe would not certify global full-band envelopes.'
p=HERE/'results'/'routeA_density_alias_probe_v1.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
