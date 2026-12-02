"""Fiber-center PCHIP mapping and three-order fixed 2D extraction of existing N37 pixel maps."""
from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[3]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
HERE=Path(__file__).resolve().parent
import importlib.util
spec=importlib.util.spec_from_file_location('wave_model',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
F=5;LAM0=365.5;ORDERS=(60,61,62);LO,HI=364.5,366.5
CAL=np.arange(LO,HI+1e-8,.25);HOLD=np.arange(LO+.0625,HI,.125)
source=json.loads(TABLE.read_text(encoding='utf-8'))['nodes'];fib=[s for s in source if int(s['fiber'])==F]
center=np.array([np.median([s['field_x_mm']-s['offset_x_mm'] for s in fib]),np.median([s['field_y_mm']-s['offset_y_mm'] for s in fib]),0.])
def trace(lam,m):
 r=w.chief_detector(center,lam/1000.,m)
 if r.get('status')!='ok':return None
 return np.asarray(r['xy'],float)
# Geometry knots are direct centerline traces at 0.25nm; midpoint/quarter-offset holdouts are direct traces only.
calibrations={};direct_holdouts={}
for m in ORDERS:
 xy=np.asarray([trace(x,m) for x in CAL]);assert np.isfinite(xy).all(),(m,xy)
 px=PchipInterpolator(CAL,xy[:,0]);py=PchipInterpolator(CAL,xy[:,1]);calibrations[m]=(px,py)
 hh=np.asarray([trace(x,m) for x in HOLD]);pred=np.column_stack([px(HOLD),py(HOLD)]);err=(pred-hh)*1000/.009
 d=np.array([px.derivative()(LAM0),py.derivative()(LAM0)]);disp=np.linalg.norm(d);dh=d/disp;nh=np.array([-dh[1],dh[0]]);eq=(err@dh)/(disp*1000)
 local=np.abs(HOLD-LAM0)<=.25
 direct_holdouts[m]={'max_xy_px':float(np.max(np.linalg.norm(err,axis=1))),'p99_xy_px':float(np.quantile(np.linalg.norm(err,axis=1),.99)),'local_max_xy_px':float(np.max(np.linalg.norm(err[local],axis=1))),'local_max_equiv_lambda_nm':float(np.max(np.abs(eq[local]))),'dispersion_mm_per_nm':float(disp),'pixel_equivalent_bin_nm':float(.009/disp),'direct_holdout_count':len(HOLD)}
# Uniform common wavelength bins; branch pixels retain their integrated flux and are rebinned conservatively as piecewise-constant density.
DW=.00025;HALF=.12;edges=np.arange(LAM0-HALF,LAM0+HALF+DW*.5,DW);centers_lam=(edges[:-1]+edges[1:])/2

def fwhm(y,x):
 y=np.asarray(y,float);p=int(np.argmax(y));h=y[p]/2
 il=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);ir=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if il is None or ir is None:return None
 xl=x[il]+(h-y[il])*(x[il+1]-x[il])/(y[il+1]-y[il]);xr=x[ir]+(h-y[ir])*(x[ir+1]-x[ir])/(y[ir+1]-y[ir]);return float(xr-xl)
branch_results={};joint={}
for m in ORDERS:
 d=RES/f'corepsf_masked_band_v1/f5_365.5_m{m}_N37_p32x64_s0.5_w101/result.json';zpath=d.with_name('result.npz');meta=json.loads(d.read_text(encoding='utf-8'));z=np.load(zpath)
 ix=z['pixel_x_index'].astype(int);iy=z['pixel_y_index'].astype(int);x=-36.864+(ix+.5)*.009;y=-36.864+(iy+.5)*.009;PX,PY=np.meshgrid(x,y)
 px,py=calibrations[m];d0=np.array([px.derivative()(LAM0),py.derivative()(LAM0)]);disp=np.linalg.norm(d0);dh=d0/disp;nh=np.array([-dh[1],dh[0]])
 # Project onto branch-local dispersion coordinate and invert the monotone PCHIP scalar map; evaluate true curved centerline for cross-dispersion aperture.
 s_curve=px(CAL)*dh[0]+py(CAL)*dh[1];s_inv=PchipInterpolator(s_curve,CAL,extrapolate=False)
 s_pix=PX*dh[0]+PY*dh[1];lam_pix=s_inv(s_pix)
 lam_pix=np.asarray(lam_pix);validlam=np.isfinite(lam_pix)&(lam_pix>=LO)&(lam_pix<=HI)
 cx=px(np.nan_to_num(lam_pix,nan=LAM0));cy=py(np.nan_to_num(lam_pix,nan=LAM0));cross=(PX-cx)*nh[0]+(PY-cy)*nh[1]
 # Fixed square detector patch is 101x101 pixels, detector active mask already applied; fixed cross-dispersion half-width is 450um.
 mask=z['active_mask'].astype(bool)&validlam&(np.abs(cross)<=.450)&(np.abs(lam_pix-LAM0)<=HALF)
 pixmaps=z['source_pixel_maps_active'].astype(np.float64);profile_raw=np.zeros(len(centers_lam));pernode=[]
 for j,img in enumerate(pixmaps,1):
  vals=img[mask];ll=lam_pix[mask];hist,_=np.histogram(ll,bins=edges,weights=vals);density=hist/DW
  # Conserve each coarse pixel-equivalent sample by treating histogram density as constant over each calibration bin.
  native=.009/disp
  # Report the direct conservative fine-bin profile; value is a density estimate, not subpixel resolved data.
  profile_raw+=density
  pernode.append({'node':j,'captured_power_in_fixed_patch_aperture':float(vals.sum()),'fwhm_nm':fwhm(density,centers_lam)})
 integral=float(profile_raw.sum()*DW);peak=float(profile_raw.max());branch_results[m]={'source_result_sha256':hashlib.sha256(d.read_bytes()).hexdigest().upper(),'source_npz_sha256':hashlib.sha256(zpath.read_bytes()).hexdigest().upper(),'active_mask_shape':list(z['active_mask'].shape),'valid_window_pixels':int(mask.sum()),'aperture_halfwidth_crossdisp_mm':.450,'lambda_range_nm':[float(edges[0]),float(edges[-1])],'common_bin_nm':DW,'native_pixel_equivalent_bin_nm':float(.009/disp),'capture_power_in_101patch_and_aperture':float(integral),'parseval_reference':float(meta['total_parseval_power']),'capture_fraction_parseval_local_model':integral/float(meta['total_parseval_power']),'peak_nm':float(centers_lam[int(np.argmax(profile_raw))]),'fwhm_nm':fwhm(profile_raw,centers_lam),'profile_power_density':profile_raw.tolist(),'per_source_node':pernode}
 joint[m]=profile_raw
# Condition A: equal 1/3 branch weights over the selected ±0.12nm range, all 3 geometry branches present; this is not physical diffraction efficiency.
combined=sum(joint[m]/3 for m in ORDERS)
# Also retain normalized-equal branch LSF to separate order throughput differences from line-shape comparison.
normalized=[]
for m in ORDERS:
 q=joint[m]; area=q.sum()*DW; normalized.append(q/max(area,1e-300))
combined_norm=sum(normalized)/3
out={'identity':'v57 f5 physical fiber-center, m60/61/62 three-branch finite-core fixed 2D pixel-map extraction prototype','source_binding':{'fiber':F,'source_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest().upper(),'fiber_center_mm':center[:2].tolist(),'not_node21':True},'calibration':{'method':'direct fiber-center geometry every 0.25nm across 364.5–366.5nm; per-order PCHIP x(lambda), y(lambda); independent direct 0.0625nm-offset holdouts','calibration_wavelength_nm':CAL.tolist(),'holdout_wavelength_nm':HOLD.tolist(),'holdout_metrics':direct_holdouts,'tangent_projection':'local PCHIP derivative at 365.5nm; invert monotone projected centerline s(lambda); cross dispersion measured from full PCHIP curve'},'fixed_extraction':{'detector_patch':'existing 101x101 globally indexed 9um pixels; active array mask, no renormalization','cross_dispersion_aperture_half_width_um':450,'spectral_region_nm':[LAM0-HALF,LAM0+HALF],'common_profile_bin_nm':DW,'pixel_flux_rule':'preserve each integrated pixel flux in projected-wavelength bins; common profile is conservative histogram density but intra-pixel response assumed uniform within the pixel footprint','branch_partition':'equal 1/3 partition across m60,m61,m62 only as an explicit condition-A engineering choice; actual diffraction efficiencies are absent','source_maps':'each branch uses 37 independent source-node maps; not a translated single-point PSF'},'branch_results':branch_results,'condition_A_equal_branch_weight_combined':{'fwhm_nm':fwhm(combined,centers_lam),'peak_nm':float(centers_lam[int(np.argmax(combined))]),'integral_power_density_times_bin_nm':float(combined.sum()*DW),'profile':combined.tolist()},'equal_normalized_branch_shape_mean':{'fwhm_nm':fwhm(combined_norm,centers_lam),'peak_nm':float(centers_lam[int(np.argmax(combined_norm))]),'profile':combined_norm.tolist()},'status':'prototype only: local 365.5nm and m60–62, finite core N37/pupil 32x64; no physical order efficiencies, full detector image extraction, cross-order crosstalk, fullband, or FWHM convergence certification'}
outp=RES/'v57_f5_m60m61m62_fibercenter_fixed_2d_extraction_N37_v1.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(outp),'sha256':hashlib.sha256(outp.read_bytes()).hexdigest().upper(),'holdout':direct_holdouts,'branches':{m:{k:v for k,v in d.items() if k not in ('profile_power_density','per_source_node')} for m,d in branch_results.items()},'conditionA':out['condition_A_equal_branch_weight_combined']['fwhm_nm'],'equal_norm':out['equal_normalized_branch_shape_mean']['fwhm_nm']},indent=2,ensure_ascii=False))
