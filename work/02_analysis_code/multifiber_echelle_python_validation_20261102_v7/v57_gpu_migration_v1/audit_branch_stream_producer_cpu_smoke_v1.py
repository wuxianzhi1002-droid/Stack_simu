from __future__ import annotations
import hashlib, importlib.util, json, sys
from pathlib import Path
import numpy as np
ROOT=Path.cwd()
CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1'
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
NEW=RES/'v57_branch_streaming_cpu_reference_v1/producer_fullcore_smoke_p21_v1'
OLD=RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3'
OUT=RES/'v57_branch_streaming_cpu_reference_v1/producer_fullcore_smoke_p21_v1_audit'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
 consumer_path=CODE/'branch_stream_fixed_extraction_v1.py'; spec=importlib.util.spec_from_file_location('consumer',consumer_path); consumer=importlib.util.module_from_spec(spec);sys.modules[spec.name]=consumer;spec.loader.exec_module(consumer)
 new=json.loads((NEW/'response.json').read_text(encoding='utf-8')); old=json.loads((OLD/'result.json').read_text(encoding='utf-8'))
 with np.load(NEW/'response_map_scratch.npz',allow_pickle=False) as z: newmap=np.asarray(z['weighted_fullcore_pixel_map'],dtype=np.float64)
 oldmap=np.asarray(old['weighted_fullcore_pixel_map'],dtype=np.float64)
 newix=int(new['metadata']['pixel_center_indices']['ix0']); newiy=int(new['metadata']['pixel_center_indices']['iy0']); oldix=int(old['metadata']['pixel_center_indices']['ix0']); oldiy=int(old['metadata']['pixel_center_indices']['iy0'])
 x0=newix-(newmap.shape[1]-1)//2; y0=newiy-(newmap.shape[0]-1)//2; sx=x0-oldix+(oldmap.shape[1]-1)//2; sy=y0-oldiy+(oldmap.shape[0]-1)//2
 oldcrop=oldmap[sy:sy+newmap.shape[0],sx:sx+newmap.shape[1]]
 if oldcrop.shape!=newmap.shape: raise SystemExit(f'crop mismatch: {oldcrop.shape} vs {newmap.shape}')
 map_diff=np.abs(newmap-oldcrop); maxabs=float(map_diff.max()); rel=float(maxabs/max(oldcrop.max(),1e-300))
 rows=[]; observed={int(r['node']):r for r in new['node_hashes']}
 for npz in sorted(OLD.glob('node_*.npz')):
  with np.load(npz,allow_pickle=False) as z:
   arr=np.asarray(z['pixel_map'],dtype=np.float64); gx=np.asarray(z['pixel_x_index']); gy=np.asarray(z['pixel_y_index']); wt=float(z['area_weight'])
  cols=np.flatnonzero((gx>=x0)&(gx<x0+newmap.shape[1])); rr=np.flatnonzero((gy>=y0)&(gy<y0+newmap.shape[0])); tile=np.ascontiguousarray(arr[np.ix_(rr,cols)].astype('<f8',copy=False)); node=int(npz.stem.split('_')[-1])
  h=hashlib.sha256();h.update(json.dumps({'node':node,'shape':list(tile.shape),'dtype':'<f8','area_weight':wt},sort_keys=True,separators=(',',':')).encode('ascii'));h.update(tile.tobytes(order='C')); expected=observed[node]
  rows.append({'node':node,'shape':list(tile.shape),'expected_map_hash':expected['sha256'],'recomputed_crop_map_hash':h.hexdigest().upper(),'hash_match':h.hexdigest().upper()==expected['sha256'],'maxabs_vs_old_node_crop':float(np.max(np.abs(tile-arr[np.ix_(rr,cols)]))),'area_weight':wt})
 meta=new['metadata']; rec={'fiber':5,'order':56,'wavelength_nm':400.0,'role':'nominal_calibration','handoff_id':None}
 item=consumer.reduce_pixel_map(newmap,meta,rec,result_path=NEW/'response.json',result_hash=sha(NEW/'response.json'),node_hashes=new['node_hashes'])
 prof=consumer.profile_reduce(item,float(new['fixed_width_um']))
 with np.load(NEW/'profile.npz',allow_pickle=False) as z: savedx=z['bins_um'];savedy=z['profile_power']
 profdiff=float(np.max(np.abs(prof['profile_power']-savedy))) if len(prof['profile_power'])==len(savedy) else None
 report={'status':'CPU_STREAM_PRODUCER_P21_FULLCORE_SMOKE_CLOSED_NOT_ACCEPTANCE','runner_sha256':sha(CODE/'branch_stream_fullcore_response_producer_v1.py'),'consumer_sha256':sha(consumer_path),'audit_script_sha256':sha(Path(__file__)),'operator_context_sha256':new['operator_context_sha256'],'old_result_sha256':sha(OLD/'result.json'),'new_response_sha256':sha(NEW/'response.json'),'new_profile_sha256':sha(NEW/'profile.npz'),'new_scratch_map_sha256':sha(NEW/'response_map_scratch.npz'),'new_checkpoint_sha256':sha(NEW/'checkpoint.json'),'nodes':{'count':len(rows),'all_37_hashes_match_crop_from_old_p201_maps':all(r['hash_match'] for r in rows),'node_records':rows},'map_comparison':{'new_shape':list(newmap.shape),'old_p201_center_crop_shape':list(oldcrop.shape),'max_abs':maxabs,'relative_to_old_crop_peak':rel,'new_sum':float(newmap.sum()),'old_crop_sum':float(oldcrop.sum()),'relative_sum_difference':float(abs(newmap.sum()-oldcrop.sum())/oldcrop.sum())},'reduction_comparison':{'W90_producer_um':new['W90_i_um'],'W90_recomputed_um':item['W90_um'],'W90_abs_delta_um':abs(float(new['W90_i_um'])-item['W90_um']),'EE90_producer':new['EE90_at_W90'],'EE90_recomputed':item['EE90'],'profile_max_abs_delta':profdiff,'FWHM_producer_nm':new['profile_fwhm']['fwhm_nm'],'FWHM_recomputed_nm':prof['fwhm']['fwhm_nm'],'captured_fraction':new['profile_captured_fraction'],'edge_perimeter_fraction':new['roi_edge_perimeter_fraction']},'limitations':['p21 ROI is a pipeline smoke only; fixed width exceeds/covers this small crop and captured fraction is crop-relative','one f5/m56/400nm calibration response only; branch W is not frozen and holdouts not processed','CPU producer, no GPU production closure; no ROI, pupil or full-band convergence'],'inputs':{'producer_response':str(NEW/'response.json'),'producer_node_hashes':str(NEW/'response.json'),'old_37_node_maps':str(OLD),'context':str(RES/'v57_branchctx_f5m56_v2/f5_m56_row0003.json')}}
 OUT.mkdir(parents=True,exist_ok=False); (OUT/'closure.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({'status':report['status'],'all_hashes_match':report['nodes']['all_37_hashes_match_crop_from_old_p201_maps'],'map_max_abs':maxabs,'map_rel_peak':rel,'profile_max_abs_delta':profdiff,'report':str(OUT/'closure.json'),'report_sha256':sha(OUT/'closure.json')},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
