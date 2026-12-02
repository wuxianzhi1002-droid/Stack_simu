"""Audit same-source N37 local-window vs whole-active-array v57 f5/m60/365.5nm power."""
from pathlib import Path
import json,hashlib,csv
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
LP=BASE/'corepsf_masked_band_v1/f5_365.5_m60_N37_p32x64_s0.5_w101/result.json'
FP=BASE/'fullfft_active_array_refine_v1/f5_365.5_m60_nall_fft4096_p32x64/result.json'
OUT=BASE/'v7_source_node_array_audit_v3';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
l=json.loads(LP.read_text(encoding='utf-8'));f=json.loads(FP.read_text(encoding='utf-8'))
assert (l['fiber'],l['wavelength_nm'],l['order'],l['source_success'])==(f['fiber'],f['wavelength_nm'],f['order'],f['successful_nodes'])
assert l['source_success']==37
for k1,k2 in [('v57_zmx_sha256','v57_zmx_sha256'),('v60_source_table_sha256','v60_source_table_sha256'),('wavefront_code_sha256','wavefront_code_sha256'),('fft_code_sha256','fft_code_sha256')]: assert l['input_sha256'][k1]==f['input_sha256'][k2],k1
lm={x['node']:x for x in l['source_meta']};fm={x['node']:x for x in f['per_source_results']};rows=[]
for n in sorted(lm):
 a,b=lm[n],fm[n];w=float(a['area_weight']);assert abs(w-float(b['area_weight']))<1e-14
 P=w*float(a['parseval_power']);L=float(a['clipped_window_power']);A=w*float(b['full_active_array_capture_power'])
 assert L<=A+1e-10, (n,L,A)
 # Stored core chief_detector_xy_mm is actually micrometres (the runner multiplies chief xy by 1000 before writing).
 cx_mm,cy_mm=map(float,a['chief_xy_mm'])
 rows.append({'node':n,'area_weight':w,'chief_x_mm':cx_mm,'chief_y_mm':cy_mm,'chief_inside_array':bool(b['inside_array_chief']),'parseval_power_weighted':P,'local_101_window_power_weighted':L,'local_101_window_fraction_of_node_parseval':float(a['clipped_fraction_source_parseval']),'full_active_array_power_weighted':A,'full_active_array_fraction_of_node_parseval':float(b['full_active_array_capture_fraction_of_fft']),'local_subset_le_full_array_delta_power':A-L,'local_minus_full_array_fraction_total_parseval':(L-A)})
P=sum(r['parseval_power_weighted'] for r in rows);L=sum(r['local_101_window_power_weighted'] for r in rows);A=sum(r['full_active_array_power_weighted'] for r in rows)
h=l['center_pixel_index_xy'];# image center x was also stored in micrometres under a name ending _mm
center_x_mm=float(l['chief_detector_xy_mm'][0])/1000;center_y_mm=float(l['chief_detector_xy_mm'][1])/1000
node21=rows[20]
summary={'identity':'same-source node-by-node power subset audit; local 101x101 active detector pixel window vs whole 8192x8192 active square intersection','scope':{'fiber':l['fiber'],'wavelength_nm':l['wavelength_nm'],'order':l['order'],'source_nodes':37},
 'definitions':{'parseval_weighted_power':'sum over the 37 source nodes of area_weight * each node untruncated FFT/Parseval total','local_window_absolute_power':'sum of per-node clipped 101x101 pixel map, already weighted by source area_weight; not a fraction','local_window_fraction_of_parseval':'local_window_absolute_power / parseval_weighted_power','full_array_absolute_power':'sum over nodes area_weight * full FFT intensity integrated over all FFT sample cells projecting within detector-local x,y in [-36.864,+36.864]mm','full_array_fraction_of_parseval':'full_array_absolute_power / parseval_weighted_power'},
 'totals':{'parseval_weighted_power':P,'local_window_absolute_power':L,'local_window_fraction_of_parseval':L/P,'full_array_absolute_power':A,'full_array_fraction_of_parseval':A/P,'whole_array_minus_local_window_absolute_power':A-L,'whole_array_minus_local_window_fraction_of_parseval':(A-L)/P},
 'subset_check':{'all_37_nodes_local_window_power_le_full_array_power':all(r['local_101_window_power_weighted']<=r['full_active_array_power_weighted']+1e-10 for r in rows),'strictly_positive_complement_nodes':sum(r['local_subset_le_full_array_delta_power']>1e-12 for r in rows),'notes':'Local active pixels are a subset of the full active detector. Per-node and aggregate absolute powers satisfy this inclusion.'},
 'unit_erratum':{'top_level_field_name_in_core_result':'chief_detector_xy_mm','top_level_actual_stored_unit':'micrometre','source_meta_field_name':'chief_xy_mm','source_meta_actual_stored_unit':'mm','reason':'runner writes top-level center_xy after multiplying by 1000 but source_meta chief is written directly in mm','converted_fiber_center_chief_mm':[center_x_mm,center_y_mm],'fiber_center_global_pixel_index_xy':h,'fiber_center_chief_inside_array':bool(0<=h[0]<8192 and 0<=h[1]<8192),'detector_half_width_mm':float(f['detector_active_square_half_width_mm']),'fiber_center_x_margin_um':(float(f['detector_active_square_half_width_mm'])-center_x_mm)*1000,'fiber_center_x_margin_pixels':(float(f['detector_active_square_half_width_mm'])-center_x_mm)*1000/9,'node21_chief_mm':[node21['chief_x_mm'],node21['chief_y_mm']],'node21_chief_inside_array':node21['chief_inside_array'],'node21_x_margin_um':(float(f['detector_active_square_half_width_mm'])-node21['chief_x_mm'])*1000,'node21_x_margin_pixels':(float(f['detector_active_square_half_width_mm'])-node21['chief_x_mm'])*1000/9},
 'inputs':{'local_result_sha256':sha(LP),'full_array_result_sha256':sha(FP),'local_runner_sha256':l['input_sha256']['runner_sha256'],'full_array_runner_sha256':f['input_sha256']['runner_sha256'],'zmx_sha256':l['input_sha256']['v57_zmx_sha256'],'source_table_sha256':l['input_sha256']['v60_source_table_sha256'],'wavefront_sha256':l['input_sha256']['wavefront_code_sha256'],'fft_sha256':l['input_sha256']['fft_code_sha256'],'input_code_hashes_match':True},
 'limitations':['m60 only in this audit; m61 and m62 whole-array scans are separate pending calculations','whole-array plane uses FFT-N=4096 and finite pupil-propagation field; boundary-strip fraction is a discretization sensitivity, not a complete uncertainty bound','no grating efficiency, detector QE, physical housing or order-selection validation']}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
with (OUT/'per_node.csv').open('w',newline='',encoding='utf-8') as q:
 wr=csv.DictWriter(q,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
print(json.dumps({'summary':str(OUT/'summary.json'),'summary_sha256':sha(OUT/'summary.json'),'per_node':str(OUT/'per_node.csv'),'per_node_sha256':sha(OUT/'per_node.csv'),'totals':summary['totals'],'subset_check':summary['subset_check'],'unit_erratum':summary['unit_erratum']},indent=2,ensure_ascii=False))
