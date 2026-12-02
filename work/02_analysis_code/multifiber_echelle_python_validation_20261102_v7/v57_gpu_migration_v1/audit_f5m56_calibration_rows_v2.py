from __future__ import annotations
import argparse,hashlib,importlib.util,json
from pathlib import Path

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--partial-root',type=Path,required=True);ap.add_argument('--existing-400-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 if a.output.exists():raise SystemExit('output exists; preserve rather than overwrite')
 code=Path.cwd()/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';cp=code/'v57_gpu_migration_v1'/'branch_stream_fixed_extraction_v1.py'
 spec=importlib.util.spec_from_file_location('consumer',cp);consumer=importlib.util.module_from_spec(spec);spec.loader.exec_module(consumer)
 manifest=json.loads(a.manifest.read_text(encoding='utf-8'))
 records=[]
 for mrow in sorted(manifest['row_records'],key=lambda x:x['row']):
  row=int(mrow['row']);lam=float(mrow['wavelength_nm'])
  d=a.existing_400_root if row==3 else a.partial_root/f"row{row:04d}_{str(lam).replace('.','p')}"
  rp=d/'response.json';pp=d/'profile.npz';ck=d/'checkpoint.json';r=json.loads(rp.read_text(encoding='utf-8'));c=json.loads(ck.read_text(encoding='utf-8'));meta=r['metadata']
  rh=sha(rp);ph=sha(pp);ch=sha(ck);nodes=sorted(r['node_hashes'],key=lambda x:int(x['node']));node_ids=[int(x['node']) for x in nodes];recomputed=consumer.canonical_sha(nodes)
  integrity={'response_sha_matches_manifest':rh==mrow['response_sha256'],'profile_sha_matches_manifest':ph==mrow['profile_sha256'],'checkpoint_sha_matches_manifest':ch==mrow['checkpoint_sha256'],'checkpoint_response_binding':c.get('response_sha256')==rh,'checkpoint_profile_binding':c.get('profile_npz_sha256')==ph,'complete_37_nodes':c.get('completed_nodes')==list(range(1,38)) and r.get('node_count')==37,'node_ids_exact_unique':node_ids==list(range(1,38)),'node_hash_set_recomputed':recomputed,'node_hash_set_matches':recomputed==r.get('node_hash_set_sha256'),'context_sha_matches':r.get('operator_context_sha256')==mrow.get('context_sha256',r.get('operator_context_sha256'))}
  ix0=int(meta['pixel_center_indices']['ix0']);iy0=int(meta['pixel_center_indices']['iy0']);shape=meta['fixed_roi_pixel_shape'];want=meta['requested_roi_pixel_shape'];N=int(meta['detector_active_shape'][0]);margins={'x':min(ix0,N-1-ix0),'y':min(iy0,N-1-iy0)}
  clip={'requested_shape':want,'observed_active_shape':shape,'active_pixel_cell_fraction':(shape[0]*shape[1])/(want[0]*want[1]),'clipped_pixel_cell_fraction':1-(shape[0]*shape[1])/(want[0]*want[1]),'center_global_pixel_indices':[ix0,iy0],'center_margin_to_sensor_edge_pixels':margins,'center_inside_active_array':0<=ix0<N and 0<=iy0<N,'active_array_outside_optical_power_fraction':'NOT_MEASURED_BY_ACTIVE_MASKED_RESPONSE'}
  rowout={'row':row,'fiber':int(meta['fiber']),'order':int(meta['order']),'wavelength_nm':lam,'role':mrow.get('role',r.get('run_id',{}).get('role')),'handoff_id':mrow.get('handoff_id',r.get('run_id',{}).get('handoff_id')),'response_sha256':rh,'checkpoint_sha256':ch,'profile_sha256':ph,'node_hash_set_sha256':recomputed,'W90_i_um':r.get('W90_i_um'),'EE90_at_W90':r.get('EE90_at_W90'),'roi_edge_perimeter_fraction':r.get('roi_edge_perimeter_fraction'),'fixed_width_um':r.get('fixed_width_um'),'profile_captured_fraction':r.get('profile_captured_fraction'),'profile_fwhm':r.get('profile_fwhm'),'map_shape':r.get('map_shape'),'active_array_clipping':clip,'integrity':integrity,'not_acceptance':r.get('not_acceptance',True)}
  rowout['integrity_pass']=all(v is True for k,v in integrity.items() if k not in ('node_hash_set_recomputed',))
  records.append(rowout)
 good=all(x['integrity_pass'] for x in records)
 summary={'status':'ALL_CALIBRATION_ROW_HASHES_VERIFIED_NOT_ACCEPTANCE' if good else 'CALIBRATION_ROW_INTEGRITY_ERROR','manifest_sha256':sha(a.manifest),'runner_sha256':manifest['runner_sha256'],'operator_sha256':manifest['operator_sha256'],'schedule_sha256':manifest['schedule_sha256'],'calibration_rows':records,'candidate_max_W90_um':max(float(x['W90_i_um']) for x in records),'branch_W_freeze_scientifically_valid':False,'holdouts_started':False,'blocking_findings':['391.5nm response center index outside active x bound and active map has only 19/201 columns; outside-sensor power is not measured','391.5nm and 406.5nm fixed profile FWHM map to None under original five-knot PCHIP due endpoint extrapolation; use separately validated chief-ray map-domain support only for remap','391.75nm and 406.25nm FWHM are near patch-window scale; p201 response/profile ROI convergence not demonstrated','p201 rows are coarse candidate responses and cannot freeze branch W or establish resolution acceptance']}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False))
if __name__=='__main__':main()

