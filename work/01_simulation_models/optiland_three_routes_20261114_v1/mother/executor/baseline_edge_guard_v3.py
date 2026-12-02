from __future__ import annotations
import csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(HERE))
import build_entrance_native_isolated_v1 as N
import baseline_refinement_native_v2 as R
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ring_factory(eps):
 def ring(nr,na,r):
  # Keep the physical 0.100 mm core edge exact; inset only the 12.500 mm pupil guard.
  radius=r if r<=0.100000001 else r-eps
  return np.asarray([(radius*math.cos(2*math.pi*j/na),radius*math.sin(2*math.pi*j/na)) for j in range(na)],float)
 return ring
def scene_for(ctx,eps):
 old=R.disk;R.disk=ring_factory(eps)
 try:s=R.build_scene(ctx,1,32,1,48)
 finally:R.disk=old
 na=s['input_weight_full_source']>0;oap=np.asarray(s['native_oap_accepted'],bool);front=np.asarray(s['weight_after_front_mask']>0,bool)
 launch=na&oap&front
 s['_guard_na']=na;s['_guard_oap']=oap;s['_guard_front']=front;s['_guard_launch']=launch
 s['_quadrature_weight_pre_zero']=np.asarray(s['input_weight_full_source']).copy()
 s['weight_after_front_mask']=launch.astype(np.float64)
 # Compare native reflected hit to the exact paraboloid target and declared pupil-edge radius.
 local=(ctx['B'].T@(s['mirror_hit_parent_xyz_mm']-ctx['vertex_design']).T).T
 rr=np.hypot(local[:,0],local[:,1]);target=np.hypot(s['mirror_xy_projected_mm'][:,0]-25.,s['mirror_xy_projected_mm'][:,1])
 legal=na
 geom={'epsilon_mm':eps,'total_rays':len(na),'NA_legal_rays':int(na.sum()),'native_OAP_accepts_among_NA_legal':int(np.sum(na&oap)),'NA_legal_OAP_rejects':int(np.sum(na&~oap)),'front_valid_guard_rays':int(launch.sum()),'expected_pupil_radius_mm':float(12.5-eps),'native_hit_radius_max_abs_error_mm':float(np.nanmax(np.abs(rr[legal&oap]-target[legal&oap]))) if np.any(legal&oap) else None,'native_hit_radius_error_p99_mm':float(np.nanpercentile(np.abs(rr[legal&oap]-target[legal&oap]),99)) if np.any(legal&oap) else None,'expected_radius_max_abs_error_mm':float(np.max(np.abs(target-(12.5-eps)))),'aperture_physical_radius_mm':12.5}
 return s,geom
def trace_condition(ctx,s,m,wl,wi,tag):
 rec=R.trace_post(ctx,s,m,wl);fn=HERE/'raw'/f'edge_guard_v3_eps{tag}_m{m:03d}_w{wi}_{wl:.12f}_v1.npz';
 np.savez_compressed(fn,task_id=np.asarray(TASK),order=np.int16(m),wavelength_index=np.int8(wi),wavelength_nm=np.float64(wl),guard_epsilon_mm=np.float64(float(tag.replace('p','.'))),physical_aperture_radius_mm=np.float64(12.5),fiber_id=s['fiber_id'],core_id=s['core_id'],mirror_id=s['mirror_id'],core_uv_mm=s['core_uv_mm'],mirror_xy_projected_mm=s['mirror_xy_projected_mm'],source_position_design_mm=s['source_position_design_mm'],source_direction_design=s['source_direction_design'],mirror_hit_design_mm=s['mirror_hit_design_mm'],mirror_output_direction_design=s['mirror_output_direction_design'],source_NA_legal=s['_guard_na'],native_OAP_accepted=s['_guard_oap'],front_path_valid=s['_guard_front'],trace_indicator_weight=s['_guard_launch'].astype(np.uint8),zero_statistical_guard_weight=np.zeros(len(s['fiber_id'])),quadrature_weight_before_guard_zeroing=s['_quadrature_weight_pre_zero'],position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],trace_weight_by_surface=rec['weight_by_surface'],alive_by_surface=rec['weight_by_surface']>0,ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'],early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],loss_reason=s['loss_reason'])
 return rec,fn
def rows_for(s,rec,m,wl,wi,eps):
 rows=[];fid=s['fiber_id'];W=rec['weight_by_surface']>0
 for f in range(1,6):
  sel=fid==f
  for si,name in enumerate(['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']):
   pts=rec['position_design_mm'][sel&W[:,si],si]
   rows.append({'order':m,'wavelength_index':wi,'lambda_nm':wl,'epsilon_mm':eps,'fiber_id':f,'surface':name,'candidate_boundary_rays':int(sel.sum()),'source_NA_legal':int(np.sum(sel&s['_guard_na'])),'native_OAP_accepted':int(np.sum(sel&s['_guard_na']&s['_guard_oap'])),'launchable_guard_rays':int(np.sum(sel&s['_guard_launch'])),'trace_alive_rays':int(np.sum(sel&W[:,si])),'CCD_inside_rays':int(np.sum(sel&W[:,si]&rec['ccd_inside'])) if si==5 else '', 'statistical_guard_weight_sum':0.0,'position_min_design_xyz_mm':np.nanmin(pts,axis=0).tolist() if len(pts) else None,'position_max_design_xyz_mm':np.nanmax(pts,axis=0).tolist() if len(pts) else None})
 return rows
def main():
 ctx=N.make_context();(HERE/'raw').mkdir(exist_ok=True);(HERE/'results').mkdir(exist_ok=True);(HERE/'checkpoints').mkdir(exist_ok=True)
 conds=[];rows=[];eps=1e-7;s,geom=scene_for(ctx,eps);tag='1e-7';scene_path=HERE/'raw'/f'edge_guard_scene_v3_eps{tag}_core_ring32_pupil_ring48.npz'
 np.savez_compressed(scene_path,task_id=np.asarray(TASK),epsilon_mm=np.float64(eps),physical_aperture_radius_mm=np.float64(12.5),fiber_id=s['fiber_id'],core_id=s['core_id'],mirror_id=s['mirror_id'],core_uv_mm=s['core_uv_mm'],mirror_xy_projected_mm=s['mirror_xy_projected_mm'],source_position_design_mm=s['source_position_design_mm'],source_direction_design=s['source_direction_design'],mirror_hit_design_mm=s['mirror_hit_design_mm'],mirror_output_direction_design=s['mirror_output_direction_design'],source_NA_legal=s['_guard_na'],native_OAP_accepted=s['_guard_oap'],front_path_valid=s['_guard_front'],trace_indicator_weight=s['_guard_launch'].astype(np.uint8),zero_statistical_guard_weight=np.zeros(len(s['fiber_id'])),quadrature_weight_before_guard_zeroing=s['_quadrature_weight_pre_zero'],loss_reason=s['loss_reason'])
 intervals=ctx['intervals']
 with threadpool_limits(limits=1):
  for oi,b in enumerate(intervals,1):
   m=int(b['m']);lo=float(b['lo']);hi=float(b['hi']);waves=[lo,.5*(lo+hi),float(np.nextafter(hi,lo))]
   for wi,wl in enumerate(waves):
    rec,fn=trace_condition(ctx,s,m,wl,wi,tag);cond={'order':m,'wavelength_index':wi,'lambda_nm':wl,'raw_file':fn.name,'sha256':sha(fn)};conds.append(cond);rows.extend(rows_for(s,rec,m,wl,wi,eps))
   if oi%11==0:print(json.dumps({'event':'edge_guard_v2_progress','orders':oi,'total':len(intervals),'conditions':len(conds),'na_legal_oap_rejects':geom['NA_legal_OAP_rejects']}),flush=True)
 # Independent epsilon=1e-6 position sensitivity at UV, middle and red anchors; all ray IDs stay fixed.
 alt_eps=1e-6;alt,altgeom=scene_for(ctx,alt_eps);sens=[]
 for name,m,wl in [('UV_m131_200',131,200.),('middle_m65_400',65,400.),('red_m44_599p9',44,599.9)]:
  rec1,fn1=trace_condition(ctx,s,m,wl,-1,tag);rec2,fn2=trace_condition(ctx,alt,m,wl,-1,'1e-6');common=s['_guard_launch']&alt['_guard_launch'];p1=rec1['position_design_mm'];p2=rec2['position_design_mm'];finite=np.all(np.isfinite(p1)&np.isfinite(p2),axis=2);delta=np.linalg.norm(p1-p2,axis=2);use=common&np.any(finite,axis=1);vals=delta[use[:,None]&finite] if np.any(use) else np.array([]);duv=np.linalg.norm(rec1['ccd_uv_mm']-rec2['ccd_uv_mm'],axis=1);u=common&np.isfinite(duv)
  sens.append({'condition':name,'order':m,'wavelength_nm':wl,'ray_ids_total':len(common),'common_eligible_IDs':int(common.sum()),'eligibility_changed_between_eps':int(np.sum(s['_guard_launch']!=alt['_guard_launch'])),'max_surface_hit_shift_mm':float(vals.max()) if len(vals) else None,'p99_surface_hit_shift_mm':float(np.percentile(vals,99)) if len(vals) else None,'max_CCD_uv_shift_mm':float(duv[u].max()) if np.any(u) else None,'CCD_uv_shift_um':float(duv[u].max()*1000) if np.any(u) else None,'pixel_pitch_um':13.5,'primary_raw':fn1.name,'alternate_raw':fn2.name})
  print(json.dumps({'event':'epsilon_sensitivity','condition':name,'max_CCD_uv_shift_um':sens[-1]['CCD_uv_shift_um'],'common_eligible_IDs':sens[-1]['common_eligible_IDs'],'eligibility_changed':sens[-1]['eligibility_changed_between_eps']}),flush=True)
 rp=HERE/'results'/'edge_guard_per_surface_v3.csv'
 with rp.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for x in rows for k in x)));w.writeheader();w.writerows(rows)
 manifest={'task_id':TASK,'status':'COMPLETE','version':'v3: exact full core-edge radius; epsilon applies only to pupil-edge guard; v1/v2 retained as superseded diagnostics','core_boundary_radius_mm':.1,'core_sampling':'32 exact full-core edge azimuths at radius 0.100000 mm; no epsilon applied to fiber core','physical_OAP_aperture_radius_mm':12.5,'pupil_guard_radius_mm':12.5-eps,'epsilon_mm':eps,'wavelength_nodes':'per order low, midpoint, half-open high','orders':len(intervals),'conditions':len(conds),'rays_per_condition':len(s['fiber_id']),'guard_histories':len(conds)*len(s['fiber_id']),'zero_statistical_weight':True,'trace_indicator_weight_is_non_power':True,'geometry_validation':geom,'alternate_epsilon_check':{'epsilon_mm':alt_eps,'pupil_guard_radius_mm':12.5-alt_eps,'geometry_validation':altgeom,'conditions':sens,'conclusion':'position perturbation is compared against 13.5 um pixel; no acceptance threshold or physical aperture was changed'},'scene_raw_file':scene_path.name,'scene_sha256':sha(scene_path),'conditions_raw':conds,'results_csv':rp.name,'rows':len(rows)}
 cp=HERE/'checkpoints'/'edge_guard_manifest_v4.json';cp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in manifest.items() if k!='conditions_raw'},ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':main()
