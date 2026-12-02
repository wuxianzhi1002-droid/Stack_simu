from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';OP=RES/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json';TAB=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';WAVE=CODE/'wavefront_huygens_pilot.py';SCREEN=RES/'v57_branchctx_critical_branches_v1/summary.json';OUT=RES/'v57_branchctx_critical_refinement_v1'
BRANCHES=[{'fiber':1,'order':77,'worst_nm':290.125},{'fiber':2,'order':59,'worst_nm':378.375},{'fiber':3,'order':62,'worst_nm':360.125},{'fiber':4,'order':49,'worst_nm':455.75},{'fiber':5,'order':70,'worst_nm':319.125}]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def metrics(cl,cxy,tl,txy):
 px=PchipInterpolator(cl,cxy[:,0],extrapolate=False);py=PchipInterpolator(cl,cxy[:,1],extrapolate=False);ce=[];me=[];bad=0;vals=[]
 for lam,truth in zip(tl,txy):
  cen=np.array([px(lam),py(lam)]);dv=np.array([px.derivative()(lam),py.derivative()(lam)]);dn=np.linalg.norm(dv)
  if not np.isfinite(dn) or dn<=0:bad+=1;continue
  t=dv/dn;s=((cxy-cen[None,:])@t)*1000.;st=float(((truth-cen)@t)*1000.)
  if not np.all(np.diff(s)>1e-8) or st<s.min() or st>s.max():bad+=1;continue
  pred=float(PchipInterpolator(s,cl,extrapolate=False)(st));err=pred-lam;pos=float(np.linalg.norm((truth-cen))*1000.);ce.append(pos);me.append(err);vals.append({'wavelength_nm':float(lam),'centerline_error_um':pos,'mapping_error_nm':err})
 if not me:return {'n_test':len(tl),'n_valid':0,'invalid':bad}
 ix=int(np.argmax(np.abs(me)));ee=np.abs(me);return {'n_test':len(tl),'n_valid':len(me),'invalid':bad,'centerline_error_um_max':max(ce),'centerline_error_um_p95':float(np.quantile(ce,.95)),'mapping_error_nm_min':float(min(me)),'mapping_error_nm_max':float(max(me)),'mapping_error_nm_max_abs':float(ee[ix]),'mapping_error_nm_p95_abs':float(np.quantile(ee,.95)),'worst_row':vals[ix]}
def main():
 if OUT.exists():raise SystemExit(f'output exists; preserve it: {OUT}')
 op=json.loads(OP.read_text(encoding='utf-8'));tab=json.loads(TAB.read_text(encoding='utf-8'));screen=json.loads(SCREEN.read_text(encoding='utf-8'));sp=importlib.util.spec_from_file_location('wavefront',WAVE);w=importlib.util.module_from_spec(sp);sys.modules[sp.name]=w;sp.loader.exec_module(w);cals={}
 for r in op['calibration_rows']:cals.setdefault((int(r['fiber']),int(r['order'])),[]).append(r)
 results=[];start=time.time()
 for b in BRANCHES:
  f=b['fiber'];m=b['order'];cal=cals[(f,m)];base=np.array(sorted(float(r['wavelength_nm']) for r in cal));lo=float(base.min());hi=float(base.max());grid=np.arange(lo,hi+.0625001,.125);grid=np.unique(np.r_[grid,base]);local=np.arange(max(lo,b['worst_nm']-1.),min(hi,b['worst_nm']+1.)+.0312501,.0625);all_lam=np.unique(np.r_[grid,local]);nodes=[x for x in tab['nodes'] if int(x['fiber'])==f];origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in nodes]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in nodes]),0.]);xy={}
  for lam in all_lam:
   q=w.chief_detector(origin,float(lam)/1000.,m)
   if q.get('status')!='ok' or 'xy' not in q:continue
   xy[float(lam)]=np.asarray(q['xy'],float)
  calvalid=np.array([x for x in base if float(x) in xy]);basexy=np.array([xy[float(x)] for x in calvalid]);levels=[]
  for h in (.5,.25):
   sg=np.arange(lo,hi+.5*h,h);sg=np.unique(np.r_[sg,base]);cl=np.array([x for x in sg if float(x) in xy]);cx=np.array([xy[float(x)] for x in cl]);tests=np.array([x for x in grid if x not in cl and float(x) in xy]);tx=np.array([xy[float(x)] for x in tests]);level=metrics(cl,cx,tests,tx);level.update({'calibration_step_nm':h,'calibration_count':len(cl),'calibration_range_nm':[float(cl.min()),float(cl.max())],'validation_source':'independent 0.125nm chief rays excluding calibration nodes'});levels.append(level)
  # Independent local tests use points on a 0.0625 nm grid that were absent from the 0.125 nm scan.
  nov=np.array([x for x in local if not np.isclose(np.mod((x-lo)/.125,1.),0.,atol=1e-8) and float(x) in xy]);nxy=np.array([xy[float(x)] for x in nov]);
  refined=[]
  for lev in levels:
   h=lev['calibration_step_nm'];sg=np.unique(np.r_[np.arange(lo,hi+.5*h,h),base]);cl=np.array([x for x in sg if float(x) in xy]);cx=np.array([xy[float(x)] for x in cl]);st=metrics(cl,cx,nov,nxy);st.update({'calibration_step_nm':h,'validation_source':'newly traced local 0.0625nm midpoint rays, none used in fit'});refined.append(st)
  results.append({'fiber':f,'order':m,'current_sparse_calibration_wavelengths_nm':base.tolist(),'current_sparse_calibration_range_nm':[lo,hi],'dense_validation_step_nm':.125,'local_worst_mapping_nm_from_prior_screen':b['worst_nm'],'local_0p0625_validation_span_nm':[float(local.min()),float(local.max())],'local_new_validation_count':len(nov),'calibration_levels':levels,'local_independent_refinement_checks':refined,'chief_rays_traced':len(xy),'chief_ray_failures':len(all_lam)-len(xy),'not_acceptance':True})
 OUT.mkdir(parents=True);(OUT/'chief_ray_samples.json').write_text(json.dumps({'branches':results,'wavefront_sha256':sha(WAVE),'source_node_table_sha256':sha(TAB)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');rp=OUT/'summary.json';report={'status':'CRITICAL_BRANCH_DENSE_GEOMETRY_REFINEMENT_EMPIRICAL_NOT_ACCEPTANCE','operator_manifest_sha256':sha(OP),'prior_screen_sha256':sha(SCREEN),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(WAVE),'branches':results,'elapsed_s':round(time.time()-start,2),'limitations':['chief-ray geometry only, no full-core PSF response','error maxima are empirical heldout samples, not analytic continuous bounds','five representative branches only; all 375 branches remain to be assessed','does not freeze W or certify 200-600nm detector coverage/resolution']};rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':report['status'],'summary':str(rp),'sha256':sha(rp),'elapsed_s':report['elapsed_s'],'branches':[{'fiber':x['fiber'],'order':x['order'],'levels':[{'h':l['calibration_step_nm'],'max_map_err_nm':l.get('mapping_error_nm_max_abs'),'invalid':l.get('invalid')} for l in x['calibration_levels']],'local':[{'h':l['calibration_step_nm'],'max_map_err_nm':l.get('mapping_error_nm_max_abs'),'invalid':l.get('invalid')} for l in x['local_independent_refinement_checks']]} for x in results]},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
