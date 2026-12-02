from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';GPU=CODE/'v57_gpu_migration_v1';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';CTX=RES/'v57_branchctx_f5m56_v2/f5_m56_row0003.json';OUT=RES/'v57_branchctx_f5m56_v2/dense_geometry_diagnostic_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
 if OUT.exists():raise SystemExit(f'output exists; preserve it: {OUT}')
 ctx=json.loads(CTX.read_text(encoding='utf-8'));mod=CODE/'wavefront_huygens_pilot.py';sp=importlib.util.spec_from_file_location('wavefront',mod);w=importlib.util.module_from_spec(sp);sys.modules[sp.name]=w;sp.loader.exec_module(w)
 tabp=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabp.read_text(encoding='utf-8'));nodes=[r for r in tab['nodes'] if int(r['fiber'])==5];origin=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in nodes]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in nodes]),0.])
 sparse=np.asarray(ctx['centerline_calibration_wavelengths_nm'],float); dense=np.arange(float(sparse.min()),float(sparse.max())+0.0625001,0.125); rows=[]; start=time.time()
 for lam in dense:
  q=w.chief_detector(origin,float(lam)/1000.,int(ctx['order']))
  if q.get('status')!='ok' or 'xy' not in q:raise SystemExit(f'chief ray invalid at {lam}nm: {q}')
  xy=np.asarray(q['xy'],float);rows.append({'wavelength_nm':float(lam),'x_mm':float(xy[0]),'y_mm':float(xy[1])})
 xy=np.asarray([[r['x_mm'],r['y_mm']] for r in rows]);lams=np.asarray([r['wavelength_nm'] for r in rows]);spidx=[int(np.argmin(abs(lams-t))) for t in sparse]
 if any(abs(lams[i]-t)>1e-9 for i,t in zip(spidx,sparse)):raise SystemExit('sparse calibration wavelengths not contained in dense scan')
 spxy=xy[spidx];px=PchipInterpolator(sparse,spxy[:,0],extrapolate=False);py=PchipInterpolator(sparse,spxy[:,1],extrapolate=False);center=np.array([px(400.),py(400.)]);tangent=np.array([px.derivative()(400.),py.derivative()(400.)]);tangent/=np.linalg.norm(tangent)
 pred=np.column_stack((px(lams),py(lams)));center_res=np.linalg.norm((xy-pred)*1000.,axis=1);s_um=((xy-center)@tangent)*1000.;order=np.argsort(s_um)
 if np.any(np.diff(s_um)<=0):raise SystemExit('dense direct chief-ray projection not monotone')
 inv=PchipInterpolator(s_um[order],lams[order],extrapolate=False);lambdamap_err=inv(s_um)-lams
 densepx=PchipInterpolator(lams,xy[:,0],extrapolate=False);densepy=PchipInterpolator(lams,xy[:,1],extrapolate=False);dense_tangent=np.array([densepx.derivative()(400.),densepy.derivative()(400.)]);dense_slope=float(np.linalg.norm(dense_tangent)*1000.);sparse_slope=float(np.linalg.norm([px.derivative()(400.),py.derivative()(400.)])*1000.)
 hold=[391.625,406.375];holdreports=[]
 for h in hold:
  i=int(np.argmin(abs(lams-h)));holdreports.append({'wavelength_nm':h,'position_residual_um':float(center_res[i]),'inverse_lambda_residual_nm':float(lambdamap_err[i])})
 fwhm_um=56.62136660791396
 OUT.mkdir(parents=True);(OUT/'dense_chief_rays.json').write_text(json.dumps({'fiber':5,'order':56,'physical_origin_mm':origin.tolist(),'source_node_table_sha256':sha(tabp),'wavefront_model_sha256':sha(mod),'context_sha256':sha(CTX),'rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 report={'status':'DENSE_CHIEF_RAY_GEOMETRY_DIAGNOSTIC_NOT_FULLCORE_OR_ACCEPTANCE','fiber':5,'order':56,'wavelength_span_nm':[float(lams.min()),float(lams.max())],'step_nm':0.125,'sample_count':len(rows),'sparse_branch_calibration_wavelengths_nm':sparse.tolist(),'context_sparse_pchip_slope_um_per_nm':sparse_slope,'dense_0p125nm_chief_pchip_slope_um_per_nm':dense_slope,'relative_slope_difference':(sparse_slope-dense_slope)/dense_slope,'dense_fit_centerline_residual_um_max':float(center_res.max()),'dense_fit_centerline_residual_um_p95':float(np.quantile(center_res,.95)),'dense_s_to_lambda_inverse_error_nm_max':float(np.max(np.abs(lambdamap_err))),'dense_s_to_lambda_inverse_error_nm_p95':float(np.quantile(np.abs(lambdamap_err),.95)),'handoff_holdout_geometry':holdreports,'branch_pchip_profile_spatial_fwhm_um':fwhm_um,'fwhm_nm_using_sparse_context_slope':fwhm_um/sparse_slope,'fwhm_nm_using_dense_chief_slope':fwhm_um/dense_slope,'elapsed_s':round(time.time()-start,2),'input_hashes':{'context':sha(CTX),'source_node_table':sha(tabp),'wavefront_model':sha(mod)},'limitations':['dense chief-ray geometry is diagnostic only, no PSF/full-core intensity propagation','0.125 nm samples are not a substitute for all operator calibration/holdout rows','does not address ROI truncation, orders/throughput, pixel quadrature convergence, or all-band resolution']}
 rp=OUT/'summary.json';rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':report['status'],'rows':len(rows),'sparse_slope':sparse_slope,'dense_slope':dense_slope,'rel':report['relative_slope_difference'],'max_center_res_um':report['dense_fit_centerline_residual_um_max'],'max_lambda_map_error_nm':report['dense_s_to_lambda_inverse_error_nm_max'],'summary':str(rp),'summary_sha256':sha(rp)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
