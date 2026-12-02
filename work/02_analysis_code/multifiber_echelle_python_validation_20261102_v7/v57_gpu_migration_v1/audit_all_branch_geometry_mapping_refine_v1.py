from __future__ import annotations
import hashlib,importlib.util,json,time
from pathlib import Path
import numpy as np
ROOT=Path.cwd();BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';HERE=CODE/'v57_gpu_migration_v1';OP=BASE/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json';TAB=BASE.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';WAVE=CODE/'wavefront_huygens_pilot.py';PREV=BASE/'v57_all_branch_geometry_mapping_v1/branches.jsonl'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write(p,obj):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def main():
 out=BASE/'v57_all_branch_geometry_mapping_refine_v1'
 if out.exists():raise SystemExit(f'refusing overwrite: {out}')
 out.mkdir(parents=True)
 modpath=HERE/'audit_all_branch_geometry_mapping_v1.py';sp=importlib.util.spec_from_file_location('geom_audit_v1',modpath);g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
 op=json.loads(OP.read_text(encoding='utf-8'));tab=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];keys=sorted({(int(r['fiber']),int(r['order'])) for r in op['calibration_rows']});cal={k:[] for k in keys};hold={k:[] for k in keys}
 for r in op['calibration_rows']:cal[(int(r['fiber']),int(r['order']))].append(r)
 for r in op['holdout_rows']:hold[(int(r['fiber']),int(r['order']))].append(r)
 old={}
 for line in PREV.open(encoding='utf-8'):
  r=json.loads(line);old[(r['fiber'],r['order'])]=r
 if len(old)!=375:raise SystemExit(f'expected 375 prior branches, got {len(old)}')
 sp=importlib.util.spec_from_file_location('wave_geom_refine',WAVE);w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
 inp={'operator_manifest_sha256':sha(OP),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(WAVE),'prior_branch_records_sha256':sha(PREV),'prior_branch_count':len(old)}
 result=[];t0=time.time()
 for i,k in enumerate(keys,1):
  rec=g.branch_eval(k,cal[k],hold.get(k,[]),tab,w,grid_step=.25,test_step=.125)
  prior=old[k]
  rec['prior_0p5_0p25_mapping']={'calibration_step_nm':.5,'independent_test_step_nm':.25,'max_abs_error_nm':prior['mapping'].get('mapping_error_nm_max_abs'),'worst':prior['mapping'].get('worst')}
  rec['coverage_1nm_scan']=prior['coverage_1nm_scan'];rec['branch_calibration_roles']=prior['branch_calibration_roles'];rec['holdout_roles']=prior['holdout_roles'];rec['not_acceptance']=True
  result.append(rec)
  # Incremental, row-bound checkpoint keeps completed branches if interrupted.
  dest=out/f'fiber_{k[0]}_order_{k[1]}.json';write(dest,rec)
  if i%25==0:write(out/'checkpoint.json',{'status':'RUNNING','inputs':inp,'branches_done':i,'branches_total':len(keys),'last_key':list(k),'elapsed_s':round(time.time()-t0,2)})
 rows=[r['mapping']['mapping_error_nm_max_abs'] for r in result if r['mapping'].get('n_valid',0)>0];base=[r['prior_0p5_0p25_mapping']['max_abs_error_nm'] for r in result if r['mapping'].get('n_valid',0)>0]
 byworst=sorted(result,key=lambda r:r['mapping'].get('mapping_error_nm_max_abs',-1),reverse=True)
 low=sorted(result,key=lambda r:r['coverage_1nm_scan'].get('min_in_margin_px') if r['coverage_1nm_scan'].get('min_in_margin_px') is not None else 1e99)
 curvature=sorted(result,key=lambda r:r['curvature'].get('max_mm_per_nm2') or -1,reverse=True)
 report={'status':'ALL_BRANCH_GEOMETRY_TWO_LEVEL_EMPIRICAL_AUDIT','inputs':inp,'operator_branches':375,'branches_refined':len(result),'branches_uncovered':[[f,m] for f,m in keys if not any(r['fiber']==f and r['order']==m for r in result)],'level1':{'calibration_step_nm':.5,'independent_test_step_nm':.25,'max_error_nm':max(base),'source':str(PREV)},'level2':{'calibration_step_nm':.25,'independent_test_step_nm':.125,'max_error_nm':max(rows),'p95_error_nm':float(np.quantile(rows,.95)),'median_error_nm':float(np.median(rows)),'n_valid_branches':len(rows),'n_invalid_branches':sum(not r['mapping'].get('n_valid',0) or r['trace_failures'] for r in result)},'worst_mapping_branches':[{'fiber':r['fiber'],'order':r['order'],'range_nm':r['calibration_range_nm'],'level2':r['mapping'],'level1_max_abs_nm':r['prior_0p5_0p25_mapping']['max_abs_error_nm'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px'],'curvature':r['curvature']} for r in byworsest[:25]],'lowest_coverage_margin_branches':[{'fiber':r['fiber'],'order':r['order'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px'],'level2_max_abs_nm':r['mapping'].get('mapping_error_nm_max_abs'),'curvature':r['curvature']} for r in low[:25]],'highest_curvature_branches':[{'fiber':r['fiber'],'order':r['order'],'curvature':r['curvature'],'level2_max_abs_nm':r['mapping'].get('mapping_error_nm_max_abs'),'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px']} for r in curvature[:25]],'empirical_error_ratio_max_to_level1':max(rows)/max(base),'not_acceptance':True,'limitations':['all branch results are sampled PCHIP chief-ray geometry checks, not rigorous continuous error bounds','does not calculate PSF, fixed extraction W, signal collection or FWHM','coverage edge margin is inherited from 1nm full-core geometric ray scan and only considers accepted rays','not an optical physical or final validation PASS']}
 write(out/'summary.json',report);write(out/'checkpoint.json',{'status':report['status'],'inputs':inp,'branches_done':len(result),'branches_total':375,'summary_sha256':sha(out/'summary.json'),'elapsed_s':round(time.time()-t0,2)})
 print(json.dumps({'status':report['status'],'branches_refined':len(result),'level1_max_nm':max(base),'level2_max_nm':max(rows),'level2_p95_nm':float(np.quantile(rows,.95)),'invalid':report['level2']['n_invalid_branches'],'worst25':[{'fiber':r['fiber'],'order':r['order'],'err':r['mapping'].get('mapping_error_nm_max_abs'),'margin':r['coverage_1nm_scan'].get('min_in_margin_px'),'curvature':r['curvature']['max_mm_per_nm2']} for r in byworsest[:25]],'lowmargin25':[{'fiber':r['fiber'],'order':r['order'],'margin':r['coverage_1nm_scan'].get('min_in_margin_px'),'err':r['mapping'].get('mapping_error_nm_max_abs')} for r in low[:25]],'elapsed_s':round(time.time()-t0,2)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
