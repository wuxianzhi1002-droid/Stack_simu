"""Three-order fixed extraction using source-center PCHIP and native pixel-equivalent bins."""
from __future__ import annotations
import json,hashlib,importlib.util
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[3];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';HERE=Path(__file__).resolve().parent
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
spec=importlib.util.spec_from_file_location('wave',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
F=5;LAM0=365.5;ORDERS=(60,61,62);LO,HI=364.5,366.5;HALF=.12;PITCH=.009;CAL=np.arange(LO,HI+1e-9,.25);HOLD=np.arange(LO+.0625,HI,.125)
rows=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];fib=[r for r in rows if int(r['fiber'])==F];src=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in fib]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in fib]),0.])
def chief(lam,m):
 q=w.chief_detector(src,lam/1000,m)
 if q.get('status')!='ok':raise RuntimeError((lam,m,q))
 return np.asarray(q['xy'],float)
cal={};hold_metrics={}
for m in ORDERS:
 xy=np.asarray([chief(v,m) for v in CAL]);px=PchipInterpolator(CAL,xy[:,0]);py=PchipInterpolator(CAL,xy[:,1]);cal[m]=(px,py)
 hh=np.asarray([chief(v,m) for v in HOLD]);pred=np.column_stack([px(HOLD),py(HOLD)]);e=(pred-hh)/PITCH;d=np.array([px.derivative()(LAM0),py.derivative()(LAM0)]);disp=np.linalg.norm(d);dh=d/disp;nh=np.array([-dh[1],dh[0]]);eq=(e@dh)/(disp/PITCH);sel=np.abs(HOLD-LAM0)<=.25
 hold_metrics[m]={'max_xy_px_all':float(np.linalg.norm(e,axis=1).max()),'local_max_xy_px':float(np.linalg.norm(e[sel],axis=1).max()),'local_max_abs_equiv_lambda_nm':float(np.abs(eq[sel]).max()),'local_max_cross_dispersion_px':float(np.abs(e[sel]@nh).max()),'dispersion_mm_per_nm':float(disp),'pixel_equivalent_bin_nm':float(PITCH/disp),'holdout_count':len(HOLD)}

def fwhm(y,x):
 y=np.asarray(y,float);x=np.asarray(x,float);p=int(np.argmax(y));h=y[p]/2;li=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);ri=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if li is None or ri is None:return None
 xl=x[li]+(h-y[li])*(x[li+1]-x[li])/(y[li+1]-y[li]);xr=x[ri]+(h-y[ri])*(x[ri+1]-x[ri])/(y[ri+1]-y[ri]);return float(xr-xl)
branch={};native={};branch_sources={}
for m in ORDERS:
 rp=RES/f'corepsf_masked_band_v1/f5_365.5_m{m}_N37_p32x64_s0.5_w101/result.json';npz=rp.with_name('result.npz');meta=json.loads(rp.read_text(encoding='utf-8'));z=np.load(npz);px,py=cal[m]
 d=np.array([px.derivative()(LAM0),py.derivative()(LAM0)]);disp=np.linalg.norm(d);dh=d/disp;nh=np.array([-dh[1],dh[0]])
 scalar=px(CAL)*dh[0]+py(CAL)*dh[1]
 if scalar[-1]<scalar[0]:scalar=scalar[::-1];calx=CAL[::-1]
 else:calx=CAL
 inv=PchipInterpolator(scalar,calx,extrapolate=False)
 ix=z['pixel_x_index'].astype(int);iy=z['pixel_y_index'].astype(int);xx=-36.864+(ix+.5)*PITCH;yy=-36.864+(iy+.5)*PITCH;PX,PY=np.meshgrid(xx,yy);sp=PX*dh[0]+PY*dh[1];lam=np.asarray(inv(sp));ok=np.isfinite(lam)&(lam>=LAM0-HALF)&(lam<=LAM0+HALF)
 safe=np.nan_to_num(lam,nan=LAM0);cx=px(safe);cy=py(safe);cross=(PX-cx)*nh[0]+(PY-cy)*nh[1]
 mask=z['active_mask'].astype(bool)&ok&(np.abs(cross)<=.450);dl=PITCH/disp;nedge=int(np.ceil(HALF/dl));ids=np.arange(-nedge,nedge+1);cent=LAM0+ids*dl;edges=np.r_[cent-dl/2,cent[-1]+dl/2]
 maps=z['source_pixel_maps_active'].astype(float);profile=np.zeros(len(cent));node_out=[]
 for n,img in enumerate(maps,1):
  ph,_=np.histogram(lam[mask],bins=edges,weights=img[mask]);profile+=ph
  node_out.append({'node':n,'aperture_power':float(img[mask].sum()),'node_parseval':float(meta['source_meta'][n-1]['area_weight']*meta['source_meta'][n-1]['parseval_power'])})
 # Explicitly verify binning conserves all selected pixel power (histogram support contains extraction interval).
 source_power=float(maps[:,mask].sum());hist_power=float(profile.sum());assert abs(source_power-hist_power)<1e-10*max(source_power,1.)
 native[m]=float(dl);branch_sources[m]=node_out
 branch[m]={'source_json_sha256':hashlib.sha256(rp.read_bytes()).hexdigest().upper(),'source_npz_sha256':hashlib.sha256(npz.read_bytes()).hexdigest().upper(),'valid_aperture_pixel_count':int(mask.sum()),'native_pixel_equivalent_bin_nm':float(dl),'fixed_aperture_halfwidth_um':450.,'lambda_interval_nm':[float(edges[0]),float(edges[-1])],'absolute_extracted_power':source_power,'parseval_weighted_reference':float(meta['total_parseval_power']),'extracted_power_fraction_parseval':source_power/float(meta['total_parseval_power']),'peak_nm':float(cent[np.argmax(profile)]),'fwhm_nm':fwhm(profile,cent),'bin_centers_nm':cent.tolist(),'profile_integrated_power':profile.tolist(),'per_source_nodes':node_out}
# Conservative overlap rebin: native-bin integrated powers are piecewise constant densities; choose common grid no finer than the coarsest branch pixel scale.
DW=max(native.values());common_edges=np.arange(LAM0-HALF,LAM0+HALF+DW*.5,DW);common_cent=(common_edges[:-1]+common_edges[1:])/2

def rebin(edges_in,power_in,edges_out):
 den=power_in/np.diff(edges_in);out=np.zeros(len(edges_out)-1);i=0;j=0
 while i<len(power_in) and j<len(out):
  a=max(edges_in[i],edges_out[j]);b=min(edges_in[i+1],edges_out[j+1])
  if b>a:out[j]+=den[i]*(b-a)
  if edges_in[i+1]<=edges_out[j+1]:i+=1
  else:j+=1
 return out
combined=np.zeros(len(common_cent));normshape=np.zeros(len(common_cent))
for m in ORDERS:
 ed=np.r_[branch[m]['bin_centers_nm'][0]-native[m]/2,np.asarray(branch[m]['bin_centers_nm'])+native[m]/2]
 hist=np.asarray(branch[m]['profile_integrated_power']);mapped=rebin(ed,hist,common_edges);combined+=mapped/3;area=mapped.sum();normshape+=mapped/max(area,1e-300)/3
# Convert common integrated bins to density for FWHM. Compare FWHM against grid step for numerical sensitivity.
comb_den=combined/DW;norm_den=normshape/DW
out={'identity':'v57 f5 fiber-center m60/m61/m62 finite-core N37 fixed extraction at 365.5nm','source_binding':{'fiber':F,'fiber_center_mm':src[:2].tolist(),'source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'not_node21':True},'calibration':{'direct_knots_every_0p25nm':CAL.tolist(),'per_order_PCHIP':'x(lambda), y(lambda) in detector-local mm; 0.0625nm direct holdouts are excluded from fit','holdout_wavelength_nm':HOLD.tolist(),'holdout_metrics':hold_metrics,'projection':'invert monotone PCHIP s(lambda)=x*dh_x+y*dh_y; cross-dispersion to full curved centerline'},'fixed_extraction':{'pixel_array':'each branch original 101x101 global 9um pixel map; active-array mask; no renormalization','cross_dispersion_halfwidth_um':450,'spectral_span_nm':[LAM0-HALF,LAM0+HALF],'per_branch_binning':'native pixel-equivalent wavelength sample Δλ=9um/|d(x,y)/dλ|; keep pixel-integrated flux intact','combined_binning':'conservative overlap rebin to coarsest native branch Δλ; no sub-pixel artificial resolution','branch_partition':'equal 1/3 after per-order profiles are extracted, explicit idealized condition; actual diffraction efficiencies not included'},'orders':branch,'equal_third_raw_branch_sum':{'bin_width_nm':DW,'bin_centers_nm':common_cent.tolist(),'profile_integrated_power':combined.tolist(),'profile_density':comb_den.tolist(),'fwhm_nm':fwhm(comb_den,common_cent),'total_integrated_power':float(combined.sum())},'equal_normalized_branch_shape_mean':{'bin_width_nm':DW,'bin_centers_nm':common_cent.tolist(),'profile_density':norm_den.tolist(),'fwhm_nm':fwhm(norm_den,common_cent)},'status':'local extraction prototype only; m60/61/62 and 365.5nm, N37 source quadrature, 32x64 pupil; no fullband or converged resolution qualification'}
O=RES/'v57_f5_m60m61m62_fibercenter_fixed_2d_extraction_N37_v2.json';O.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(O),'sha256':hashlib.sha256(O.read_bytes()).hexdigest().upper(),'holdout':hold_metrics,'branches':{m:{k:v for k,v in q.items() if k not in ('bin_centers_nm','profile_integrated_power','per_source_nodes')} for m,q in branch.items()},'combined_fwhm':out['equal_third_raw_branch_sum']['fwhm_nm'],'normalized_shape_fwhm':out['equal_normalized_branch_shape_mean']['fwhm_nm']},indent=2,ensure_ascii=False))
