from pathlib import Path
import json,hashlib,numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
v6=RES/'v57_f5m61_unique_pixel_overlap_cross_strip_v6'/'NR32_NPHI256'/'pixel_chunk_ns1_000000_000256.npz'
v6dir=v6.parent; v7dir=RES/'v57_f5m61_unique_pixel_overlap_cross_strip_v7_full_array'/'NR32_NPHI256_FULL_ARRAY'
outdir=RES/'v57_f5m61_overlap_profile_audit_v1';outdir.mkdir(parents=True,exist_ok=True)
def load_chunks(d):
 r={}
 for fn in sorted(d.glob('pixel_chunk_ns1_*.npz')):
  with np.load(fn) as z:
   for pix,val in zip(z['pixels'],z['intensity_samples'][:,0]): r[(int(pix[0]),int(pix[1]))]=float(val)
 return r
a=load_chunks(v6dir); b=load_chunks(v7dir); common=sorted(set(a)&set(b)); av=np.array([a[p] for p in common]);bv=np.array([b[p] for p in common]);delta=bv-av
p6=json.loads((RES/'v57_f5m61_unique_pixel_overlap_cross_strip_v6'/'NR32_NPHI256'/'profile_ns1.json').read_text());p7=json.loads((v7dir/'profile_ns1.json').read_text());g6=json.loads((RES/'v57_f5m61_unique_pixel_overlap_cross_strip_v6'/'geometry.json').read_text());g7=json.loads((RES/'v57_f5m61_unique_pixel_overlap_cross_strip_v7_full_array'/'geometry.json').read_text())
x6=np.array(g6['dispersion_bins_um']);x7=np.array(g7['dispersion_bins_um']);y6=np.array(p6['profile_raw_area_integral']);y7=np.array(p7['profile_raw_area_integral']);sel=(x6>=-4995)&(x6<=4995);y7on=np.interp(x6[sel],x7,y7)
relprof=(y7on-y6[sel])/np.maximum(np.abs(y6[sel]),1.)
summary={'identity':'v6 vs v7 same-input exact pixel-center RS intensity and near-identical local profile audit','v6_pixel_count':len(a),'v7_pixel_count':len(b),'common_pixels':len(common),'pixel_intensity_abs_diff_max':float(np.max(np.abs(delta))),'pixel_intensity_rel_diff_max':float(np.max(np.abs(delta)/np.maximum(np.abs(av),1e-30))),'pixel_intensity_rel_diff_rms':float(np.sqrt(np.mean((delta/np.maximum(np.abs(av),1e-30))**2))),'v6_sbin_count_in_overlap':int(sel.sum()),'profile_v6_sum_overlap':float(y6[sel].sum()),'profile_v7_sum_interp_overlap':float(y7on.sum()),'profile_relative_diff_rms':float(np.sqrt(np.mean(relprof**2))),'profile_relative_diff_max':float(np.max(np.abs(relprof))),'v6_peak_s_um':p6['global_peak_bin_um'],'v7_peak_s_um':p7['global_peak_bin_um'],'v6_integral':p6['integrated_area_intensity_sum'],'v7_integral':p7['integrated_area_intensity_sum'],'v7_range_fwhm_nm':p7['fwhm_nm'],'v7_q':p7['profile_quantile_um']}
p=outdir/'overlap_audit.json';p.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2));print('sha256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
