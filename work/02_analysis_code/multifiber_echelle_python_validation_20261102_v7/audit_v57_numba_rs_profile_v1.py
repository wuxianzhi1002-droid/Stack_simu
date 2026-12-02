from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
DIRECT=RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/node_01.npz'
FAST=RES/'v57_numba_exact_rs_speed_check_v1/node01_p201/pixel_map_numba.npz'
RUN=RES/'v57_numba_exact_rs_speed_check_v1/node01_p201/result.json'
META=RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/checkpoint.json'
OUT=RES/'v57_numba_exact_rs_speed_check_v1/profile_audit_v1'; OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def crossings(x,y):
 x=np.asarray(x,float); y=np.asarray(y,float); pk=int(np.argmax(y)); h=float(y[pk]/2)
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
 R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
 xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]))
 return {'peak_bin':pk,'peak_x_um':float(x[pk]),'half_max':h,'left_crossing_um':xl,'right_crossing_um':xr,'fwhm_um':None if xl is None or xr is None or xr<=xl else xr-xl,'invalid_reason':'missing_or_reversed_half_crossing' if xl is None or xr is None or xr<=xl else None}
def main():
 direct=np.load(DIRECT); fast=np.load(FAST)['pixel_map']; run=json.loads(RUN.read_text(encoding='utf-8')); meta=json.loads(META.read_text(encoding='utf-8'))['metadata']
 if fast.shape!=direct['pixel_map'].shape:raise RuntimeError('map shape mismatch')
 if run.get('status')!='NUMERICAL_MAP_CROSSCHECK_NOT_ACCEPTANCE':raise RuntimeError('fast result not complete crosscheck')
 xidx=direct['pixel_x_index'].astype(int); yidx=direct['pixel_y_index'].astype(int); xx=-36.864+(xidx+.5)*.009; yy=-36.864+(yidx+.5)*.009; XX,YY=np.meshgrid(xx,yy); center=np.asarray(meta['coarse_detector_center_local_mm']); dhat=np.asarray(meta['dispersion_vector_local']); proj=((np.column_stack((XX.ravel(),YY.ravel()))-center[None,:])@dhat)*1000.; edges=np.arange(proj.min()-4.5,proj.max()+13.5,9.0); x=(edges[:-1]+edges[1:])/2
 p0=np.histogram(proj,bins=edges,weights=direct['pixel_map'].ravel()*81.0)[0]; p1=np.histogram(proj,bins=edges,weights=fast.ravel()*81.0)[0]
 dif=np.abs(fast-direct['pixel_map']); rel=dif/np.maximum(np.abs(direct['pixel_map']),1e-300); pd=np.abs(p1-p0); prel=pd/np.maximum(np.abs(p0),1e-300)
 out={'identity':'post-run exact Numba direct-RS pixel-map/profile comparison; corrected right half-height interpolation; no acceptance','inputs_sha256':{'direct_node_npz':sha(DIRECT),'numba_result_json':sha(RUN),'numba_map_npz':sha(FAST),'direct_checkpoint':sha(META)},'pixel_map_shape':list(fast.shape),'pixel_map_max_abs_error':float(dif.max()),'pixel_map_max_relative_error':float(rel.max()),'pixel_map_p99_relative_error':float(np.quantile(rel,.99)),'pixel_map_rms_relative_error':float(np.sqrt(np.mean(rel*rel))),'pixel_map_integrated_power_ratio':float(fast.sum()/direct['pixel_map'].sum()),'profile_bins':len(x),'profile_max_abs_error':float(pd.max()),'profile_max_relative_error':float(prel.max()),'profile_rms_relative_error':float(np.sqrt(np.mean(prel*prel))),'profile_integrated_power_ratio':float(p1.sum()/p0.sum()),'direct_profile_corrected_fwhm':crossings(x,p0),'numba_profile_corrected_fwhm':crossings(x,p1),'corrected_fwhm_difference_um':None if crossings(x,p0)['fwhm_um'] is None or crossings(x,p1)['fwhm_um'] is None else crossings(x,p1)['fwhm_um']-crossings(x,p0)['fwhm_um'],'direct_saved_profile_vs_rebuilt_max_abs':float(np.max(np.abs(p0-direct['profile']))),'status':'PIXEL_AND_PROFILE_CROSSCHECK_ONLY'}
 outp=OUT/'result.json'; outp.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); np.savez_compressed(OUT/'profiles.npz',x_um=x,direct=p0,numba=p1); print(json.dumps({'result':str(outp),'sha256':sha(outp),'map_maxrel':out['pixel_map_max_relative_error'],'profile_maxrel':out['profile_max_relative_error'],'fwhm_delta_um':out['corrected_fwhm_difference_um']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
