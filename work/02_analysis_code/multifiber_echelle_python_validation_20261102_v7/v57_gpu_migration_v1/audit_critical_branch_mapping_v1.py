from __future__ import annotations
import hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';GPU=CODE/'v57_gpu_migration_v1';OP=RES/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json';TAB=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';WAVE=CODE/'wavefront_huygens_pilot.py';OUT=RES/'v57_branchctx_critical_branches_v1'
TARGETS={1:{'critical_nm':288.,'orders':[77,78,79]},2:{'critical_nm':373.,'orders':[59,60,61]},3:{'critical_nm':361.,'orders':[61,62,63]},4:{'critical_nm':455.,'orders':[49,50]},5:{'critical_nm':316.,'orders':[70,71,72]}}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def run():
 if OUT.exists():raise SystemExit(f'output exists; preserve it: {OUT}')
 op=json.loads(OP.read_text(encoding='utf-8'));tab=json.loads(TAB.read_text(encoding='utf-8'));sp=importlib.util.spec_from_file_location('wavefront',WAVE);w=importlib.util.module_from_spec(sp);sys.modules[sp.name]=w;sp.loader.exec_module(w);calgroups={};holdgroups={}
 for r in op['calibration_rows']:calgroups.setdefault((int(r['fiber']),int(r['order'])),[]).append(r)
 for r in op['holdout_rows']:holdgroups.setdefault((int(r['fiber']),int(r['order'])),[]).append(r)
 allout=[];start=time.time()
 for fiber,info in TARGETS.items():
  for order in info['orders']:
   key=(fiber,order);cal=calgroups.get(key,[]);hold=holdgroups.get(key,[])
   if len(cal)<3:allout.append({'fiber':fiber,'order':order,'status':'insufficient_calibration_rows','calibration_count':len(cal)});continue
   cal_lams=np.array(sorted(float(r['wavelength_nm']) for r in cal));lo=float(cal_lams.min());hi=float(cal_lams.max());dense=np.arange(lo,hi+0.0625001,.125);dense=np.unique(np.r_[dense,cal_lams,[float(r['wavelength_nm']) for r in hold]])
   nodes=[r for r in tab['nodes'] if int(r['fiber'])==fiber];origin=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in nodes]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in nodes]),0.]);trace={}
   for lam in dense:
    q=w.chief_detector(origin,float(lam)/1000.,order);trace[float(lam)]=q
   good_cal=[float(x) for x in cal_lams if trace[float(x)].get('status')=='ok' and 'xy' in trace[float(x)]]
   if len(good_cal)<3:allout.append({'fiber':fiber,'order':order,'status':'insufficient_valid_calibration','cal_count':len(good_cal)});continue
   cxy=np.array([trace[x]['xy'] for x in good_cal]);gl=np.array(good_cal);px=PchipInterpolator(gl,cxy[:,0],extrapolate=False);py=PchipInterpolator(gl,cxy[:,1],extrapolate=False);valid=[];invalid=[]
   for lam,q in trace.items():
    if lam in good_cal:continue
    if q.get('status')!='ok' or 'xy' not in q:invalid.append({'wavelength_nm':lam,'status':q.get('status'),'at':q.get('at')});continue
    true=np.asarray(q['xy'],float);center=np.array([px(lam),py(lam)]);dv=np.array([px.derivative()(lam),py.derivative()(lam)]);dn=np.linalg.norm(dv)
    if not np.isfinite(dn) or dn<=0:invalid.append({'wavelength_nm':lam,'reason':'zero_derivative'});continue
    t=dv/dn;s=((cxy-center[None,:])@t)*1000.;st=float(((true-center)@t)*1000.)
    if not np.all(np.diff(s)>1e-8):invalid.append({'wavelength_nm':lam,'reason':'nonmonotone_calibration_projection'});continue
    if st<s.min() or st>s.max():invalid.append({'wavelength_nm':lam,'reason':'outside_calibration_map'});continue
    pred=float(PchipInterpolator(s,gl,extrapolate=False)(st));valid.append({'wavelength_nm':lam,'centerline_error_um':float(np.linalg.norm((true-center))*1000.),'mapping_error_nm':pred-lam,'is_operator_holdout':any(abs(float(r['wavelength_nm'])-lam)<1e-9 for r in hold)})
   ce=np.array([v['centerline_error_um'] for v in valid]);me=np.array([v['mapping_error_nm'] for v in valid]);maxrow=max(valid,key=lambda v:abs(v['mapping_error_nm'])) if valid else None
   crit=info['critical_nm'];critrow=min(valid,key=lambda v:abs(v['wavelength_nm']-crit)) if valid else None
   holdresults=[]
   for r in hold:
    lam=float(r['wavelength_nm']);match=next((v for v in valid if abs(v['wavelength_nm']-lam)<1e-9),None);holdresults.append({'wavelength_nm':lam,'role':r['role'],'validated':match is not None,'centerline_error_um':match['centerline_error_um'] if match else None,'mapping_error_nm':match['mapping_error_nm'] if match else None})
   allout.append({'fiber':fiber,'order':order,'status':'GEOMETRY_DIAGNOSTIC_ONLY','critical_coverage_pair_nm':crit,'calibration_wavelengths_nm':gl.tolist(),'calibration_count':len(gl),'calibration_range_nm':[float(gl.min()),float(gl.max())],'holdout_wavelengths_nm':[float(r['wavelength_nm']) for r in hold],'dense_validation_count':len(valid),'dense_step_nm':.125,'invalid_count':len(invalid),'invalid_examples':invalid[:5],'centerline_error_um_max':float(ce.max()) if len(ce) else None,'mapping_error_nm_min':float(me.min()) if len(me) else None,'mapping_error_nm_max':float(me.max()) if len(me) else None,'mapping_error_nm_max_abs':float(np.max(np.abs(me))) if len(me) else None,'worst_mapping_row':maxrow,'near_critical_pair_validation':critrow,'holdout_checks':holdresults,'not_acceptance':True})
 OUT.mkdir(parents=True);rp=OUT/'summary.json';report={'status':'CRITICAL_BRANCH_CHIEF_RAY_MAPPING_SCREEN_NOT_ACCEPTANCE','operator_manifest_sha256':sha(OP),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(WAVE),'branch_count':len(allout),'branches':allout,'elapsed_s':round(time.time()-start,2),'limitations':['chief-ray geometry only, no full-core response or fixed-extraction W','0.125 nm validation grid gives empirical checks, not a rigorous continuous error bound','branches selected from five 1nm coverage-minimum neighborhoods; not all 375 branches','coverage scan tracks finite traced-ray geometry and is not physical order-efficiency or signal coverage proof']};rp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':report['status'],'branches':len(allout),'summary':str(rp),'summary_sha256':sha(rp),'elapsed_s':report['elapsed_s'],'per_branch':[{'fiber':b.get('fiber'),'order':b.get('order'),'status':b.get('status'),'cal_count':b.get('calibration_count'),'cal_range':b.get('calibration_range_nm'),'max_map_err':b.get('mapping_error_nm_max_abs'),'invalid':b.get('invalid_count')} for b in allout]},ensure_ascii=False,indent=2))
if __name__=='__main__':run()
