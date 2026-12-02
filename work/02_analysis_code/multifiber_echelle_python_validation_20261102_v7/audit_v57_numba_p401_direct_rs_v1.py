from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
DIRECT_DIR=RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3'
FAST_DIR=RES/'v57_numba_exact_rs_speed_check_v1/node01_p401'
OUT=RES/'v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def crossings(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);pk=int(np.argmax(y));h=float(y[pk]/2);L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]))
 return {'peak_bin':pk,'peak_x_um':float(x[pk]),'left_um':xl,'right_um':xr,'fwhm_um':None if xl is None or xr is None or xr<=xl else xr-xl,'invalid_reason':'missing_or_reversed_half_crossing' if xl is None or xr is None or xr<=xl else None}
def profile(pix,node,meta):
 xi=node['pixel_x_index'].astype(int);yi=node['pixel_y_index'].astype(int);xx=-36.864+(xi+.5)*.009;yy=-36.864+(yi+.5)*.009;XX,YY=np.meshgrid(xx,yy);center=np.asarray(meta['coarse_detector_center_local_mm']);dhat=np.asarray(meta['dispersion_vector_local']);proj=((np.column_stack((XX.ravel(),YY.ravel()))-center[None,:])@dhat)*1000.;edges=np.arange(proj.min()-4.5,proj.max()+13.5,9.0);x=(edges[:-1]+edges[1:])/2;p=np.histogram(proj,bins=edges,weights=pix.ravel()*81.)[0];return x,p

def main():
 direct_path=DIRECT_DIR/'node_01.npz'; fast_path=FAST_DIR/'pixel_map_numba.npz'; direct_cp=DIRECT_DIR/'checkpoint.json'; fast_result=FAST_DIR/'result.json'
 for q in [direct_path,fast_path,direct_cp,fast_result]:
  if not q.exists(): raise FileNotFoundError(f'required completed input missing: {q}')
 dz=np.load(direct_path); fz=np.load(fast_path);d=dz['pixel_map'];f=fz['pixel_map'];dc=json.loads(direct_cp.read_text(encoding='utf-8'));fr=json.loads(fast_result.read_text(encoding='utf-8'));dm=dc['metadata']
 if dm.get('fixed_roi_pixel_shape')!=[401,401] or fr.get('patch_pixels')!=401:raise RuntimeError('not same p401 ROI')
 if d.shape!=f.shape or d.shape!=(401,401):raise RuntimeError('map shape mismatch')
 if not np.array_equal(dz['pixel_x_index'],np.arange(int(dz['pixel_x_index'][0]),int(dz['pixel_x_index'][0])+401)):raise RuntimeError('direct x pixel indices not contiguous')
 if not np.array_equal(dz['pixel_y_index'],np.arange(int(dz['pixel_y_index'][0]),int(dz['pixel_y_index'][0])+401)):raise RuntimeError('direct y pixel indices not contiguous')
 diff=np.abs(f-d);rel=diff/np.maximum(np.abs(d),1e-300);x,pd=profile(d,dz,dm);_,pf=profile(f,dz,dm)
 out={'identity':'exact Numba vs direct-RS f5/400nm/m56 node01 p401 map/profile comparison; corrected FWHM crossings; diagnostic only','inputs_sha256':{'direct_node01_npz':sha(direct_path),'direct_checkpoint':sha(direct_cp),'numba_result':sha(fast_result),'numba_map':sha(fast_path)},'physical_key':{'fiber':5,'wavelength_nm':400.0,'order':56,'core_node':1,'pupil_nr':64,'pupil_nphi':128,'roi':[401,401],'pixel_subsample_gauss':3},'pixel_map_shape':list(d.shape),'pixel_map_max_abs_error':float(diff.max()),'pixel_map_max_relative_error':float(rel.max()),'pixel_map_p99_relative_error':float(np.quantile(rel,.99)),'pixel_map_rms_relative_error':float(np.sqrt(np.mean(rel*rel))),'pixel_map_integrated_power_ratio':float(f.sum()/d.sum()),'profile_bins':len(x),'profile_max_abs_error':float(np.max(np.abs(pf-pd))),'profile_max_relative_error':float(np.max(np.abs(pf-pd)/np.maximum(np.abs(pd),1e-300))),'profile_integrated_power_ratio':float(pf.sum()/pd.sum()),'direct_profile_corrected_fwhm':crossings(x,pd),'numba_profile_corrected_fwhm':crossings(x,pf),'corrected_fwhm_delta_um':None if crossings(x,pd)['fwhm_um'] is None or crossings(x,pf)['fwhm_um'] is None else crossings(x,pf)['fwhm_um']-crossings(x,pd)['fwhm_um'],'acceptance':'NOT_FULLBAND_OR_PHYSICAL_VALIDATION'}
 op=OUT/'result.json';op.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');np.savez_compressed(OUT/'profiles.npz',x_um=x,direct=pd,numba=pf);print(json.dumps({'result':str(op),'sha256':sha(op),'map_maxrel':out['pixel_map_max_relative_error'],'fwhm_delta_um':out['corrected_fwhm_delta_um']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
