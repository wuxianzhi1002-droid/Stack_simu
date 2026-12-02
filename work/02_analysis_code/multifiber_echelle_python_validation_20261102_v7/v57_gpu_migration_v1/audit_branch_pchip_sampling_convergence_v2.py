from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';GPU=CODE/'v57_gpu_migration_v1';CTX=RES/'v57_branchctx_f5m56_v2/f5_m56_row0003.json';RAYDOC=RES/'v57_branchctx_f5m56_v2/dense_geometry_diagnostic_v1/dense_chief_rays.json';LOCAL62=RES/'v57_branchctx_f5m56_v2/adaptive_sampling_convergence_v1/local_independent_rays.json';OUT=RES/'v57_branchctx_f5m56_v2/adaptive_sampling_convergence_v2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def caldata(lams,xy,step):
 keep=np.isclose(np.mod((lams-lams[0])/step,1.),0.,atol=1e-8)|np.isclose(lams,400.,atol=1e-8);return lams[keep],xy[keep],keep
def evaluate(cal_lams,cal_xy,test_lams,test_xy,lambda_target=400.):
 order=np.argsort(cal_lams);cl=np.asarray(cal_lams,float)[order];cx=np.asarray(cal_xy,float)[order];px=PchipInterpolator(cl,cx[:,0],extrapolate=False);py=PchipInterpolator(cl,cx[:,1],extrapolate=False);ce=[];me=[];bad={'zero_derivative':0,'nonmonotone_projection':0,'out_of_map_range':0}
 for lam,truth in zip(np.asarray(test_lams,float),np.asarray(test_xy,float)):
  center=np.array([px(lam),py(lam)]);dv=np.array([px.derivative()(lam),py.derivative()(lam)]);dn=np.linalg.norm(dv)
  if dn<=0 or not np.isfinite(dn):bad['zero_derivative']+=1;continue
  tangent=dv/dn;s=((cx-center[None,:])@tangent)*1000.;stest=float(((truth-center)@tangent)*1000.)
  if not np.all(np.diff(s)>1e-8):bad['nonmonotone_projection']+=1;continue
  if stest<s.min() or stest>s.max():bad['out_of_map_range']+=1;continue
  inv=PchipInterpolator(s,cl,extrapolate=False);pred=float(inv(stest));ce.append(float(np.linalg.norm((truth-center))*1000.));me.append(pred-lam)
 if not ce:return {'n_test':len(test_lams),'n_valid':0,'invalid':bad}
 a=np.abs(me);c=np.asarray(ce);return {'n_test':len(test_lams),'n_valid':len(ce),'invalid':bad,'centerline_error_um_max':float(c.max()),'centerline_error_um_p95':float(np.quantile(c,.95)),'mapping_error_nm_min':float(np.min(me)),'mapping_error_nm_max':float(np.max(me)),'mapping_error_nm_max_abs':float(a.max()),'mapping_error_nm_p95_abs':float(np.quantile(a,.95))}
def main():
 if OUT.exists():raise SystemExit(f'output exists; preserve it: {OUT}')
 ctx=json.loads(CTX.read_text(encoding='utf-8'));doc=json.loads(RAYDOC.read_text(encoding='utf-8'));lams=np.array([r['wavelength_nm'] for r in doc['rows']],float);xy=np.array([[r['x_mm'],r['y_mm']] for r in doc['rows']],float);sparse=np.array(ctx['centerline_calibration_wavelengths_nm'],float);sidx=[int(np.argmin(abs(lams-x))) for x in sparse];levels=[];refdense=PchipInterpolator(lams,xy[:,0]);refdense_y=PchipInterpolator(lams,xy[:,1]);ref_slope=float(np.linalg.norm([refdense.derivative()(400.),refdense_y.derivative()(400.)])*1000.)
 # Unchanged prior levels: held-out points come from the independently traced 0.125 nm grid.
 for name,h,cl,cxy in [('current_5_calibrations',None,sparse,xy[sidx])]+[(f'h{str(step).replace(".","p")}nm',step,*caldata(lams,xy,step)[:2]) for step in (2.,1.,.5,.25)]:
  if h is None:keep=np.isin(lams,cl)
  else:cl,cxy,keep=caldata(lams,xy,h)
  validation=~keep;stats=evaluate(cl,cxy,lams[validation],xy[validation]);px=PchipInterpolator(cl,cxy[:,0]);py=PchipInterpolator(cl,cxy[:,1]);slope=float(np.linalg.norm([px.derivative()(400.),py.derivative()(400.)])*1000.)
  stats.update({'level':name,'calibration_count':int(len(cl)),'calibration_step_nm':h,'slope_at_400_um_per_nm':slope,'slope_relative_error_vs_dense_0p125':(slope-ref_slope)/ref_slope,'validation_source':'independent 0.125nm ray rows excluded from calibration'});levels.append(stats)
 # Fine calibration step 0.125 nm uses the full-span dense ray table. Independent local points are
 # traced at 0.03125 nm around 395 nm; test all newly traced points, none coincide with fit rows.
 mod=CODE/'wavefront_huygens_pilot.py';sp=importlib.util.spec_from_file_location('wavefront',mod);w=importlib.util.module_from_spec(sp);sys.modules[sp.name]=w;sp.loader.exec_module(w);tabp=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabp.read_text(encoding='utf-8'));fiber=int(ctx['fiber']);order=int(ctx['order']);nodes=[r for r in tab['nodes'] if int(r['fiber'])==fiber];origin=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in nodes]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in nodes]),0.]);fine_lam=np.arange(394.03125,395.9687501,.0625);fine_xy=[];start=time.time()
 for lam in fine_lam:
  q=w.chief_detector(origin,float(lam)/1000.,order)
  if q.get('status')!='ok' or 'xy' not in q:raise SystemExit(f'independent local chief ray failed at {lam}: {q}')
  fine_xy.append(q['xy'])
 fine_xy=np.asarray(fine_xy,float);newmask=~np.isin(fine_lam,lams);fine_new_lam=fine_lam[newmask];fine_new_xy=fine_xy[newmask]
 if len(fine_new_lam)!=32:raise SystemExit(f'expected 32 novel midpoint rays, got {len(fine_new_lam)}')
 cl125,cx125,_=caldata(lams,xy,.125);cl25,cx25,_=caldata(lams,xy,.25)
 for name,cl,cxy in [('h0p25_local_new_independent',cl25,cx25),('h0p125_local_new_independent',cl125,cx125)]:
  stats=evaluate(cl,cxy,fine_new_lam,fine_new_xy);px=PchipInterpolator(cl,cxy[:,0]);py=PchipInterpolator(cl,cxy[:,1]);slope=float(np.linalg.norm([px.derivative()(400.),py.derivative()(400.)])*1000.);stats.update({'level':name,'calibration_count':len(cl),'calibration_step_nm':.25 if '0p25' in name else .125,'slope_at_400_um_per_nm':slope,'slope_relative_error_vs_dense_0p125':(slope-ref_slope)/ref_slope,'validation_source':'32 new independent chief-ray midpoints at 0.0625 nm, all excluded from fit'});levels.append(stats)
 OUT.mkdir(parents=True);raypath=OUT/'local_independent_rays_0p0625.json';raypath.write_text(json.dumps({'fiber':fiber,'order':order,'span_nm':[float(fine_lam.min()),float(fine_lam.max())],'step_nm':.0625,'new_midpoint_count':len(fine_new_lam),'new_rows':[{'wavelength_nm':float(l),'xy_mm':v.tolist()} for l,v in zip(fine_new_lam,fine_xy[newmask])],'wavefront_model_sha256':sha(mod),'source_node_table_sha256':sha(tabp)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 report={'status':'CHIEF_RAY_MAPPING_ADAPTIVE_DIAGNOSTIC_EMPIRICAL_HOLDOUT_NOT_ACCEPTANCE','fiber':fiber,'order':order,'source_context_sha256':sha(CTX),'base_0p125_ray_table_sha256':sha(RAYDOC),'local_0p0625_ray_file_sha256':sha(raypath),'reference_dense_slope_at_400_um_per_nm':ref_slope,'levels':levels,'elapsed_local_tracing_s':round(time.time()-start,2),'interpretation':['maxima are empirical held-out sample errors, not analytic bounds between samples','nonmonotone or out-of-map test points are counted invalid, not silently dropped','chief-ray geometry only; no full-core propagation, detector coverage, PSF, or branch W conclusion','v1 convergence output is preserved but its 0.125nm local test set overlapped calibration; this v2 excludes all 32 new midpoint rays from fit']}
 rp=OUT/'summary.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':report['status'],'reference_slope':ref_slope,'levels':levels,'summary':str(rp),'sha256':sha(rp)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
