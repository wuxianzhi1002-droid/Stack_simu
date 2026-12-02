from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[3]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
GEOM=RES/'v57_fullband_geometry_refined_0p25nm.json'
PSF=RES/'corepsf_masked_band_v1/f5_365.5_m61_N37_p32x64_s0.5_w101/result.npz'
PSFJSON=PSF.with_name('result.json')
geom=json.loads(GEOM.read_text(encoding='utf-8'));d=json.loads(PSFJSON.read_text(encoding='utf-8'));z=np.load(PSF)
rows=[r for r in geom['scan_rows'] if int(r['fiber'])==5 and int(r['order'])==61 and r.get('status')=='detector_plane' and r.get('inside_active_square')]
rows.sort(key=lambda r:float(r['wavelength_nm']))
groups=[];g=[]
for r in rows:
 if g and float(r['wavelength_nm'])-float(g[-1]['wavelength_nm'])>.251:groups.append(g);g=[]
 g.append(r)
if g:groups.append(g)
lam0=float(d['wavelength_nm']);seg=next(g for g in groups if float(g[0]['wavelength_nm'])<=lam0<=float(g[-1]['wavelength_nm']))
lam=np.array([float(r['wavelength_nm']) for r in seg]);xy=np.array([r['detector_xy_mm'] for r in seg]);a,b=lam[0],lam[-1]
knots=np.unique(np.r_[a,np.arange(np.ceil(a/5)*5,np.floor(b/5)*5+.001,5),b]);kxy=np.column_stack([np.interp(knots,lam,xy[:,j]) for j in range(2)])
# knots above are taken from the frozen direct 0.25 nm geometry table
mapx=PchipInterpolator(knots,kxy[:,0]);mapy=PchipInterpolator(knots,kxy[:,1]);direct=PchipInterpolator(lam,xy,axis=0)
hold=~np.isin(np.round(lam,8),np.round(knots,8));pred=np.column_stack([mapx(lam[hold]),mapy(lam[hold])]);errpx=np.linalg.norm((pred-xy[hold])*1000/9,axis=1)
# local tangent on the fixed PCHIP centerline and invert projected dispersion coordinate
D=mapx.derivative()(lam0),mapy.derivative()(lam0);dh=np.array(D,float);dh/=np.linalg.norm(dh);nh=np.array([-dh[1],dh[0]])
s_curve=xy@dh
if np.all(np.diff(s_curve)>0): inv=PchipInterpolator(s_curve,lam)
elif np.all(np.diff(s_curve)<0): inv=PchipInterpolator(s_curve[::-1],lam[::-1])
else: raise RuntimeError('calibration projection is not monotone on chosen branch segment')
ix=z['pixel_x_index'].astype(int);iy=z['pixel_y_index'].astype(int);pitch=.009;origin=-36.864
px=origin+(ix+.5)*pitch;py=origin+(iy+.5)*pitch;PX,PY=np.meshgrid(px,py);XY=np.stack([PX,PY],axis=-1)
I=z['pixel_map_active'].astype(float);active=z['active_mask'];sproj=PX*dh[0]+PY*dh[1];lam_pix=inv(sproj)
trace_xy=np.column_stack([mapx(lam_pix.ravel()),mapy(lam_pix.ravel())]).reshape(PX.shape+(2,));cross=np.sum((XY-trace_xy)*nh,axis=-1)
# Fixed extraction: existing active-mask 101x101 detector aperture and +/-50-pixel cross-dispersion half-width.
use=active & (np.abs(cross)<=.450)
# Build branch-interval list from direct centerline scan; equal active-order partition of unity per wavelength.
allrows=[r for r in geom['scan_rows'] if int(r['fiber'])==5 and r.get('status')=='detector_plane' and r.get('inside_active_square')]
by={}
for r in allrows:by.setdefault(int(r['order']),[]).append(float(r['wavelength_nm']))
intervals=[]
for m,vals in by.items():
 vals=sorted(set(vals));gg=[];q=[]
 for x in vals:
  if q and x-q[-1]>.251:gg.append(q);q=[]
  q.append(x)
 if q:gg.append(q)
 intervals.extend((m,float(x[0]),float(x[-1])) for x in gg)
# For this single-order image, keep its partition weight; other overlapping branch images are not present here.
wl=np.arange(lam0-.12,lam0+.1200001,.0005);counts=np.zeros(len(wl),int)
for m,lo,hi in intervals:counts+=(wl>=lo)&(wl<=hi)
order_weight=np.where(counts>0,1/counts,0.0)
profiles=[];metrics=[]
for dw in (.001,.0005,.00025):
 edges=np.arange(lam0-.12,lam0+.1200001+dw,dw);cent=(edges[:-1]+edges[1:])/2
 ids=np.digitize(lam_pix[use],edges)-1;ok=(ids>=0)&(ids<len(cent));prof=np.bincount(ids[ok],weights=I[use][ok],minlength=len(cent))
 # partition weight for m61 is one over all active order branches at each output bin
 cnt=np.zeros(len(cent),int)
 for m,lo,hi in intervals:cnt+=(cent>=lo)&(cent<=hi)
 w=np.where(cnt>0,1/cnt,0.0);weighted=prof*w
 def fwhm(y,x):
  p=int(np.argmax(y));h=y[p]/2;L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
  if L is None or R is None:return None
  xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
 fw=fwhm(prof,cent);fww=fwhm(weighted,cent)
 metrics.append({'wavelength_bin_nm':dw,'unweighted_order_component_fwhm_nm':fw,'partition_weighted_component_fwhm_nm':fww,'peak_nm':float(cent[int(np.argmax(prof))]),'capture_power_in_fixed_aperture':float(prof.sum()),'cross_dispersion_window_pixels':100,'mapped_pixel_count':int(use.sum()),'partition_weight_at_peak':float(w[int(np.argmax(prof))])})
 profiles.append({'bin_center_nm':cent.tolist(),'power':prof.tolist(),'partition_weighted_power':weighted.tolist(),'order_count':cnt.tolist()})
# raw geometry mapping residual within 5nm calibration. Include global and +/-0.2nm around the candidate.
loc=np.abs(lam[hold]-lam0)<=.2
inputs={'geometry_sha256':hashlib.sha256(GEOM.read_bytes()).hexdigest().upper(),'psf_npz_sha256':hashlib.sha256(PSF.read_bytes()).hexdigest().upper(),'psf_json_sha256':hashlib.sha256(PSFJSON.read_bytes()).hexdigest().upper(),'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
out={'identity':'v57 f5/m61/365.5nm N37 finite-core 2D pixel-image re-extraction','calibration':'PCHIP x(lambda),y(lambda), knots every 5nm plus contiguous-segment endpoints from direct 0.25nm geometric table; all intervening direct 0.25nm values are held out','calibration_segment_nm':[float(a),float(b)],'calibration_knots_nm':knots.tolist(),'holdout_xy_error_px_max':float(errpx.max()),'holdout_xy_error_px_p99':float(np.quantile(errpx,.99)),'holdout_xy_error_px_rms':float(np.sqrt(np.mean(errpx**2))),'candidate_local_holdout_max_xy_px':float(errpx[loc].max()) if loc.any() else None,'holdout_count':int(hold.sum()),'local_holdout_count':int(loc.sum()),'mapping':'invert PCHIP of centerline projected dispersion coordinate; assign each active pixel by projected wavelength; cross-dispersion correction measured against PCHIP centerline','fixed_extraction':{'pixel_array':'existing 101x101 global detector pixel patch with active-array mask; no renormalization','cross_dispersion_half_width_um':450.0,'branch_partition':'for this single branch image, each active order interval has raw weight 1 and active weights are normalized to sum one at every wavelength; other order images unavailable, so only m61 weighted component is reported','spatial_flux_is_not_order_efficiency':True},'metrics':metrics,'profiles':profiles,'inputs_sha256':inputs,'status':'L2 local extraction-map check only; one fiber, one order, one wavelength image; not full-band qualification'}
outp=RES/'v57_m61_365p5_PCHIP5nm_fixed_extraction_N37_v2.json';outp.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(outp),'sha256':hashlib.sha256(outp.read_bytes()).hexdigest().upper(),'segment':[a,b],'knots':knots.tolist(),'holdout_max':out['holdout_xy_error_px_max'],'holdout_p99':out['holdout_xy_error_px_p99'],'local_max':out['candidate_local_holdout_max_xy_px'],'metrics':metrics},indent=2))
