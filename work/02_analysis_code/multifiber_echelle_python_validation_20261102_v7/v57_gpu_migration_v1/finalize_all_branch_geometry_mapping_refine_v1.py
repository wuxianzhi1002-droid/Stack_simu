from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path.cwd();BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';OUT=BASE/'v57_all_branch_geometry_mapping_refine_v1';PREV=BASE/'v57_all_branch_geometry_mapping_v1/branches.jsonl';OP=BASE/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json';TAB=BASE.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_all_branch_geometry_mapping_refine_v1.py'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write(p,obj):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def main():
 ck=json.loads((OUT/'checkpoint.json').read_text(encoding='utf-8'));files=sorted(OUT.glob('fiber_*_order_*.json'));rows=[json.loads(p.read_text(encoding='utf-8')) for p in files];key={(r['fiber'],r['order']) for r in rows}
 op=json.loads(OP.read_text(encoding='utf-8'));expected={(int(r['fiber']),int(r['order'])) for r in op['calibration_rows']}
 if len(rows)!=375 or key!=expected:raise SystemExit(f'incomplete or unexpected files: {len(rows)} records, missing={len(expected-key)}, extra={len(key-expected)}')
 ins=ck['inputs'];actual={'operator_manifest_sha256':sha(OP),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py'),'prior_branch_records_sha256':sha(PREV),'prior_branch_count':375}
 if actual!=ins:raise SystemExit('checkpoint input hash mismatch; preserve data')
 base_by={}
 for line in PREV.open(encoding='utf-8'):
  r=json.loads(line);base_by[(r['fiber'],r['order'])]=r
 valid=[r for r in rows if r['mapping'].get('n_valid',0)>0]
 e=[r['mapping']['mapping_error_nm_max_abs'] for r in valid];base=[base_by[(r['fiber'],r['order'])]['mapping']['mapping_error_nm_max_abs'] for r in valid]
 invalid=[r for r in rows if r['mapping'].get('n_valid',0)==0 or bool(r['trace_failures'])]
 worst=sorted(valid,key=lambda r:r['mapping']['mapping_error_nm_max_abs'],reverse=True)
 low=sorted(rows,key=lambda r:r['coverage_1nm_scan'].get('min_in_margin_px') if r['coverage_1nm_scan'].get('min_in_margin_px') is not None else 1e99)
 curv=sorted(rows,key=lambda r:r['curvature'].get('max_mm_per_nm2') or -1,reverse=True)
 report={'status':'ALL_BRANCH_GEOMETRY_TWO_LEVEL_EMPIRICAL_AUDIT','inputs':actual,'producer_script_sha256':sha(CODE),'operator_branches':375,'branches_refined':len(rows),'branches_uncovered':[],'level1':{'calibration_step_nm':.5,'independent_test_step_nm':.25,'max_empirical_error_nm':max(base),'source_jsonl_sha256':sha(PREV)},'level2':{'calibration_step_nm':.25,'independent_test_step_nm':.125,'max_empirical_error_nm':max(e),'p95_empirical_error_nm':float(np.quantile(e,.95)),'median_empirical_error_nm':float(np.median(e)),'n_valid_branches':len(valid),'n_invalid_or_trace_failure_branches':len(invalid),'max_to_level1_max_ratio':max(e)/max(base)},'worst_mapping_branches':[{'fiber':r['fiber'],'order':r['order'],'range_nm':r['calibration_range_nm'],'level2':r['mapping'],'level1_max_abs_nm':base_by[(r['fiber'],r['order'])]['mapping']['mapping_error_nm_max_abs'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px'],'curvature':r['curvature']} for r in worst[:25]],'lowest_coverage_margin_branches':[{'fiber':r['fiber'],'order':r['order'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px'],'level2_max_abs_nm':r['mapping'].get('mapping_error_nm_max_abs'),'curvature':r['curvature']} for r in low[:25]],'highest_curvature_branches':[{'fiber':r['fiber'],'order':r['order'],'curvature':r['curvature'],'level2_max_abs_nm':r['mapping'].get('mapping_error_nm_max_abs'),'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px']} for r in curv[:25]],'record_files':len(files),'record_files_sha256_manifest':{p.name:sha(p) for p in files},'not_acceptance':True,'limitations':['sampled chief-ray mapping errors are empirical maxima, not rigorous continuous error bounds','does not calculate PSF, fixed extraction W, captured signal or FWHM','coverage edge margins are inherited from the 1nm geometric scan and summarize accepted rays only','does not establish continuous all-band detector reception or physical optical PASS']}
 write(OUT/'summary.json',report);write(OUT/'checkpoint.json',{'status':report['status'],'inputs':actual,'branches_done':375,'branches_total':375,'summary_sha256':sha(OUT/'summary.json'),'branch_record_count':len(files)})
 print(json.dumps({'status':report['status'],'branches':375,'level1_max_nm':max(base),'level2_max_nm':max(e),'level2_p95_nm':float(np.quantile(e,.95)),'invalid':len(invalid),'worst25':[{'fiber':r['fiber'],'order':r['order'],'err':r['mapping']['mapping_error_nm_max_abs'],'margin':r['coverage_1nm_scan']['min_in_margin_px'],'curvature':r['curvature']['max_mm_per_nm2']} for r in worst[:25]],'lowest_margin25':[{'fiber':r['fiber'],'order':r['order'],'margin':r['coverage_1nm_scan']['min_in_margin_px'],'err':r['mapping'].get('mapping_error_nm_max_abs')} for r in low[:25]],'highest_curvature25':[{'fiber':r['fiber'],'order':r['order'],'curv':r['curvature']['max_mm_per_nm2'],'err':r['mapping'].get('mapping_error_nm_max_abs')} for r in curv[:25]],'summary_sha256':sha(OUT/'summary.json')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
