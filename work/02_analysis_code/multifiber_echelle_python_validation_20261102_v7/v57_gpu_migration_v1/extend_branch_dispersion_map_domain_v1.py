from __future__ import annotations
import argparse,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write(p,o):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--context-dir',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);a=ap.parse_args()
 root=Path.cwd();code=root/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';res=root/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';tabp=res.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabp.read_text(encoding='utf-8'))
 if a.output_dir.exists():raise SystemExit('output directory exists; preserve it')
 spec=importlib.util.spec_from_file_location('wavefront_model',code/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 contexts=[('f5_m56_row0001.json',[391.25,406.75]),('f5_m56_row0005.json',[391.25,406.75])]
 nodes=sorted([x for x in tab['nodes'] if int(x['fiber'])==5],key=lambda x:int(x['node']))
 if len(nodes)!=37:raise SystemExit('source_node_count_not_37')
 origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in nodes]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in nodes]),0.])
 outrows=[]
 for name,extra_lams in contexts:
  src=a.context_dir/name;ctx=json.loads(src.read_text(encoding='utf-8'))
  if (int(ctx['fiber']),int(ctx['order']))!=(5,56) or ctx['centerline_status']!='branch_pchip_calibration':raise SystemExit('context_identity/status mismatch')
  xy=[];trace=[]
  for lam in extra_lams:
   q=w.chief_detector(origin,float(lam)/1000.,56)
   trace.append({'wavelength_nm':float(lam),'status':q.get('status'),'at':q.get('at'),'error':q.get('error')})
   if q.get('status')!='ok' or 'xy' not in q:raise SystemExit('mapping_support_chief_ray_failed '+json.dumps(trace,ensure_ascii=False))
   xy.append(np.asarray(q['xy'],float))
  center=np.asarray(ctx['centerxy_mm'],float);tangent=np.asarray(ctx['dispersion_vector_local'],float);tangent/=np.linalg.norm(tangent)
  old=ctx['branch_dispersion_map'];s=np.asarray(old['s_um'],float).tolist();lam=np.asarray(old['wavelength_nm'],float).tolist()
  for qlam,qxy in zip(extra_lams,xy):
   s.append(float(((qxy-center)@tangent)*1000.));lam.append(float(qlam))
  idx=np.argsort(s);ss=np.asarray(s)[idx];ll=np.asarray(lam)[idx]
  if np.any(np.diff(ss)<=1e-8) or np.any(np.diff(ll)<=0):raise SystemExit('extended_mapping_not_strictly_monotone')
  # Independent midpoint ray checks are not added to this fitted map.
  check_lams=[391.375,406.625];checks=[]
  mp=PchipInterpolator(ss,ll,extrapolate=False)
  for qlam in check_lams:
   q=w.chief_detector(origin,float(qlam)/1000.,56)
   if q.get('status')!='ok' or 'xy' not in q:raise SystemExit('mapping_domain_holdout_ray_failed '+str(qlam))
   qxy=np.asarray(q['xy'],float);q_s=float(((qxy-center)@tangent)*1000.);mapped=float(mp(q_s))
   checks.append({'wavelength_nm':qlam,'status':q.get('status'),'projected_s_um':q_s,'mapped_wavelength_nm':mapped,'error_nm':mapped-qlam})
  new=dict(ctx);new['branch_dispersion_map']={'s_um':ss.tolist(),'wavelength_nm':ll.tolist()}
  new['mapping_domain_extension']={'status':'DIAGNOSTIC_SUPPORT_ONLY','added_chief_ray_wavelengths_nm':extra_lams,'sample_records':trace,'independent_midpoint_checks':checks,'extension_runner_sha256':sha(Path(__file__)),'wavefront_model_sha256':sha(code/'wavefront_huygens_pilot.py'),'source_node_table_sha256':sha(tabp),'base_context_sha256':sha(src),'base_map_preserved_as_input':True,'response_calibration_rows_unchanged':True}
  dest=a.output_dir/(name.replace('.json','_mapped.json'));write(dest,new)
  outrows.append({'base_context':name,'base_context_sha256':sha(src),'extended_context':str(dest),'extended_context_sha256':sha(dest),'original_map_lambda_range_nm':[min(old['wavelength_nm']),max(old['wavelength_nm'])],'extended_map_lambda_range_nm':[float(ll.min()),float(ll.max())],'extended_map_s_range_um':[float(ss.min()),float(ss.max())],'independent_midpoint_checks':checks,'added_sample_trace':trace})
 summary={'status':'GEOMETRY_MAP_DOMAIN_EXTENSION_DIAGNOSTIC_ONLY','fiber':5,'order':56,'calibration_fit_knots_nm':[391.5,391.75,400.,406.25,406.5],'additional_support_knots_nm':[391.25,406.75],'independent_midpoint_checks_nm':[391.375,406.625],'rows':outrows,'limits':['does not alter the five response calibration keys','does not fit or use holdout response maps','must verify profile half-max crossings lie inside extended s domain before applying','diagnostic context only; no response acceptance']}
 write(a.output_dir/'summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

