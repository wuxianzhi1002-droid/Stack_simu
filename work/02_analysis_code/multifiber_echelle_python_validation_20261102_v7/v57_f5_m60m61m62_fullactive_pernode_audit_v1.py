"""Compare local masked windows to complete 8192x8192 active-array FFT integrals for f5/365.5nm/m60-62."""
from pathlib import Path
import json,hashlib,csv
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
OUT=BASE/'v7_three_order_array_audit_v1';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
orders={};allrows=[]
for m in (60,61,62):
 lp=BASE/f'corepsf_masked_band_v1/f5_365.5_m{m}_N37_p32x64_s0.5_w101/result.json'
 fp=BASE/f'fullfft_active_array_refine_v1/f5_365.5_m{m}_nall_fft4096_p32x64/result.json'
 l=json.loads(lp.read_text(encoding='utf-8'));f=json.loads(fp.read_text(encoding='utf-8'))
 assert l['source_success']==f['successful_nodes']==37
 for key in ('v57_zmx_sha256','v53_surface_table_sha256','v60_source_table_sha256','wavefront_code_sha256','fft_code_sha256'):
  assert l['input_sha256'][key]==f['input_sha256'][key],(m,key)
 lm={r['node']:r for r in l['source_meta']};fm={r['node']:r for r in f['per_source_results']};rr=[]
 for n in range(1,38):
  a=lm[n];b=fm[n];w=float(a['area_weight']);assert abs(w-float(b['area_weight']))<1e-14
  P=w*float(a['parseval_power']);L=float(a['clipped_window_power']);A=w*float(b['full_active_array_capture_power'])
  assert L<=A+1e-10,(m,n,L,A)
  row={'order':m,'node':n,'area_weight':w,'chief_x_mm':float(a['chief_xy_mm'][0]),'chief_y_mm':float(a['chief_xy_mm'][1]),'chief_inside_active_array':bool(b['inside_array_chief']),'parseval_weighted_power':P,'local_101_active_window_power':L,'local_window_fraction_node_parseval':float(a['clipped_fraction_source_parseval']),'full_active_array_power':A,'full_array_fraction_node_parseval':float(b['full_active_array_capture_fraction_of_fft']),'full_minus_local_power':A-L,'boundary_strip_fraction_node_parseval':float(b['fft_fraction_in_boundary_uncertainty_strip'])}
  rr.append(row);allrows.append(row)
 P=sum(r['parseval_weighted_power'] for r in rr);L=sum(r['local_101_active_window_power'] for r in rr);A=sum(r['full_active_array_power'] for r in rr)
 centerxy=l['chief_detector_xy_mm'] # this field is mislabeled; actual units micrometres by runner *1000
 cx,cy=float(centerxy[0])/1000,float(centerxy[1])/1000;node21=lm[21]['chief_xy_mm'];half=float(f['detector_active_square_half_width_mm'])
 orders[str(m)]={'local_result_sha256':sha(lp),'full_result_sha256':sha(fp),'N37_parseval_weighted_power':P,'local_101_active_window_absolute_power':L,'local_101_window_fraction_of_parseval':L/P,'full_array_active_intersection_absolute_power':A,'full_array_fraction_of_parseval':A/P,'full_minus_local_power':A-L,'full_minus_local_fraction_of_parseval':(A-L)/P,'boundary_strip_fraction_of_parseval':f['weighted_boundary_strip_fraction_of_parseval'],'local_subset_le_full_array_all_37_nodes':all(r['local_101_active_window_power']<=r['full_active_array_power']+1e-10 for r in rr),'center_binding':{'fiber_center_mm':l['fiber_center_mm'],'center_chief_xy_mm':[cx,cy],'center_chief_pixel_xy':l['center_pixel_index_xy'],'center_x_margin_um':(half-cx)*1000,'center_x_margin_px':(half-cx)*1000/0.009,'node21_chief_xy_mm':node21,'node21_x_margin_um':(half-float(node21[0]))*1000,'node21_x_margin_px':(half-float(node21[0]))*1000/0.009,'top_level_field_unit_erratum':'chief_detector_xy_mm is actually um; source_meta chief_xy_mm remains mm'},'FFT_metadata':f['fft_sampling'],'input_hashes_match':True}
  
extract=BASE/'v57_f5_m60m61m62_fibercenter_fixed_2d_extraction_N37_v2.json';e=json.loads(extract.read_text(encoding='utf-8'))
summary={'identity':'same-source per-node masked local window vs whole active detector array comparison, plus linked three-branch PCHIP extraction prototype','scope':{'fiber':5,'wavelength_nm':365.5,'orders':[60,61,62],'N37':True,'pupil':[32,64],'pixel_subsample_um':.5},'power_definitions':{'parseval':'sum(area_weight*per-node FFT total)','local_window':'per-node active-mask 101x101 pixel maps, absolute values already include core area weight','full_array':'per-node full FFT intensity sum for all propagated samples that project into detector-local [-36.864,+36.864]mm square, multiplied by area_weight','subset_expectation':'per-node local 101x101 valid pixels are subset of 8192x8192 active detector; all 111 order-node checks must satisfy local<=full'},'orders':orders,'unit_erratum':'In corepsf result top-level chief_detector_xy_mm stores micrometres (chief xy multiplied by 1000); source_meta chief_xy_mm is true mm. Audit applies only the needed top-level division by 1000.','three_order_extraction':{'result_sha256':sha(extract),'per_branch_fwhm_nm':{m:e['orders'][m]['fwhm_nm'] for m in e['orders']},'equal_third_raw_combination_fwhm_nm':e['equal_third_raw_branch_sum']['fwhm_nm'],'equal_normalized_shape_mean_fwhm_nm':e['equal_normalized_branch_shape_mean']['fwhm_nm'],'assumption':'equal order weights are an idealized extraction condition, not physical efficiencies'},'limitations':['m60–62 at one wavelength only','32x64 pupil and N37 spatial quadrature are not converged to <=0.001nm','no actual grating-order efficiency, QE, 2D crosstalk, mechanical obstruction or fullband coverage','full-array FFT=4096 finite sampling; boundary strip is diagnostic only']}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
with (OUT/'per_node.csv').open('w',newline='',encoding='utf-8') as q:
 wr=csv.DictWriter(q,fieldnames=list(allrows[0]));wr.writeheader();wr.writerows(allrows)
print(json.dumps({'summary_path':str(OUT/'summary.json'),'summary_sha256':sha(OUT/'summary.json'),'pernode_path':str(OUT/'per_node.csv'),'pernode_sha256':sha(OUT/'per_node.csv'),'orders':{m:{k:v for k,v in d.items() if k in ('N37_parseval_weighted_power','local_101_active_window_absolute_power','local_101_window_fraction_of_parseval','full_array_active_intersection_absolute_power','full_array_fraction_of_parseval','full_minus_local_power','local_subset_le_full_array_all_37_nodes')} for m,d in orders.items()},'combined_fwhm':summary['three_order_extraction']},indent=2,ensure_ascii=False))
