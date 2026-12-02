from __future__ import annotations
import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--response',type=Path,required=True);ap.add_argument('--profile',type=Path,required=True);ap.add_argument('--old-context',type=Path,required=True);ap.add_argument('--extended-context',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 if a.output.exists():raise SystemExit('output exists; preserve rather than overwrite')
 code=Path.cwd()/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';consumer_path=code/'v57_gpu_migration_v1'/'branch_stream_fixed_extraction_v1.py'
 spec=importlib.util.spec_from_file_location('consumer',consumer_path);consumer=importlib.util.module_from_spec(spec);spec.loader.exec_module(consumer)
 r=json.loads(a.response.read_text(encoding='utf-8'));old=json.loads(a.old_context.read_text(encoding='utf-8'));new=json.loads(a.extended_context.read_text(encoding='utf-8'))
 with np.load(a.profile,allow_pickle=False) as z:bins=np.asarray(z['bins_um'],float);prof=np.asarray(z['profile_power'],float)
 if bins.ndim!=1 or prof.shape!=bins.shape or len(bins)<3 or not np.all(np.isfinite(bins)) or not np.all(np.isfinite(prof)):raise SystemExit('invalid_saved_profile')
 assert (r['metadata']['fiber'],r['metadata']['order'],r['metadata']['wavelength_nm'])==(old['fiber'],old['order'],old['wavelength_nm'])
 assert r['operator_context_sha256']==sha(a.old_context)
 assert r['metadata']['operator_context_sha256']==sha(a.old_context)
 assert r['metadata']['branch_dispersion_map']==old['branch_dispersion_map']
 assert old['centerxy_mm']==new['centerxy_mm'] and old['dispersion_vector_local']==new['dispersion_vector_local']
 assert new['mapping_domain_extension']['status']=='DIAGNOSTIC_SUPPORT_ONLY'
 fw=consumer.fwhm(bins,prof)
 oldmap=old['branch_dispersion_map'];oldp=PchipInterpolator(np.asarray(oldmap['s_um'],float),np.asarray(oldmap['wavelength_nm'],float),extrapolate=False)
 newmap=new['branch_dispersion_map'];ss=np.asarray(newmap['s_um'],float);ll=np.asarray(newmap['wavelength_nm'],float);newp=PchipInterpolator(ss,ll,extrapolate=False)
 old_l=old_r=None
 if fw.get('fwhm_um') is not None:
  old_l=float(oldp(fw['left_um']));old_r=float(oldp(fw['right_um']))
  fw['fwhm_nm']=None if not np.isfinite(old_l) or not np.isfinite(old_r) else abs(old_r-old_l)
  if fw.get('fwhm_nm') is None:fw['reason']='dispersion_map_extrapolation'
  left=float(newp(fw['left_um']));right=float(newp(fw['right_um']))
  if not np.isfinite(left) or not np.isfinite(right):raise SystemExit('extended_map_does_not_cover_half_max_crossings')
  fw_new={**fw,'left_lambda_nm':left,'right_lambda_nm':right,'fwhm_nm':abs(right-left),'dispersion_mapping':'extended_chief_ray_supported_pchip'}
 else:
  fw_new=fw
  left=right=None
 supp=new['mapping_domain_extension']
 out={'status':'PROFILE_REMAP_DIAGNOSTIC_ONLY','response_sha256':sha(a.response),'profile_sha256':sha(a.profile),'checkpoint_sha256':r.get('checkpoint_sha256'),'old_context_sha256':sha(a.old_context),'extended_context_sha256':sha(a.extended_context),'consumer_sha256':sha(consumer_path),'profile_bins_count':len(bins),'profile_bin_range_um':[float(bins.min()),float(bins.max())],'original_profiled_spatial_fwhm':consumer.fwhm(bins,prof),'old_mapping_result':{'left_lambda_nm':old_l,'right_lambda_nm':old_r,'reason':'dispersion_map_extrapolation' if old_l is None or old_r is None or not np.isfinite(old_l) or not np.isfinite(old_r) else None},'extended_mapping_fwhm':fw_new,'extended_map_range_s_um':[float(ss.min()),float(ss.max())],'extension_holdout_checks':supp['independent_midpoint_checks'],'checks':{'response_bound_to_old_context':True,'saved_response_map_matches_old_context':True,'center_and_tangent_unchanged':True,'same_saved_profile_reused':True,'profile_halfmax_inside_extended_map':bool(left is not None and right is not None and ss.min()<=fw['left_um']<=ss.max() and ss.min()<=fw['right_um']<=ss.max()),'no_profile_extrapolation':bool(left is not None and right is not None)},'limits':['does not alter optical response or W90','mapping extension uses direct chief-ray samples only; response calibration set is unchanged','single calibration row diagnostic; not frozen branch W or final acceptance']}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

