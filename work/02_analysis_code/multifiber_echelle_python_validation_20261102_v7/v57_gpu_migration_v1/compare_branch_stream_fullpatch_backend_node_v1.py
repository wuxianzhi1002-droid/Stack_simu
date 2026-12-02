from __future__ import annotations
import argparse,hashlib,json,pathlib,importlib.util
import numpy as np

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def stats(a,b):
 d=np.asarray(a,dtype=np.float64)-np.asarray(b,dtype=np.float64); peak=float(np.max(np.abs(b)))
 return {'shape':list(d.shape),'max_abs':float(np.max(np.abs(d))),'max_rel_to_reference_peak':float(np.max(np.abs(d))/peak) if peak else None,'rms_abs':float(np.sqrt(np.mean(d*d))),'sum_relative':float((np.sum(a)-np.sum(b))/np.sum(b)) if np.sum(b) else None}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--artifacts',type=pathlib.Path,required=True);ap.add_argument('--reference-node',type=pathlib.Path,required=True);ap.add_argument('--source-table',type=pathlib.Path,required=True);ap.add_argument('--context',type=pathlib.Path,required=True);ap.add_argument('--consumer',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args()
 spec=importlib.util.spec_from_file_location('branch_stream_consumer',a.consumer);con=importlib.util.module_from_spec(spec);spec.loader.exec_module(con)
 ctx=json.loads(a.context.read_text(encoding='utf-8'));src=json.loads(a.source_table.read_text(encoding='utf-8'));row=next(q for q in src['nodes'] if int(q['fiber'])==5 and int(q['node'])==19);weight=float(row['area_weight'])
 with np.load(a.reference_node,allow_pickle=False) as z: refmap=np.asarray(z['pixel_map'],dtype=np.float64);rx=np.asarray(z['pixel_x_index']);ry=np.asarray(z['pixel_y_index'])
 ix0=int(np.rint((float(ctx['centerxy_mm'][0])+36.864)/.009-.5));iy0=int(np.rint((float(ctx['centerxy_mm'][1])+36.864)/.009-.5));cx=np.arange(ix0-100,ix0+101);cy=np.arange(iy0-100,iy0+101)
 if refmap.shape!=(201,201) or not np.array_equal(ry,cy): raise RuntimeError('REFERENCE_Y_PIXEL_AXES_MISMATCH')
 xo=max(int(rx[0]),int(cx[0]));xe=min(int(rx[-1]),int(cx[-1]));yo=max(int(ry[0]),int(cy[0]));ye=min(int(ry[-1]),int(cy[-1]))
 if xe<xo or ye<yo: raise RuntimeError('NO_SHARED_GLOBAL_PIXEL_AREA')
 ri=np.ix_((ry>=yo)&(ry<=ye),(rx>=xo)&(rx<=xe));ci=np.ix_((cy>=yo)&(cy<=ye),(cx>=xo)&(cx<=xe));ref_overlap=refmap[ri]
 maps={};hashes={}
 for backend in ('cpu','gpu'):
  cp=a.artifacts/f'{backend}_checkpoint.json';acc=a.artifacts/f'{backend}_accumulator.npz';ck=json.loads(cp.read_text(encoding='utf-8'));hashes[backend]={'checkpoint_sha256':sha(cp),'accumulator_sha256':sha(acc)}
  if ck.get('completed_nodes')!=[19] or ck.get('accumulator_sha256')!=sha(acc): raise RuntimeError(f'{backend}_CHECKPOINT_HASH_OR_NODE_MISMATCH')
  with np.load(acc,allow_pickle=False) as z:
   wm=np.asarray(z['weighted_map'],dtype=np.float64)
   if wm.shape!=(201,201) or float(z['weight_sum'])!=weight: raise RuntimeError(f'{backend}_SHAPE_OR_WEIGHT_MISMATCH')
   maps[backend]=wm/weight
 if not all(np.all(np.isfinite(v)) and np.all(v>=0) for v in maps.values()): raise RuntimeError('NONFINITE_OR_NEGATIVE_PIXEL_POWER')
 mapmetrics={'cpu_vs_gpu_full_patch':stats(maps['cpu'],maps['gpu']),'cpu_vs_existing_p201_cpu_reference_common_global_pixels':stats(maps['cpu'][ci],ref_overlap),'gpu_vs_existing_p201_cpu_reference_common_global_pixels':stats(maps['gpu'][ci],ref_overlap)}
 meta={'fiber':5,'order':56,'wavelength_nm':400.0,'pixel_pitch_um':9.0,'pixel_center_indices':{'ix0':ix0,'iy0':iy0},'coarse_detector_center_local_mm':ctx['centerxy_mm'],'dispersion_vector_local':ctx['dispersion_vector_local'],'cross_dispersion_vector_local':[-ctx['dispersion_vector_local'][1],ctx['dispersion_vector_local'][0]],'dispersion_um_per_nm':ctx['dispersion_um_per_nm'],'branch_dispersion_map':ctx['branch_dispersion_map'],'operator_manifest_sha256':ctx['operator_manifest_sha256'],'centerline_status':ctx['centerline_status']}
 prof={};pcurves={}
 for backend,img in maps.items():
  item=con.reduce_pixel_map(img,meta,{'fiber':5,'order':56,'wavelength_nm':400.0,'role':'nominal_calibration','handoff_id':None},result_path='in_memory_node19',result_hash='IN_MEMORY',node_hashes=[]);p=con.profile_reduce(item,item['W90_um']);prof[backend]={'W90_um':item['W90_um'],'EE90_at_W90':item['EE90'],'roi_edge_perimeter_fraction':item['edge_perimeter_fraction'],'total_pixel_power':item['total'],'profile_captured_fraction':p['captured_fraction'],'fwhm':p['fwhm'],'bin_count':len(p['bins_um'])};pcurves[backend]=(p['bins_um'],p['profile_power'])
 binsc,pc=pcurves['cpu'];binsg,pg=pcurves['gpu'];profcpu=con.profile_reduce(con.reduce_pixel_map(maps['cpu'],meta,{},result_path='mem',result_hash='mem',node_hashes=[]),prof['cpu']['W90_um']);profgpu=con.profile_reduce(con.reduce_pixel_map(maps['gpu'],meta,{},result_path='mem',result_hash='mem',node_hashes=[]),prof['cpu']['W90_um'])
 profiles={'bins_equal':bool(np.array_equal(binsc,binsg)),'profile_power_max_abs':float(np.max(np.abs(pc-pg))),'profile_power_max_rel_to_cpu_peak':float(np.max(np.abs(pc-pg))/np.max(pc)),'same_cpu_W90_width_fwhm_nm_abs_delta':abs(float(profcpu['fwhm']['fwhm_nm'])-float(profgpu['fwhm']['fwhm_nm'])),'W90_abs_delta_um':abs(prof['cpu']['W90_um']-prof['gpu']['W90_um']),'EE90_abs_delta':abs(prof['cpu']['EE90_at_W90']-prof['gpu']['EE90_at_W90']),'edge_fraction_abs_delta':abs(prof['cpu']['roi_edge_perimeter_fraction']-prof['gpu']['roi_edge_perimeter_fraction'])}
 result={'status':'NODE19_PRODUCTION_PATCH_BACKEND_CLOSURE','not_acceptance':True,'scope':'one source node, production 201x201 patch only; no full-core or fullband acceptance','parameters':{'NR':64,'NPHI':128,'patch':[201,201],'subpixel_GL':[3,3],'fiber':5,'order':56,'wavelength_nm':400.0,'node':19,'area_weight':weight,'context_sha256':sha(a.context),'operator_manifest_sha256':ctx['operator_manifest_sha256'],'source_node_table_sha256':sha(a.source_table),'consumer_sha256':sha(a.consumer)},'remote_artifacts':hashes,'old_reference_npz_sha256':sha(a.reference_node),'pixel_axes':{'producer_x_range':[int(cx[0]),int(cx[-1])],'reference_x_range':[int(rx[0]),int(rx[-1])],'producer_y_range':[int(cy[0]),int(cy[-1])],'reference_y_range':[int(ry[0]),int(ry[-1])],'common_global_pixel_bounds':[xo,xe,yo,ye],'common_shape':list(ref_overlap.shape)},'pixel_map_metrics':mapmetrics,'profile_metrics_by_backend':prof,'profile_cpu_gpu_delta':profiles}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
