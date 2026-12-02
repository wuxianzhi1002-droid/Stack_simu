from __future__ import annotations
import hashlib,importlib.util,json,time
from pathlib import Path
import numpy as np
ROOT=Path.cwd();BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';HERE=CODE/'v57_gpu_migration_v1';OP=BASE/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json';TAB=BASE.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';WAVE=CODE/'wavefront_huygens_pilot.py';PREV=BASE/'v57_all_branch_geometry_mapping_refine_v1';CRIT=[(1,77),(1,78),(1,79),(2,59),(2,60),(2,61),(3,61),(3,62),(3,63),(4,49),(4,50),(5,70),(5,71),(5,72)]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write(p,obj):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def main():
 out=BASE/'v57_all_branch_geometry_highrisk_refine_v1'
 if out.exists():raise SystemExit(f'refusing overwrite: {out}')
 out.mkdir(parents=True)
 br=[json.loads(p.read_text(encoding='utf-8')) for p in PREV.glob('fiber_*_order_*.json')];
 if len(br)!=375:raise SystemExit(f'expected 375 level2 files, got {len(br)}')
 selected=set()
 for seq in (sorted(br,key=lambda r:r['mapping']['mapping_error_nm_max_abs'],reverse=True),sorted(br,key=lambda r:r['curvature']['max_mm_per_nm2'],reverse=True),sorted([r for r in br if r['coverage_1nm_scan']['min_in_margin_px'] is not None],key=lambda r:r['coverage_1nm_scan']['min_in_margin_px'])):selected.update((r['fiber'],r['order']) for r in seq[:25])
 selected.update(CRIT);selected=sorted(selected);level1={};
 for line in jsonl(BASE/'v57_all_branch_geometry_mapping_v1/branches.jsonl'):
  z=json.loads(line);level1[(z['fiber'],z['order'])]=z['mapping']['mapping_error_nm_max_abs']
 op=json.loads(OP.read_text(encoding='utf-8'));tab=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];cal={k:[] for k in selected};hold={k:[] for k in selected}
 for r in op['calibration_rows']:
  k=(int(r['fiber']),int(r['order']))
  if k in cal:cal[k].append(r)
 for r in op['holdout_rows']:
  k=(int(r['fiber']),int(r['order']))
  if k in hold:hold[k].append(r)
 sp=importlib.util.spec_from_file_location('geom_audit_v1',HERE/'audit_all_branch_geometry_mapping_v1.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g);sp=importlib.util.spec_from_file_location('wave_geom_refine2',WAVE);w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
 inp={'operator_manifest_sha256':sha(OP),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(WAVE),'level2_branch_dir_manifest':sha(PREV/'summary.json'),'selected_branch_count':len(selected)};done=[];t0=time.time()
 for i,k in enumerate(selected,1):
  r=g.branch_eval(k,cal[k],hold.get(k,[]),tab,w,grid_step=.125,test_step=.0625);p=next(x for x in br if (x['fiber'],x['order'])==k)
  r['level1_max_abs_error_nm']=level1[k]
  r['level2_max_abs_error_nm']=p['mapping']['mapping_error_nm_max_abs'];r['selection_reason']={'top25_level2_mapping_error':r['level2_max_abs_error_nm']>=sorted([x['mapping']['mapping_error_nm_max_abs'] for x in br],reverse=True)[24],'low_1nm_edge_margin_top25':p['coverage_1nm_scan']['min_in_margin_px']<=sorted([x['coverage_1nm_scan']['min_in_margin_px'] for x in br if x['coverage_1nm_scan']['min_in_margin_px'] is not None])[24],'top25_curvature':p['curvature']['max_mm_per_nm2']>=sorted([x['curvature']['max_mm_per_nm2'] for x in br],reverse=True)[24],'identified_critical_coverage_neighbors':k in CRIT};r['coverage_1nm_scan']=p['coverage_1nm_scan'];r['not_acceptance']=True;done.append(r);write(out/f'fiber_{k[0]}_order_{k[1]}.json',r)
  if i%10==0:write(out/'checkpoint.json',{'status':'RUNNING','inputs':inp,'branches_done':i,'branches_total':len(selected),'last_key':list(k),'elapsed_s':round(time.time()-t0,2)})
 errors=[r['mapping']['mapping_error_nm_max_abs'] for r in done if r['mapping'].get('n_valid',0)>0];base2=[r['level2_max_abs_error_nm'] for r in done];base1=[r['level1_max_abs_error_nm'] for r in done];
 report={'status':'HIGH_RISK_BRANCH_THREE_LEVEL_EMPIRICAL_AUDIT','inputs':inp,'selected_count':len(selected),'branches_done':len(done),'branches_uncovered':[[f,m] for f,m in selected if not any((r['fiber'],r['order'])==(f,m) for r in done)],'selection_rule':'union of top 25 level2 mapping errors, top 25 curvature, lowest 25 accepted-ray margins in existing 1nm scan, plus 14 prior critical-coverage neighboring branches','level1_error_max_nm':max(base1),'level2_error_max_nm':max(base2),'level3':{'calibration_step_nm':.125,'independent_test_step_nm':.0625,'max_empirical_error_nm':max(errors),'p95_empirical_error_nm':float(np.quantile(errors,.95)),'n_valid':len(errors),'n_invalid':sum(not r['mapping'].get('n_valid',0) or bool(r['trace_failures']) for r in done)},'worst_branches':[{'fiber':r['fiber'],'order':r['order'],'range_nm':r['calibration_range_nm'],'level1_error_nm':r['level1_max_abs_error_nm'],'level2_error_nm':r['level2_max_abs_error_nm'],'level3':r['mapping'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px']} for r in sorted(done,key=lambda r:r['mapping'].get('mapping_error_nm_max_abs',-1),reverse=True)[:20]],'not_acceptance':True,'limitations':['sampled chief-ray mapping residuals only; empirical, not a rigorous continuous bound','no PSF/finite-core pixel response, fixed aperture, signal extraction, or resolution','not full wavelength/order response validation']}
 write(out/'summary.json',report);write(out/'checkpoint.json',{'status':report['status'],'inputs':inp,'branches_done':len(done),'branches_total':len(selected),'summary_sha256':sha(out/'summary.json')});print(json.dumps({'status':report['status'],'selected':len(done),'errors_max_nm':[max(base1),max(base2),max(errors)],'level3_p95_nm':float(np.quantile(errors,.95)),'invalid':report['level3']['n_invalid'],'worst':report['worst_branches'][:10],'summary_sha256':sha(out/'summary.json')},ensure_ascii=False,indent=2))
def jsonl(p):
 with Path(p).open(encoding='utf-8') as f:
  for line in f:yield json.loads(line)
if __name__=='__main__':main()
