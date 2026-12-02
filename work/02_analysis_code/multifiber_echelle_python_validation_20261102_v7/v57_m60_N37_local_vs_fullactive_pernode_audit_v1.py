"""Audit N37 per-node detector-window and full-active-array power for v57 f5/m60/365.5nm."""
from pathlib import Path
import json, hashlib, csv
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
LOCAL=BASE/'corepsf_masked_band_v1/f5_365.5_m60_N37_p32x64_s0.5_w101/result.json'
FULL=BASE/'fullfft_active_array_refine_v1/f5_365.5_m60_nall_fft4096_p32x64/result.json'
OUT=BASE/'v7_source_node_array_audit_v1'
OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
l=json.loads(LOCAL.read_text(encoding='utf-8')); f=json.loads(FULL.read_text(encoding='utf-8'))
assert l['wavelength_nm']==f['wavelength_nm'] and l['order']==f['order'] and l['fiber']==f['fiber']
assert l['source_success']==f['successful_nodes']==37
assert l['input_sha256']['v57_zmx_sha256']==f['input_sha256']['v57_zmx_sha256']
assert l['input_sha256']['v60_source_table_sha256']==f['input_sha256']['v60_source_table_sha256']
assert l['input_sha256']['wavefront_code_sha256']==f['input_sha256']['wavefront_code_sha256']
assert l['input_sha256']['fft_code_sha256']==f['input_sha256']['fft_code_sha256']
lm={r['node']:r for r in l['source_meta']}; fm={r['node']:r for r in f['per_source_results']}
rows=[]
for i in sorted(lm):
 a,b=lm[i],fm[i]; w=a['area_weight']; assert abs(w-b['area_weight'])<1e-12
 parseval=w*a['parseval_power']; local=a['clipped_window_power']; active=w*b['full_active_array_capture_power']
 rows.append({'node':i,'area_weight':w,'chief_x_mm':a['chief_xy_mm'][0],'chief_y_mm':a['chief_xy_mm'][1],
  'chief_inside_array':b['inside_array_chief'],'parseval_weighted_power':parseval,
  'local_101_window_active_power_weighted':local,'local_fraction_of_node_parseval':a['clipped_fraction_source_parseval'],
  'full_array_active_power_weighted':active,'full_array_fraction_of_node_parseval':b['full_active_array_capture_fraction_of_fft'],
  'local_window_minus_full_array_power_weighted':local-active,
  'edge_strip_fraction_of_node_parseval':b['fft_fraction_in_boundary_uncertainty_strip']})
summary={'identity':'same-source per-node comparison of masked local 101x101 pixel-window power vs whole 8192x8192 active-array projected FFT-plane intersection',
 'fiber':l['fiber'],'wavelength_nm':l['wavelength_nm'],'order':l['order'],'nodes':len(rows),
 'local_pixel_window':{'shape_px':l['valid_patch_shape_px'],'global_center_pixel_xy':l['center_pixel_index_xy'],'definition':'101x101 around the finite-core physical fiber-center chief; global pixel mask ix,iy in [0,8191]; absolute weights retained, no renormalization'},
 'whole_array':{'active_square_mm':[-f['detector_active_square_half_width_mm'],f['detector_active_square_half_width_mm']],'fft_n':f['requested_fft_n'],'fft_sampling':f['fft_sampling'],'definition':f['integration']},
 'weighted_totals':{'parseval':sum(r['parseval_weighted_power'] for r in rows),'local_101_active_window':sum(r['local_101_window_active_power_weighted'] for r in rows),'local_fraction_parseval':sum(r['local_101_window_active_power_weighted'] for r in rows)/sum(r['parseval_weighted_power'] for r in rows),'full_array_active_intersection':sum(r['full_array_active_power_weighted'] for r in rows),'full_array_fraction_parseval':sum(r['full_array_active_power_weighted'] for r in rows)/sum(r['parseval_weighted_power'] for r in rows),'window_minus_full_array':sum(r['local_window_minus_full_array_power_weighted'] for r in rows)},
 'source_center_vs_node21':{'fiber_center_mm':l['fiber_center_mm'],'m60_center_chief_mm':l['chief_detector_xy_mm'],'node21_chief_mm':lm[21]['chief_xy_mm'],'detector_halfwidth_mm':f['detector_active_square_half_width_mm'],'pixel_pitch_mm':f['pixel_pitch_mm'],'center_x_margin_um':(f['detector_active_square_half_width_mm']-l['chief_detector_xy_mm'][0])*1000,'node21_x_margin_um':(f['detector_active_square_half_width_mm']-lm[21]['chief_xy_mm'][0])*1000},
 'input_sha256':{'local_result':sha(LOCAL),'full_result':sha(FULL),'local_runner':l['input_sha256']['runner_sha256'],'full_runner':f['input_sha256']['runner_sha256'],'v57_zmx':l['input_sha256']['v57_zmx_sha256'],'source_table':l['input_sha256']['v60_source_table_sha256'],'wavefront_code':l['input_sha256']['wavefront_code_sha256'],'fft_code':l['input_sha256']['fft_code_sha256']},
 'limitations':['m60 only; m61/m62 whole-array integral not yet included','4096 FFT finite-plane and boundary-strip discretization remain a sensitivity, not certified error bound','no diffraction efficiency, detector QE, optical-body obstruction, angular NA convergence, or fullband qualification']}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
with (OUT/'per_node.csv').open('w',newline='',encoding='utf-8') as q:
 w=csv.DictWriter(q,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps({'summary_path':str(OUT/'summary.json'),'summary_sha256':sha(OUT/'summary.json'),'csv_path':str(OUT/'per_node.csv'),'csv_sha256':sha(OUT/'per_node.csv'),'weighted_totals':summary['weighted_totals'],'center_vs_node21':summary['source_center_vs_node21'],'node_rows':len(rows)},indent=2))
