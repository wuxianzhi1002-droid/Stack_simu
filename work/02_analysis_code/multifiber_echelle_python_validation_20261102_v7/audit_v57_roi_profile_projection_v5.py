from __future__ import annotations
from pathlib import Path
import datetime,hashlib,json
import numpy as np
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
P101=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json'
P201=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/result.json'
OUT=RES/'v57_fullcore_roi_profile_projection_audit_v5'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def crossings(x,y,corrected):
 x=np.asarray(x,float);y=np.asarray(y,float);order=np.argsort(x);x=x[order];y=y[order]
 peak=int(np.argmax(y));h=float(y[peak]/2);left=[];right=[]
 for i in range(peak):
  if y[i]<h<=y[i+1]:
   xl=x[i]+(h-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i]);left.append(float(xl))
 for i in range(peak,len(y)-1):
  if y[i]>=h>y[i+1]:
   if corrected: xr=x[i]+(h-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])
   else: xr=x[i]+(y[i]-h)*(x[i+1]-x[i])/(y[i+1]-y[i])
   right.append(float(xr))
 L=left[-1] if left else None;R=right[0] if right else None
 return {'peak_bin_um':float(x[peak]),'peak_value':float(y[peak]),'half':h,'all_left_crossings_um':left,'all_right_crossings_um':right,'nearest_left_um':L,'nearest_right_um':R,'fwhm_um':None if L is None or R is None or (corrected and R<=L) else (R-L if corrected else None if R<=L else R-L)}
def main():
 a=json.loads(P101.read_text(encoding='utf-8'));b=json.loads(P201.read_text(encoding='utf-8'));A=np.asarray(a['weighted_fullcore_pixel_map'],float);B=np.asarray(b['weighted_fullcore_pixel_map'],float);ma=a['metadata'];mb=b['metadata']
 if not(a.get('n_completed')==a.get('total_nodes')==37 and b.get('n_completed')==b.get('total_nodes')==37):raise RuntimeError('require both P101/P201 full 37-node maps')
 if A.shape!=(101,101) or B.shape!=(201,201):raise RuntimeError(f'bad map shapes {A.shape} {B.shape}')
 ix0=int(ma['pixel_center_indices']['ix0']);iy0=int(ma['pixel_center_indices']['iy0']);pitch=float(ma['pixel_pitch_um'])/1000;dhat=np.asarray(ma['dispersion_vector_local'],float);dhat/=np.linalg.norm(dhat)
 crosshat=np.array([-dhat[1],dhat[0]]);center=np.array([-36.864+(ix0+.5)*.009,-36.864+(iy0+.5)*.009],float)
 inner=B[50:151,50:151];diff=np.abs(inner-A);rel=diff/np.maximum(np.abs(A),1e-30)
 # Keep the same 101 physical detector columns and vary only the cross-dispersion rows.
 profiles=[];edges=np.arange(-2000.,2000.+9.,9.);xc=(edges[:-1]+edges[1:])/2;use=(xc>=-1500)&(xc<=1500)
 for nrows in (31,51,101,151,201):
  h=nrows//2;r0=100-h;r1=r0+nrows;cols=slice(50,151);pix=B[r0:r1,cols]
  yy,xx=np.mgrid[r0:r1,50:151]
  ix=ix0+(xx.ravel()-100);iy=iy0+(yy.ravel()-100)
  xy=np.column_stack((-36.864+(ix+.5)*.009,-36.864+(iy+.5)*.009))
  disp=((xy-center)@dhat)*1000.;cross=((xy-center)@crosshat)*1000.
  # A fixed detector-coordinate projection grid and fixed 101-column corridor.
  prof=np.histogram(disp,bins=edges,weights=pix.ravel()*81.)[0][use]
  x=xc[use]
  profiles.append({'cross_dispersion_rows':nrows,'nominal_half_width_um':nrows*9/2,'fraction_of_p201_crop_power':float(pix.sum()/B.sum()),'edge_row_fraction':float((pix[0].sum()+pix[-1].sum())/max(pix.sum(),1e-300)),'profile_sum':float(prof.sum()),'legacy_crossings':crossings(x,prof,False),'corrected_crossings':crossings(x,prof,True)})
 def original(M,size):
  hh=size//2;xs=np.arange(ix0-hh,ix0+hh+1);ys=np.arange(iy0-hh,iy0+hh+1);px=-36.864+(xs+.5)*.009;py=-36.864+(ys+.5)*.009;XX,YY=np.meshgrid(px,py);xy=np.column_stack((XX.ravel(),YY.ravel()));pr=((xy-center)@dhat)*1000.;ed=np.arange(pr.min()-4.5,pr.max()+13.5,9);prof=np.histogram(pr,bins=ed,weights=M.ravel()*81.)[0];xx=(ed[:-1]+ed[1:])/2
  return {'legacy':crossings(xx,prof,False),'corrected':crossings(xx,prof,True)}
 result={'identity':'v57 365.5nm m61 f5 full-core ROI and cross-strip projection audit v5; corrected result-count gate and axis center from fixed detector pixel indices and right half-height crossing; candidate extraction diagnostic only','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'inputs':{'p101_sha256':sha(P101),'p201_sha256':sha(P201),'n_core_nodes_each':[a['n_completed'],b['n_completed']]},'pixel_map_overlap':{'p101_shape':list(A.shape),'p201_shape':list(B.shape),'p201_center_crop_sha_comparison':'array_equal','identical_bitwise':bool(np.array_equal(A,inner)),'max_abs_difference':float(diff.max()),'max_relative_difference':float(rel.max())},'dispersion_um_per_nm':ma['dispersion_um_per_nm'],'original_roi_profiles':{'p101':original(A,101),'p201':original(B,201)},'fixed_grid':{'pitch_um':9,'dispersion_columns':101,'cross_dispersion_rows':[31,51,101,151,201],'dispersion_extent_um':[-1500,1500],'row_centers_fixed':True,'dispersion_vector':ma['dispersion_vector_local'],'cross_dispersion_vector':[float(x) for x in crosshat]},'cross_strip_results':profiles,'interpretation':'The previous audit v1 used an incorrect sign in the right half-height interpolation on increasing projected coordinates. V2 preserves both legacy and corrected crossings. The corrected results should be used for profile-width diagnostics; the crop/strip still does not define a frozen instrument extraction operator.' ,'limitations':['Pixel-area response map is full 37-node source integration at one wavelength/order/fiber only.','Each ROI/strip is a different aperture operator; widths cannot be substituted for the taskbook frozen W90 extraction result.','Crossing correction does not cure spatial-window truncation or establish FWHM convergence against the full detector.','No fullband coverage, continuous-domain bound, diffraction efficiencies, coatings, QE, or physical solid bodies.']}
 OUT.mkdir(parents=True,exist_ok=True);out=OUT/'result.json';out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps({'output':str(out.relative_to(ROOT)),'sha256':sha(out),'inner_maps_identical':result['pixel_map_overlap']['identical_bitwise'],'corrected_fwhm_um':[r['corrected_crossings']['fwhm_um'] for r in profiles],'power_fraction':[r['fraction_of_p201_crop_power'] for r in profiles],'p101_corrected_fwhm':result['original_roi_profiles']['p101']['corrected']['fwhm_um'],'p201_corrected_fwhm':result['original_roi_profiles']['p201']['corrected']['fwhm_um']},indent=2))
if __name__=='__main__':main()
