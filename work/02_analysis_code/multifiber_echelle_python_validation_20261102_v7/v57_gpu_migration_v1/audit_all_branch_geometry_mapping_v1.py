from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

ROOT=Path.cwd()
BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
OP=BASE/'v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json'
TAB=BASE.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
SCAN=BASE/'v57_candidate_envelope_fullcore_primaryNA_1nm_v1/order_samples.jsonl'
WAVE=CODE/'wavefront_huygens_pilot.py'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write_atomic(p,obj):
 p=Path(p);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');tmp.replace(p)
def scan_margins(path):
 out={};n=0
 with path.open('r',encoding='utf-8') as f:
  for line in f:
   n+=1;r=json.loads(line);key=(int(r['fiber']),int(r['order']));lam=float(r['wavelength_nm']);vals=[];all_n=0;ins=0
   for node in r.get('nodes',[]):
    for ray in node.get('ray_results',[]):
     all_n+=1
     if ray.get('state')=='in_array':
      ins+=1;vals.append(float(ray.get('array_edge_margin_px',float('nan'))))
   rec=out.setdefault(key,{'records':0,'n_in':0,'n_rays':0,'min_in_margin_px':None,'per_lambda':[]})
   rec['records']+=1;rec['n_in']+=ins;rec['n_rays']+=all_n
   if vals:
    v=min(vals);rec['min_in_margin_px']=v if rec['min_in_margin_px'] is None else min(rec['min_in_margin_px'],v)
    rec['per_lambda'].append({'wavelength_nm':lam,'min_in_margin_px':v,'in_array_rays':ins,'rays':all_n})
 return out,n
def map_metrics(cal_lam,cal_xy,test_lam,test_xy):
 if len(cal_lam)<3:return {'n_cal':len(cal_lam),'n_test':len(test_lam),'n_valid':0,'reason':'fewer than three calibration rays'}
 px=PchipInterpolator(cal_lam,cal_xy[:,0],extrapolate=False);py=PchipInterpolator(cal_lam,cal_xy[:,1],extrapolate=False)
 errs=[];pos=[];bad=0;rows=[]
 for lam,truth in zip(test_lam,test_xy):
  cen=np.array([float(px(lam)),float(py(lam))]);dv=np.array([float(px.derivative()(lam)),float(py.derivative()(lam))]);dn=float(np.linalg.norm(dv))
  if not math.isfinite(dn) or dn<=1e-12:bad+=1;continue
  tangent=dv/dn;s=((cal_xy-cen[None,:])@tangent)*1000.;st=float(((truth-cen)@tangent)*1000.)
  ds=np.diff(s)
  if not (np.all(ds>1e-7) or np.all(ds< -1e-7)) or st<s.min() or st>s.max():bad+=1;continue
  ix=np.argsort(s);pred=float(PchipInterpolator(s[ix],cal_lam[ix],extrapolate=False)(st));err=pred-float(lam);ce=float(np.linalg.norm(truth-cen)*1000.)
  errs.append(err);pos.append(ce);rows.append({'wavelength_nm':float(lam),'mapping_error_nm':err,'centerline_error_um':ce})
 if not errs:return {'n_cal':len(cal_lam),'n_test':len(test_lam),'n_valid':0,'invalid':bad}
 a=np.abs(errs);i=int(np.argmax(a));return {'n_cal':len(cal_lam),'n_test':len(test_lam),'n_valid':len(errs),'invalid':bad,'mapping_error_nm_max_abs':float(a[i]),'mapping_error_nm_p95_abs':float(np.quantile(a,.95)),'mapping_error_nm_max_signed':float(max(errs,key=abs)),'centerline_error_um_max':float(max(pos)),'centerline_error_um_p95':float(np.quantile(pos,.95)),'worst':rows[i]}
def branch_eval(key,cal_rows,hold_rows,node_table,w,grid_step=.5,test_step=.25):
 fiber,order=key;cal_lams=sorted(set(float(r['wavelength_nm']) for r in cal_rows));lo=min(cal_lams);hi=max(cal_lams)
 nodes=sorted([n for n in node_table if int(n['fiber'])==fiber],key=lambda n:int(n['node']))
 ox=float(np.median([n['field_x_mm']-n['offset_x_mm'] for n in nodes]));oy=float(np.median([n['field_y_mm']-n['offset_y_mm'] for n in nodes]));origin=np.array([ox,oy,0.])
 cg=np.arange(lo,hi+grid_step*.25,grid_step);cg=np.unique(np.r_[cg,cal_lams]);tg=np.arange(lo+test_step/2,hi,test_step);tg=np.unique(np.r_[tg,[float(r['wavelength_nm']) for r in hold_rows if lo<float(r['wavelength_nm'])<hi]])
 # Ensure no validation ray is used to fit the mapping.
 tg=np.array([x for x in tg if not np.any(np.isclose(cg,x,rtol=0,atol=1e-8))])
 wanted=np.unique(np.r_[cg,tg]);xy={};fails=[]
 for lam in wanted:
  q=w.chief_detector(origin,float(lam)/1000.,order)
  if q.get('status')=='ok' and 'xy' in q:xy[float(lam)]=np.asarray(q['xy'],float)
  else:fails.append({'wavelength_nm':float(lam),'status':q.get('status'),'reason':q.get('reason')})
 cl=np.array([x for x in cg if float(x) in xy]);cx=np.array([xy[float(x)] for x in cl]);tl=np.array([x for x in tg if float(x) in xy]);tx=np.array([xy[float(x)] for x in tl]);metrics=map_metrics(cl,cx,tl,tx)
 # Chief-ray curvature from a separate uniform 0.5-nm trace, in detector mm/nm^2.
 if len(cl)>=3:
  qx=PchipInterpolator(cl,cx[:,0]).derivative(2)(cl);qy=PchipInterpolator(cl,cx[:,1]).derivative(2)(cl);curv=np.hypot(qx,qy);ci=int(np.argmax(curv));curvature={'max_mm_per_nm2':float(curv[ci]),'at_nm':float(cl[ci])}
 else:curvature={'max_mm_per_nm2':None,'at_nm':None}
 return {'fiber':fiber,'order':order,'calibration_range_nm':[lo,hi],'manifest_calibration_rows':len(cal_rows),'manifest_holdout_rows':len(hold_rows),'calibration_step_nm':grid_step,'independent_test_step_nm':test_step,'traced_count':len(xy),'trace_failures':fails,'mapping':metrics,'curvature':curvature,'calibration_wavelengths_nm':cl.tolist(),'independent_test_wavelengths_nm':tl.tolist(),'centerline_xy_mm':cx.tolist(),'test_xy_mm':tx.tolist()}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--limit',type=int);a=ap.parse_args();out=a.output_dir.resolve()
 if out.exists():
  for f in ('checkpoint.json','branches.jsonl'):
   if not (out/f).exists():raise SystemExit(f'refusing unbound existing output directory: {out}')
 else:out.mkdir(parents=True)
 op=json.loads(OP.read_text(encoding='utf-8'));tab=json.loads(TAB.read_text(encoding='utf-8'))['nodes'];import collections
 cal=collections.defaultdict(list);hold=collections.defaultdict(list)
 for r in op['calibration_rows']:cal[(int(r['fiber']),int(r['order']))].append(r)
 for r in op['holdout_rows']:hold[(int(r['fiber']),int(r['order']))].append(r)
 sp=importlib.util.spec_from_file_location('wave_geom',WAVE);w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
 inputs={'operator_manifest_sha256':sha(OP),'source_node_table_sha256':sha(TAB),'wavefront_model_sha256':sha(WAVE),'scan_order_samples_sha256':sha(SCAN)}
 ck=out/'checkpoint.json';jpath=out/'branches.jsonl';done={}
 if ck.exists():
  old=json.loads(ck.read_text(encoding='utf-8'))
  if old.get('inputs')!=inputs:raise SystemExit('checkpoint input hash mismatch; preserve output')
  for line in jpath.read_text(encoding='utf-8').splitlines():
   r=json.loads(line);done[(r['fiber'],r['order'])]=r
 # Parse verified existing 1nm scan once; no propagation or rescan.
 margins,scan_lines=scan_margins(SCAN)
 keys=sorted(cal);todo=[k for k in keys if k not in done];limit=a.limit or len(todo);start=time.time();processed=0
 for key in todo[:limit]:
  rec=branch_eval(key,cal[key],hold.get(key,[]),tab,w)
  rec['coverage_1nm_scan']=margins.get(key,{'records':0,'n_in':0,'n_rays':0,'min_in_margin_px':None,'per_lambda':[]})
  rec['branch_calibration_roles']=[{'wavelength_nm':float(r['wavelength_nm']),'role':r.get('role'),'handoff_id':r.get('handoff_id')} for r in cal[key]]
  rec['holdout_roles']=[{'wavelength_nm':float(r['wavelength_nm']),'role':r.get('role'),'handoff_id':r.get('handoff_id')} for r in hold.get(key,[])]
  with jpath.open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
  done[key]=rec;processed+=1
  write_atomic(ck,{'status':'RUNNING','inputs':inputs,'branches_total':len(keys),'branches_done':len(done),'scan_lines':scan_lines,'last_branch':[key[0],key[1]],'elapsed_s':round(time.time()-start,2)})
 rows=[done[k] for k in sorted(done)];bad=[r for r in rows if r['mapping'].get('n_valid',0)==0 or r['trace_failures']]
 valid=[r for r in rows if r['mapping'].get('n_valid',0)>0]
 worst=sorted(valid,key=lambda r:r['mapping']['mapping_error_nm_max_abs'],reverse=True)[:25]
 lowmargin=sorted([r for r in rows if r['coverage_1nm_scan']['min_in_margin_px'] is not None],key=lambda r:r['coverage_1nm_scan']['min_in_margin_px'])[:25]
 report={'status':'ALL_BRANCH_GEOMETRY_COARSE_MAPPING_AUDIT' if len(done)==len(keys) else 'BRANCH_GEOMETRY_AUDIT_PARTIAL','inputs':inputs,'operator_branches':len(keys),'branches_done':len(done),'branches_uncovered':[[f,m] for f,m in keys if (f,m) not in done],'calibration_step_nm':.5,'independent_validation_step_nm':.25,'mapping_valid_branches':len(valid),'mapping_invalid_or_trace_failure_branches':len(bad),'max_empirical_mapping_error_nm':max((r['mapping']['mapping_error_nm_max_abs'] for r in valid),default=None),'worst_mapping_branches':[{'fiber':r['fiber'],'order':r['order'],'range_nm':r['calibration_range_nm'],'mapping':r['mapping'],'curvature':r['curvature'],'min_1nm_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px']} for r in worst],'lowest_1nm_coverage_margin_branches':[{'fiber':r['fiber'],'order':r['order'],'min_accepted_ray_margin_px':r['coverage_1nm_scan']['min_in_margin_px'],'scan_records':r['coverage_1nm_scan']['records']} for r in lowmargin],'trace_failure_branch_keys':[[r['fiber'],r['order']] for r in bad],'scan_lines':scan_lines,'branches_jsonl_sha256':sha(jpath),'elapsed_s_this_run':round(time.time()-start,2),'not_acceptance':True,'limitations':['chief-ray geometry and existing 1nm accepted-ray margin audit only','0.5nm calibration / 0.25nm heldout errors are empirical sampled maxima, not rigorous continuous bounds','does not establish PSF, fixed-aperture W, detector signal extraction, or resolution','handoff-side calibration is not a full independent handoff response simulation']}
 write_atomic(out/'summary.json',report);write_atomic(ck,{'status':report['status'],'inputs':inputs,'branches_total':len(keys),'branches_done':len(done),'scan_lines':scan_lines,'elapsed_s_this_run':round(time.time()-start,2),'summary_sha256':sha(out/'summary.json'),'branches_jsonl_sha256':sha(jpath)})
 print(json.dumps({k:report[k] for k in ('status','operator_branches','branches_done','branches_uncovered','mapping_valid_branches','mapping_invalid_or_trace_failure_branches','max_empirical_mapping_error_nm','worst_mapping_branches','lowest_1nm_coverage_margin_branches','elapsed_s_this_run')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
