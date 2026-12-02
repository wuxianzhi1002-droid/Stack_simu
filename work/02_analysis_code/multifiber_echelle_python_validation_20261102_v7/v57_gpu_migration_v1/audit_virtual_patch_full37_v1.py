from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def canonical_sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')).hexdigest().upper()

def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('artifact_dir',type=Path)
    ap.add_argument('output_json',type=Path)
    a=ap.parse_args()
    d=a.artifact_dir
    cp=json.loads((d/'checkpoint.json').read_text(encoding='utf-8'))
    r=json.loads((d/'response.json').read_text(encoding='utf-8'))
    node_hashes=sorted(r['node_hashes'],key=lambda x:x['node'])
    completed=cp.get('completed_nodes',[])
    canonical=canonical_sha(node_hashes)
    with np.load(d/'response_map_scratch.npz',allow_pickle=False) as z:
        map2=np.asarray(z['weighted_fullcore_pixel_map'],dtype=np.float64)
    meta=r['metadata']
    gx=np.asarray(meta['global_pixel_x_indices'],dtype=np.int64)
    gy=np.asarray(meta['global_pixel_y_indices'],dtype=np.int64)
    active=(gy[:,None]>=0)&(gy[:,None]<8192)&(gx[None,:]>=0)&(gx[None,:]<8192)
    total=float(np.sum(map2,dtype=np.float64))
    active_power=float(np.sum(map2[active],dtype=np.float64))
    off_power=float(np.sum(map2[~active],dtype=np.float64))
    profile=np.load(d/'profile.npz',allow_pickle=False)
    profile_info={k:{'shape':list(profile[k].shape),'finite':bool(np.all(np.isfinite(profile[k])))} for k in profile.files}
    hashes={name:sha(d/name) for name in ['checkpoint.json','response.json','profile.npz','response_map_scratch.npz']}
    residual=abs(active_power+off_power-total)
    nodes_ok=completed==list(range(1,38)) and len(node_hashes)==37 and [x['node'] for x in node_hashes]==list(range(1,38))
    result={
      'status':'INTEGRITY_AUDIT_PASS_PILOT_NOT_ACCEPTANCE' if nodes_ok else 'INTEGRITY_AUDIT_FAIL',
      'inputs':{k:v for k,v in hashes.items()},
      'checkpoint_bindings':{
        'status':cp.get('status'),'completed_nodes':len(completed),'ordered_1_to_37':completed==list(range(1,38)),
        'checkpoint_run_sha_matches_response':cp.get('run_sha256')==r.get('run_sha256'),
        'response_sha_matches':cp.get('response_sha256')==hashes['response.json'],
        'profile_sha_matches':cp.get('profile_npz_sha256')==hashes['profile.npz'],
        'map_sha_matches':cp.get('response_map_scratch_sha256')==hashes['response_map_scratch.npz'],
        'node_hash_set_response':r.get('node_hash_set_sha256'),'node_hash_set_checkpoint':cp.get('node_hash_set_sha256'),
        'node_hash_set_recomputed':canonical,'node_hash_set_matches':canonical==r.get('node_hash_set_sha256')==cp.get('node_hash_set_sha256')},
      'map':{'shape':list(map2.shape),'all_finite':bool(np.all(np.isfinite(map2))),'min':float(map2.min()),'max':float(map2.max()),'global_x_range':[int(gx.min()),int(gx.max())],'global_y_range':[int(gy.min()),int(gy.max())],'active_shape':[int(np.count_nonzero((gx>=0)&(gx<8192))),int(np.count_nonzero((gy>=0)&(gy<8192)))],'active_pixel_count':int(active.sum()),'virtual_pixel_count':int(active.size),'virtual_power_recomputed':total,'active_power_recomputed':active_power,'off_detector_power_recomputed':off_power,'partition_abs_residual':residual,'partition_relative_residual':residual/max(total,1.0),'response_virtual_power':r.get('virtual_pixel_power'),'response_active_power':r.get('active_pixel_power'),'response_off_detector_power':r.get('off_detector_pixel_power'),'active_fraction':active_power/total,'off_fraction':off_power/total},
      'resolution_diagnostic':{'W90_um':r.get('W90_i_um'),'EE90':r.get('EE90_at_W90'),'fixed_width_um':r.get('fixed_width_um'),'active_fwhm':r.get('active_profile_fwhm'),'virtual_fwhm':r.get('virtual_profile_fwhm'),'active_profile_captured_fraction':r.get('profile_captured_fraction'),'virtual_profile_captured_fraction':r.get('virtual_profile_captured_fraction'),'active_x_columns':int(np.count_nonzero((gx>=0)&(gx<8192))),'active_x_extent_um':float(np.count_nonzero((gx>=0)&(gx<8192))*9.0),'active_fwhm_near_active_extent':abs(float(r['active_profile_fwhm']['fwhm_um'])-float(np.count_nonzero((gx>=0)&(gx<8192))*9.0))<9.0,'roi_edge_perimeter_fraction':r.get('roi_edge_perimeter_fraction'),'not_acceptance':r.get('not_acceptance')},
      'profile_arrays':profile_info,
      'interpretation':'Single f5/m56/391.5nm virtual p401 pilot only. Most power lies off active array; active profile is truncated and its FWHM is near the available active-column extent. No frozen branch W; no scientific PASS/FAIL.'}
    result['all_integrity_gates_pass']=bool(nodes_ok and result['checkpoint_bindings']['checkpoint_run_sha_matches_response'] and result['checkpoint_bindings']['response_sha_matches'] and result['checkpoint_bindings']['profile_sha_matches'] and result['checkpoint_bindings']['map_sha_matches'] and result['checkpoint_bindings']['node_hash_set_matches'] and result['map']['all_finite'] and result['map']['partition_relative_residual']<1e-12 and all(x['finite'] for x in profile_info.values()))
    a.output_json.parent.mkdir(parents=True,exist_ok=True)
    a.output_json.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'all_integrity_gates_pass':result['all_integrity_gates_pass'],'active_fraction':result['map']['active_fraction'],'off_fraction':result['map']['off_fraction'],'active_fwhm_um':result['resolution_diagnostic']['active_fwhm']['fwhm_um'],'active_x_extent_um':result['resolution_diagnostic']['active_x_extent_um'],'node_hash_set_matches':result['checkpoint_bindings']['node_hash_set_matches'],'output':str(a.output_json)},ensure_ascii=False))
if __name__=='__main__': main()
