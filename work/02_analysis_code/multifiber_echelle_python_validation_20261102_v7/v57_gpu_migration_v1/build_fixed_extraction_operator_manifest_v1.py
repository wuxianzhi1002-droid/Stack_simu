from __future__ import annotations
import hashlib,json,collections
from pathlib import Path
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'; CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; GPU=CODE/'v57_gpu_migration_v1'
PLAN=RES/'v57_fixed_extraction_calibration_plan_v1/manifest.json'; OUT=RES/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
plan=json.loads(PLAN.read_text(encoding='utf-8'))
cal=[]; hold=[]
for r in plan['nominal_calibration_points']:
 for m in r['active_segment_orders']:
  cal.append({k:r[k] for k in ('fiber','wavelength_nm','role')}|{'order':int(m),'handoff_id':None,'bracket_nm':None,'schedule_origin':'nominal_active_branch'})
for r in plan['handoff_side_calibration_points']:
 cal.append({k:r[k] for k in ('fiber','order','wavelength_nm','role','handoff_id','bracket_nm')}|{'schedule_origin':'handoff_side'})
for r in plan['independent_holdouts']:
 orders=r.get('active_segment_orders',[r.get('order')])
 for m in orders:
  hold.append({k:r[k] for k in ('fiber','wavelength_nm','role')}|{'order':int(m),'handoff_id':r.get('handoff_id'),'bracket_nm':r.get('bracket_nm'),'schedule_origin':'holdout'})
cal.sort(key=lambda r:(r['fiber'],r['order'],r['wavelength_nm'],r['role']))
hold.sort(key=lambda r:(r['fiber'],r['order'],r['wavelength_nm'],r['role']))
branches=sorted({(r['fiber'],r['order']) for r in cal})
cal_counts=collections.Counter((r['fiber'],r['order']) for r in cal);hold_counts=collections.Counter((r['fiber'],r['order']) for r in hold)
input_paths={
 'zmx':'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx',
 'v53_surface_table':'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json',
 'v60_source_node_table':'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json',
 'wavefront_trace_code':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py',
 'cpu_fullcore_v6_runner':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6.py',
 'cpu_calibration_response_v1_runner':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1.py',
 'cpu_calibration_response_v2_runner':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2.py',
 'gpu_fullcore_runner':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v7_backend.py',
 'gpu_direct_rs_backend':'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py',
 'schedule_plan':'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json',
 'physics_signal_definition':'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/physics_and_signal_definition.md'}
input_hashes={k:sha(ROOT/v) for k,v in input_paths.items()}
responses={
 'cpu_v1_f5_400nm_m56_p101':'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/result.json',
 'cpu_p401_fullcore_f5_365p5_m61':'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/result.json',
 'gpu_p401_fullcore_f5_365p5_m61':'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/result.json'}
response_hashes={k:sha(ROOT/v) for k,v in responses.items()}
record_fields=lambda rows:[{**r,'response_path':None,'response_sha256':None,'centerline_curve_id':f"f{r['fiber']}_m{r['order']}_chief_ray_pchip_v1"} for r in rows]
out={
 'manifest_id':'v57_fixed_extraction_operator_manifest_v1',
 'status':'engineering_rule_pending_numeric_freeze',
 'task_id':plan['task_id'],
 'input_hashes':input_hashes,
 'schedule':{'plan_path':input_paths['schedule_plan'],'plan_sha256':sha(PLAN),'schedule_sha256':plan['schedule_sha256'],'calibration_key_policy':'25 nominal fiber/wavelength rows expanded to every active segment order + all 1478 handoff-side branch rows','holdout_key_policy':'794 independent interval/handoff midpoint rows; never used to select W'},
 'operator':{
  'branch_key':['fiber','order'],
  'centerline':'independent chief-ray calibration per fiber/order branch; fit monotone wavelength->(x,y) PCHIP from calibration rows; target response is excluded from its own centerline fit; persist centerline table/hash and holdout residuals',
  'frame':'tangent is derivative of branch PCHIP centerline; cross-normal is unit perpendicular; validate branch monotonicity and holdout residual before use',
  'w90_definition':'smallest symmetric cross-dispersion strip centered on calibrated centerline that captures at least 90% of the 2D response pixel power',
  'branch_width_rule':'W_branch=max_i(W90_i) over all calibration responses for that fiber/order branch only; holdout responses never tune W',
  'pixel_pitch_um':9.0,
  'pixel_response':'response maps contain pixel-area-integrated intensity from the runner; when the strip cuts a pixel, this version computes geometric fractional overlap under a uniform-within-pixel power assumption; this subpixel assumption is an explicit engineering choice and requires sensitivity comparison to full-pixel inclusion',
  'background':'none; no background subtraction or response renormalization',
  'roi_and_active_mask':'preserve detector active mask; record edge/outside-ROI lost power separately; never renormalize cropped maps to 100%',
  'dispersion_map':'pixel-to-wavelength mapping must be independently calibrated from the chief-ray PCHIP and frozen per branch; local derivative alone is provisional and not a full-band mapping',
  'order_handling':'retain each fiber/order branch output separately; no unverified efficiency blending. Handoff blend weights are undefined until a separate fixed, versioned partition-of-unity rule is supplied.',
  'signal_metric':'fixed branch-specific extracted profile and FWHM on holdouts using frozen W_branch and pixel-to-wavelength map; no per-response recentering or tuning'
 },
 'acceptance_gates':{'w90_convergence_tolerance_um':None,'roi_growth_levels_required':['p201','p401','p601 or larger until captured-energy/W90 bounds close'],'fwhm_grid_change_tolerance_nm':0.001,'holdout_rule':'independent holdout keys are evaluated only after calibration W and maps are frozen','required_error_fields':['W90 changes with ROI/grid level','ROI outside/edge power','centerline holdout residual','pixel-area/subpixel model sensitivity','branch W90 calibration spread','holdout captured-energy and FWHM uncertainty']},
 'counts':{'nominal_input_rows':len(plan['nominal_calibration_points']),'expanded_nominal_branch_rows':sum(len(r['active_segment_orders']) for r in plan['nominal_calibration_points']),'handoff_side_calibration_rows':len(plan['handoff_side_calibration_points']),'total_expanded_calibration_rows':len(cal),'holdout_branch_rows':len(hold),'branch_count':len(branches)},
 'branches':[{'fiber':f,'order':m,'expected_calibration_rows':cal_counts[(f,m)],'expected_holdout_rows':hold_counts[(f,m)],'frozen_W_um':None,'status':'pending_response_rows'} for f,m in branches],
 'calibration_rows':record_fields(cal),'holdout_rows':record_fields(hold),
 'pilot_response_hashes':{k:{'path':v,'sha256':response_hashes[k]} for k,v in responses.items()},
 'limits':['plan and operator definition only; full response set is not computed','W90 on finite/cropped ROI is provisional until ROI-growth and outside-loss error bounds close','uniform intra-pixel power is an engineering subpixel-overlap assumption, not specified taskbook physics','handoff order blending remains undefined without a separately frozen efficiency/partition rule','no full-band coverage or FWHM acceptance follows from this manifest']
}
OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(OUT),'sha256':sha(OUT),'counts':out['counts'],'hashes':{k:v for k,v in input_hashes.items()}},ensure_ascii=False))