from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';GPU=CODE/'v57_gpu_migration_v1';CTX=RES/'v57_branchctx_f5m56_v2/f5_m56_row0003.json';RAYDOC=RES/'v57_branchctx_f5m56_v2/dense_geometry_diagnostic_v1/dense_chief_rays.json';OUT=RES/'v57_branchctx_f5m56_v2/adaptive_sampling_convergence_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def evaluate(cal_lams,cal_xy,test_lams,test_xy):
 order=np.argsort(cal_lams);cal_lams=np.asarray(cal_lams,float)[order];cal_xy=np.asarray(cal_xy,float)[order];px=PchipInterpolator(cal_lams,cal_xy[:,0],extrapolate=False);py=PchipInterpolator(cal_lams,cal_xy[:,1],extrapolate=False);c_err=[];map_err=[];bad=0
 for lam,truth in zip(np.asarray(test_lams,float),np.asarray(test_xy,float)):
  center=np.array([px(lam),py(lam)]);dv=np.array([px.derivative()(lam),py.derivative()(lam)]);dn=np.linalg.norm(dv)
  if dn<=0 or not np.isfinite(dn):bad+=1;continue
  t=dv/dn;s=((cal_xy-center[None,:])@t)*1000.;ss=((truth-center)@t)*1000.;ix=np.argsort(s);s=s[ix];ll=cal_lams[ix]
  if np.any(np.diff(s)<=1e-8):bad+=1;continue
  inv=PchipInterpolator(s,ll,extrapolate=False)
  pred=float(inv(ss));map_err.append(pred-lam);c_err.append(float(np.linalg.norm((truth-center))*1000.))
 if not c_err:return {'n_test':len(test_lams),'n_valid':0,'invalid':bad}
 ae=np.abs(map_err);ce=np.asarray(c_err)
 return {'n_test':len(test_lams),'n_valid':len(c_err),'invalid':bad,'centerline_position_error_um_max':float(ce.max()),'centerline_position_error_um_p95':float(np.quantile(ce,.95)),'mapping_error_nm_min':float(np.min(map_err)),'mapping_error_nm_max':float(np.max(map_err)),'mapping_error_nm_max_abs':float(ae.max()),'mapping_error_nm_p95_abs':float(np.quantile(ae,.95))}
def main():
 if OUT.exists():raise SystemExit(f'output exists; preserve it: {OUT}')
 ctx=json.loads(CTX.read_text(encoding='utf-8'));rays=json.loads(RAYDOC.read_text(encoding='utf-8'));base_lam=np.array([r['wavelength_nm'] for r in rays['rows']],float);base_xy=np.array([[r['x_mm'],r['y_mm']] for r in rays['rows']],float);target=int(ctx['order']);fiber=int(ctx['fiber']);sparse=np.array(ctx['centerline_calibration_wavelengths_nm'],float);spidx=[int(np.argmin(abs(base_lam-x))) for x in sparse];sparse_xy=base_xy[spidx]
 # Independently ray-trace 31 points interleaved around the 395 nm worst-error region.
 mod=CODE/'wavefront_huygens_pilot.py';sp=importlib.util.spec_from_file_location('wavefront',mod);w=importlib.util.module_from_spec(sp);sys.modules[sp.name]=w;sp.loader.exec_module(w);tabp=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabp.read_text(encoding='utf-8'));nodes=[r for r in tab['nodes'] if int(r['fiber'])==fiber];origin=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in nodes]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in nodes]),0.]);local_lam=np.arange(394.0625,395.9375001,0.0625);local_xy=[];start=time.time()
 for lam in local_lam:
  q=w.chief_detector(origin,float(lam)/1000.,target)
  if q.get('status')!='ok' or 'xy' not in q:raise SystemExit(f'invalid local independent chief ray at {lam}nm: {q}')
  local_xy.append(q['xy'])
 local_xy=np.asarray(local_xy,float)
 levels=[]
 # Baseline five-point operator, followed by full-span uniform geometric densification.
 setups=[('current_5_calibrations',None,sparse,sparse_xy,base_lam,base_xy),('h2nm',2.0,None,None,base_lam,base_xy),('h1nm',1.0,None,None,base_lam,base_xy),('h0p5nm',.5,None,None,base_lam,base_xy),('h0p25nm',.25,None,None,base_lam,base_xy)]
 for name,h,cl,cxy,tl,txy in setups:
  if h is not None:
   keep=np.isclose(np.mod((base_lam-base_lam[0])/h,1.),0.,atol=1e-8)|np.isclose(base_lam,400.,atol=1e-8);cl=base_lam[keep];cxy=base_xy[keep]
  else: keep=np.isin(base_lam,cl)
  val=~np.isin(base_lam,cl);res=evaluate(cl,cxy,base_lam[val],base_xy[val]);res.update({'level':name,'calibration_count':int(len(cl)),'calibration_step_nm':h,'validation_source':'independent dense 0.125nm ray table; fit rows excluded'})
  levels.append(res)
 # Finest 0.125nm full-span calibration with independent interleaved local 0.0625nm validation.
 cl=base_lam;cxy=base_xy
 for name, inds in [('h0p25nm_local_independent',np.arange(0,len(local_lam),2)),('h0p125nm_local_independent',np.arange(len(local_lam)))]:
  if name.startswith('h0p25'): vlam=local_lam[inds];vxy=local_xy[inds]
  else:vlam=local_lam;vxy=local_xy
  res=evaluate(cl,cxy,vlam,vxy);res.update({'level':name,'calibration_count':len(cl),'calibration_step_nm':.125,'validation_source':'new independently traced local points at 0.0625nm spacing' if name.startswith('h0p25') else 'new independently traced local points at 0.0625nm spacing interleaved with full-span 0.125nm fit'})
  levels.append(res)
 OUT.mkdir(parents=True);(OUT/'local_independent_rays.json').write_text(json.dumps({'fiber':fiber,'order':target,'span_nm':[float(local_lam.min()),float(local_lam.max())],'step_nm':.0625,'rows':[{'wavelength_nm':float(l),'xy_mm':v.tolist()} for l,v in zip(local_lam,local_xy)],'source_node_table_sha256':sha(tabp),'wavefront_model_sha256':sha(mod)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 report={'status':'CHIEF_RAY_MAPPING_ADAPTIVE_DIAGNOSTIC_EMPIRICAL_HOLDOUT_ONLY','fiber':fiber,'order':target,'context_sha256':sha(CTX),'base_dense_ray_table_sha256':sha(RAYDOC),'source_node_table_sha256':sha(tabp),'wavefront_model_sha256':sha(mod),'dense_calibration_points_nm':[391.5,406.5],'extra_local_independent_trace_count':len(local_lam),'extra_local_step_nm':.0625,'levels':levels,'interpretation':['reported maxima are empirical errors on the stated held-out trace samples, not analytic bounds between them','all calculations are chief-ray geometry only; no full-core PSF propagation','even if local wavelength mapping is accurate, branch W/coverage/ROI and full-band FWHM remain unvalidated']}
 rp=OUT/'summary.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':report['status'],'levels':levels,'summary':str(rp),'summary_sha256':sha(rp),'elapsed_s':round(time.time()-start,2)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
