from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'; CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
P101=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json'; P201=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/result.json'; OUT=RES/'v57_fullcore_roi_profile_projection_audit_v1';OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def crossings(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);p=int(np.argmax(y));h=y[p]/2;left=[];right=[]
 for i in range(p):
  if y[i]<h<=y[i+1]:left.append(float(x[i]+(h-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])))
 for i in range(p,len(y)-1):
  if y[i]>=h>y[i+1]:right.append(float(x[i]+(y[i]-h)*(x[i+1]-x[i])/(y[i+1]-y[i])))
 L=left[-1] if left else None;R=right[0] if right else None
 return {'peak_bin_um':float(x[p]),'peak_value':float(y[p]),'half':float(h),'left_crossings_um':left,'right_crossings_um':right,'nearest_left_um':L,'nearest_right_um':R,'nearest_fwhm_um':None if L is None or R is None else R-L}
a=json.loads(P101.read_text(encoding='utf-8'));b=json.loads(P201.read_text(encoding='utf-8'));A=np.asarray(a['weighted_fullcore_pixel_map'],float);B=np.asarray(b['weighted_fullcore_pixel_map'],float);ma=a['metadata'];mb=b['metadata']
assert ma['pixel_center_indices']==mb['pixel_center_indices'];assert ma['dispersion_vector_local']==mb['dispersion_vector_local'];assert A.shape==(101,101) and B.shape==(201,201)
core=B[50:151,50:151];diff=np.abs(core-A);rel=diff/np.maximum(np.abs(A),1e-30)
# Define one fixed global pixel-projection grid for all ROI and strip comparisons.
ix0=int(ma['pixel_center_indices']['ix0']);iy0=int(ma['pixel_center_indices']['iy0']);pitch=.009;dhat=np.asarray(ma['dispersion_vector_local'],float);dhat/=np.linalg.norm(dhat);center=np.array([-36.864+(ix0+.5)*pitch,-36.864+(iy0+.5)*pitch]);
ix=np.arange(ix0-100,ix0+101);iy=np.arange(iy0-100,iy0+101);px=-36.864+(ix+.5)*pitch;py=-36.864+(iy+.5)*pitch;XX,YY=np.meshgrid(px,py);proj=((np.column_stack((XX.ravel(),YY.ravel()))-center)@dhat)*1000
# Pixel grid bins fixed independent of ROI, ±2mm projected range.
edges=np.arange(-2000.0,2000.0+9.0,9.0);xc=(edges[:-1]+edges[1:])/2
# Hold the same 101 dispersion-axis columns, vary only the cross-dispersion strip rows.
profiles=[]
for rows in (31,51,101,151,201):
 h=rows//2; r0=100-h;r1=r0+rows
 cols=slice(50,151); pix=B[r0:r1,cols]; yy,xx=np.mgrid[r0:r1,50:151]; xy=np.column_stack(((-36.864+(ix0+(xx.ravel()-100)+.5)*pitch),(-36.864+(iy0+(yy.ravel()-100)+.5)*pitch)));xp=((xy-center)@dhat)*1000
 prof=np.histogram(xp,bins=edges,weights=pix.ravel()*81.0)[0];use=(xc>=-1500)&(xc<=1500); prof=prof[use];xxu=xc[use]
 profiles.append({'cross_dispersion_rows':rows,'sensor_strip_half_um':rows*pitch*500,'total_integrated_power_relative_to_201_all':float(pix.sum()/B.sum()),'profile_sum':float(prof.sum()),'fwhm':crossings(xxu,prof),'edge_row_fraction':float((pix[0].sum()+pix[-1].sum())/max(pix.sum(),1e-300))})
# Reproduce saved independent-ROI estimator with each ROI's original min-based bins.
def original_profile(M,size):
 half=size//2; xind=np.arange(ix0-half,ix0+half+1); yind=np.arange(iy0-half,iy0+half+1);px=-36.864+(xind+.5)*pitch;py=-36.864+(yind+.5)*pitch;XX,YY=np.meshgrid(px,py);pr=((np.column_stack((XX.ravel(),YY.ravel()))-center)@dhat)*1000;edges0=np.arange(pr.min()-4.5,pr.max()+13.5,9);prof=np.histogram(pr,bins=edges0,weights=M.ravel()*81)[0];xx0=(edges0[:-1]+edges0[1:])/2;return crossings(xx0,prof)
summary={'identity':'read-only same-coordinate ROI/cross-strip profile audit for existing v6 p101 and p201 outputs','inputs':{'p101_sha256':sha(P101),'p201_sha256':sha(P201)},'center_pixel_indices':ma['pixel_center_indices'],'dispersion_vector':ma['dispersion_vector_local'],'dispersion_scale_um_per_nm':ma['dispersion_um_per_nm'],'common_inner_101x101_pixel_map':{'max_abs_difference':float(diff.max()),'max_relative_difference':float(rel.max()),'identical_bitwise':bool(np.array_equal(A,core))},'original_profiles_recomputed':{'p101':original_profile(A,101),'p201':original_profile(B,201)},'fixed_axis_grid':{'pixel_pitch_um':9,'cross_strip_columns':101,'dispersion_bins_um':9,'dispersion_axis_extent_um':[-1500,1500],'rows_centered_on_same_sensor_coordinate':True},'cross_strip_sequence':profiles,'interpretation':'The p101/p201 saved maps share an identical central 101x101 pixel region. Varying ROI/strip changes summed profile because it adds distinct cross-dispersion rows and different dispersion-projection samples; resulting widths are aperture-dependent diagnostics, not a converged instrument FWHM. Use a calibrated/frozen extraction window and fixed source/profile definition for scientific comparison.'}
out=OUT/'result.json';out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(out),'sha256':sha(out),'inner_equal':summary['common_inner_101x101_pixel_map']['identical_bitwise'],'profiles':[{'rows':r['cross_dispersion_rows'],'fwhm_um':r['fwhm']['nearest_fwhm_um'],'peak_um':r['fwhm']['peak_bin_um'],'edge':r['edge_row_fraction']} for r in profiles]},ensure_ascii=False),flush=True)
