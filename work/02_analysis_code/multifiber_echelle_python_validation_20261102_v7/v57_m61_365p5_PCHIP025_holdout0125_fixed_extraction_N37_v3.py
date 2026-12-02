from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[3]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
GEOM=RES/'v57_fullband_geometry_refined_0p25nm.json'; CAL=RES/'v57_calibration_0p25nm_holdout_0p125.json'
PSF=RES/'corepsf_masked_band_v1/f5_365.5_m61_N37_p32x64_s0.5_w101/result.npz'; PSFJSON=PSF.with_name('result.json')
g=json.loads(GEOM.read_text(encoding='utf-8')); cal=json.loads(CAL.read_text(encoding='utf-8')); d=json.loads(PSFJSON.read_text(encoding='utf-8'));z=np.load(PSF)
FIBER,ORDER,LAM0=5,61,float(d['wavelength_nm']);PITCH=.009
rows=sorted([r for r in g['scan_rows'] if int(r['fiber'])==FIBER and int(r['order'])==ORDER and r.get('status')=='detector_plane' and r.get('inside_active_square')],key=lambda r:float(r['wavelength_nm']))
segments=[];seg=[]
for r in rows:
 if seg and float(r['wavelength_nm'])-float(seg[-1]['wavelength_nm'])>.251:segments.append(seg);seg=[]
 seg.append(r)
if seg:segments.append(seg)
seg=next(q for q in segments if float(q[0]['wavelength_nm'])<=LAM0<=float(q[-1]['wavelength_nm']))
la=np.array([float(r['wavelength_nm']) for r in seg]);xy=np.array([r['detector_xy_mm'] for r in seg]);px=PchipInterpolator(la,xy[:,0]);py=PchipInterpolator(la,xy[:,1]);cx=float(px(LAM0));cy=float(py(LAM0));dxy=np.array([px.derivative()(LAM0),py.derivative()(LAM0)]);disp=float(np.linalg.norm(dxy));dh=dxy/disp;nh=np.array([-dh[1],dh[0]])
# Independent direct 0.125 nm midpoint traces; never included as PCHIP knots.
hold=[r for r in cal['midpoint_direct_traces'] if int(r['fiber'])==FIBER and int(r['order'])==ORDER and r.get('status')=='detector_plane' and r.get('inside_active_square') and float(la[0])<=float(r['wavelength_nm'])<=float(la[-1])]
hlam=np.array([float(r['wavelength_nm']) for r in hold]);hxy=np.array([r['detector_xy_mm'] for r in hold]);pred=np.column_stack([px(hlam),py(hlam)]);err=(pred-hxy)*1000/PITCH;along=err@dh;cross=err@nh;eqnm=along/(disp*1000);local=np.abs(hlam-LAM0)<=.25
# Construct active wavelength intervals for each order and equal-weight partition of unity.
allrows=[r for r in g['scan_rows'] if int(r['fiber'])==FIBER and r.get('status')=='detector_plane' and r.get('inside_active_square')];by={}
for r in allrows:by.setdefault(int(r['order']),[]).append(float(r['wavelength_nm']))
intervals=[]
for m,vals in by.items():
 v=sorted(set(vals));gr=[];q=[]
 for x in v:
  if q and x-q[-1]>.251:gr.append(q);q=[]
  q.append(x)
 if q:gr.append(q)
 intervals.extend((m,float(t[0]),float(t[-1])) for t in gr)
# Full 101x101 active-mask pixel-integrated map, fixed half-aperture 50 pixels each axis.
ix=z['pixel_x_index'].astype(int);iy=z['pixel_y_index'].astype(int);origin=-36.864;xx=origin+(ix+.5)*PITCH;yy=origin+(iy+.5)*PITCH;PX,PY=np.meshgrid(xx,yy);I=z['pixel_map_active'].astype(float);active=z['active_mask'];sproj=(PX-cx)*dh[0]+(PY-cy)*dh[1];lam_pix=PchipInterpolator(np.array([px(t)*dh[0]+py(t)*dh[1] for t in la]),la)(sproj+cx*dh[0]+cy*dh[1]);
# Fixed 2-D aperture: existing 101x101 global detector pixels; fixed cross-dispersion half-width 450um.
tx=px(lam_pix);ty=py(lam_pix);crosspix=(PX-tx)*nh[0]+(PY-ty)*nh[1];use=active&(np.abs(crosspix)<=.450)
# A 9um detector pixel defines the fixed spectral sample interval; do not split its integrated power into arbitrarily narrow bins.
dlam=PITCH/disp;nmax=int(np.ceil(.12/dlam));k=np.arange(-nmax,nmax+1);centers=LAM0+k*dlam;edges=np.r_[centers[0]-.5*dlam,centers+.5*dlam];ids=np.floor((lam_pix[use]-LAM0)/dlam+.5).astype(int)+nmax;valid=(ids>=0)&(ids<len(centers));raw=np.bincount(ids[valid],weights=I[use][valid],minlength=len(centers));counts=np.zeros(len(centers),int)
for m,a,b in intervals:counts+=(centers>=a)&(centers<=b)
weights=np.where(counts>0,1/counts,0.);weighted=raw*weights

def fwhm(y,x):
 p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
metrics={'pixel_equivalent_spectral_sample_nm':float(dlam),'unweighted_m61_component_fwhm_nm':fwhm(raw,centers),'partition_weighted_m61_component_fwhm_nm':fwhm(weighted,centers),'peak_nm':float(centers[np.argmax(raw)]),'fixed_aperture_power':float(raw.sum()),'full_parseval_power_reference':float(d['total_parseval_power']),'capture_fraction_of_parseval':float(raw.sum()/d['total_parseval_power']),'cross_dispersion_half_width_um':450.,'active_aperture_pixels_used':int(use.sum()),'order_partition_weight_at_peak':float(weights[np.argmax(raw)]),'active_order_count_at_peak':int(counts[np.argmax(raw)])}
inputs={'geometry_sha256':hashlib.sha256(GEOM.read_bytes()).hexdigest().upper(),'calibration_holdout_sha256':hashlib.sha256(CAL.read_bytes()).hexdigest().upper(),'psf_npz_sha256':hashlib.sha256(PSF.read_bytes()).hexdigest().upper(),'psf_json_sha256':hashlib.sha256(PSFJSON.read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out={'identity':'v57 f5/m61/365.5nm N37 2D pixel-map fixed extraction','calibration':'PCHIP x(lambda),y(lambda) fit to every direct 0.25nm geometry node within contiguous active interval; independently tested at direct 0.125nm midpoint rows','calibration_interval_nm':[float(la[0]),float(la[-1])],'holdout_count':len(hlam),'holdout_xy_error_px':{'max':float(np.max(np.linalg.norm(err,axis=1))),'p99':float(np.quantile(np.linalg.norm(err,axis=1),.99)),'rms':float(np.sqrt(np.mean(np.sum(err*err,axis=1)) )),'max_abs_equivalent_wavelength_nm':float(np.max(np.abs(eqnm))),'local_365p5_pm0p25nm_max_xy_px':float(np.max(np.linalg.norm(err[local],axis=1))) if local.any() else None,'local_365p5_pm0p25nm_max_abs_eq_nm':float(np.max(np.abs(eqnm[local]))) if local.any() else None,'max_abs_cross_dispersion_px':float(np.max(np.abs(cross)))},'fixed_extraction':{'2d_array':'original 101x101 global detector pixel array with active detector mask; unnormalized intensity','dispersion_axis':'PCHIP local tangent at 365.5nm','cross_dispersion_half_width_um':450.,'spectral_bin_width_nm':float(dlam),'bin_rule':'one projected 9um pixel sample in dispersion; keep each pixel-integrated power intact, no delta-like arbitrary oversampling','order_partition':'equal active-branch partition of unity at each wavelength bin; only m61 image exists so report its weighted branch component only, not combined spectral response'},'metrics':metrics,'profile':{'lambda_center_nm':centers.tolist(),'m61_power':raw.tolist(),'m61_partition_weight':weights.tolist(),'active_order_count':counts.tolist(),'weighted_m61_power':weighted.tolist()},'inputs_sha256':inputs,'status':'local fixed-extraction numerical check only; source model is N37 and angular pupil 32x64, one wavelength/order; neighboring orders and fullband not qualified'}
outp=RES/'v57_m61_365p5_PCHIP025_holdout0125_fixed_extraction_N37_v3.json';outp.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(outp),'sha256':hashlib.sha256(outp.read_bytes()).hexdigest().upper(),'holds':len(hlam),'holdout_err':out['holdout_xy_error_px'],'metrics':metrics},indent=2))
