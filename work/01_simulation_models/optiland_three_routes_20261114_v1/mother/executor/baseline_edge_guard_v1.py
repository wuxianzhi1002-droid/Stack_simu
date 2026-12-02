from __future__ import annotations
import csv,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import build_entrance_native_isolated_v1 as N
import baseline_refinement_native_v2 as R
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01'
def edge_ring(nr,na,r):
    return np.asarray([(r*math.cos(2*math.pi*j/na),r*math.sin(2*math.pi*j/na)) for j in range(na)],float)
def main():
    ctx=N.make_context();old=R.disk;R.disk=edge_ring
    scene=R.build_scene(ctx,1,32,1,48);R.disk=old
    candidate=(scene['weight_after_front_mask']>0)&(scene['native_oap_accepted'])
    source_na=(scene['input_weight_full_source']>0)
    # Trace-valid indicator is 1 only for eligible zero-weight boundary samples;
    # all stored statistical guard weights remain exactly zero.
    scene['weight_after_front_mask']=candidate.astype(np.float64)
    (HERE/'raw').mkdir(exist_ok=True);(HERE/'results').mkdir(exist_ok=True)
    scene_path=HERE/'raw'/'edge_guard_scene_core_ring32_pupil_ring48_v1.npz'
    np.savez_compressed(scene_path,task_id=np.asarray(TASK),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],core_uv_mm=scene['core_uv_mm'],mirror_xy_projected_mm=scene['mirror_xy_projected_mm'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],full_NA_input_weight=scene['input_weight_full_source'],zero_weight_guard_statistical_weight=np.zeros(len(candidate)),source_NA_accept=candidate*source_na,native_OAP_accept=scene['native_oap_accepted'],front_path_valid=candidate,loss_reason=scene['loss_reason'])
    rows=[];conditions=[];intervals=ctx['intervals']
    with threadpool_limits(limits=1):
      for oi,entry in enumerate(intervals,1):
        m=int(entry['m']);lo=float(entry['lo']);hi=float(entry['hi']);waves=[lo,0.5*(lo+hi),float(np.nextafter(hi,lo))]
        for wi,wl in enumerate(waves):
          rec=R.trace_post(ctx,scene,m,wl);safe=f'm{m:03d}_w{wi}_{wl:.12f}'.replace('.','p');out=HERE/'raw'/f'edge_guard_{safe}_v1.npz'
          np.savez_compressed(out,task_id=np.asarray(TASK),order=np.int16(m),wavelength_nm=np.float64(wl),wavelength_index=np.int8(wi),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],core_uv_mm=scene['core_uv_mm'],mirror_xy_projected_mm=scene['mirror_xy_projected_mm'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],guard_statistical_weight=np.zeros(len(candidate)),trace_indicator_weight=candidate.astype(np.uint8),position_design_mm=rec['position_design_mm'],direction_design=rec['direction_design'],alive_by_surface=rec['weight_by_surface']>0,ccd_uv_mm=rec['ccd_uv_mm'],pixel_index=rec['pixel_index'],ccd_inside=rec['ccd_inside'],early_CCD_intersection=rec['early_CCD_intersection'],return_prism_intersection=rec['return_prism_intersection'],entrance_OAP_return_intersection=rec['entrance_OAP_return_intersection'],loss_reason=scene['loss_reason'])
          h=hashlib.sha256(out.read_bytes()).hexdigest();conditions.append({'order':m,'wavelength_index':wi,'wavelength_nm':wl,'raw_file':out.name,'sha256':h})
          W=rec['weight_by_surface']>0;inside=rec['ccd_inside'];fid=scene['fiber_id']
          for f in range(1,6):
            sel=fid==f;launch=sel&candidate;validN=int(np.sum(sel&source_na));oapN=int(np.sum(sel&scene['native_oap_accepted']));frontN=int(np.sum(launch));
            for si,label in enumerate(['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD']):
              alive=sel&W[:,si];pts=rec['position_design_mm'][alive,si]
              rows.append({'order':m,'wavelength_index':wi,'lambda_nm':wl,'fiber_id':f,'surface':label,'edge_candidate_rays':int(sel.sum()),'source_NA_accepted_rays':validN,'entrance_OAP_accepted_rays':oapN,'front_path_valid_guard_rays':frontN,'alive_guard_rays':int(alive.sum()),'inside_CCD_guard_rays':int(np.sum(sel&W[:,si]&inside)) if si==5 else '', 'guard_weight_sum':0.0,'sampled_xyz_min_mm':np.nanmin(pts,axis=0).tolist() if len(pts) else None,'sampled_xyz_max_mm':np.nanmax(pts,axis=0).tolist() if len(pts) else None,'first_downstream_zero_count':int(np.sum(sel& (rec['weight_by_surface'][:,si-1]>0) & (rec['weight_by_surface'][:,si]<=0))) if si>0 else ''})
          if (oi%11==0 and wi==2):print(json.dumps({'event':'edge_guard_progress','orders_done':oi,'orders_total':len(intervals),'order':m,'raw_conditions':len(conditions)},separators=(',',':')),flush=True)
    rp=HERE/'results'/'edge_guard_per_surface_v1.csv'
    with rp.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    manifest={'task_id':TASK,'status':'COMPLETE','core_samples_per_fiber':32,'core_sampling':'exact 0.100 mm radius ring, azimuth uniform','pupil_samples_per_core':48,'pupil_sampling':'exact 12.500 mm radius ring, azimuth uniform in parent pupil disk centered x=25 mm','conditions':len(conditions),'orders':len(intervals),'wavelength_nodes_per_order':3,'rays_per_condition':len(candidate),'total_guard_ray_condition_histories':len(conditions)*len(candidate),'zero_statistical_weight':True,'trace_indicator_weight_is_not_power':True,'scene_raw_file':scene_path.name,'scene_sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),'condition_raw':conditions,'results_csv':rp.name,'per_surface_rows':len(rows)}
    mp=HERE/'checkpoints'/'edge_guard_manifest_v1.json';mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ['condition_raw']},ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':main()
