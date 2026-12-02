from __future__ import annotations
import argparse,hashlib,json,collections
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def write_json(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--operator-manifest',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--fiber',type=int);ap.add_argument('--order',type=int);a=ap.parse_args()
 root=Path.cwd();op_path=a.operator_manifest.resolve();op=json.loads(op_path.read_text(encoding='utf-8'));opsha=sha(op_path)
 code=root/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';res=root/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';tabp=res.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(tabp.read_text(encoding='utf-8'))
 import importlib.util
 spec=importlib.util.spec_from_file_location('wavefront_model',code/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
 cal_by=collections.defaultdict(list);hold_by=collections.defaultdict(list)
 for r in op['calibration_rows']:cal_by[(int(r['fiber']),int(r['order']))].append(r)
 for r in op['holdout_rows']:hold_by[(int(r['fiber']),int(r['order']))].append(r)
 out=a.output_dir
 if out.exists():raise SystemExit(f'output directory exists; preserve rather than overwrite: {out}')
 out.mkdir(parents=True)
 rows=[]; branch_summaries=[]
 for branch,cal in sorted(cal_by.items()):
  fiber,order=branch
  if a.fiber is not None and fiber!=a.fiber:continue
  if a.order is not None and order!=a.order:continue
  nodes=sorted([x for x in tab['nodes'] if int(x['fiber'])==fiber],key=lambda x:int(x['node']))
  if len(nodes)!=37:raise SystemExit(f'f{fiber} source node count is {len(nodes)}, expected 37')
  origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in nodes]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in nodes]),0.])
  cal_lams=sorted(set(float(r['wavelength_nm']) for r in cal))
  if len(cal_lams)<2:raise SystemExit(f'branch {branch} has fewer than two calibration wavelengths')
  xy=[]
  for lam in cal_lams:
   q=w.chief_detector(origin,lam/1000.,order)
   if q.get('status')!='ok' or 'xy' not in q:raise SystemExit(f'chief-ray calibration failed branch={branch} wavelength={lam}: {q}')
   xy.append(np.asarray(q['xy'],float))
  xy=np.asarray(xy);cal_lams_arr=np.asarray(cal_lams,float)
  curve={'wavelength_nm':cal_lams,'center_xy_mm':xy.tolist()}
  curve_sha=hashlib.sha256(json.dumps(curve,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest().upper()
  px=PchipInterpolator(cal_lams_arr,xy[:,0],extrapolate=False);py=PchipInterpolator(cal_lams_arr,xy[:,1],extrapolate=False)
  all_rows=cal+hold_by.get(branch,[])
  branch_s_ranges=[]
  branch_holdout_residuals=[]
  for row_index,r in enumerate(all_rows,1):
   lam=float(r['wavelength_nm']);center=np.array([float(px(lam)),float(py(lam))]);dv=np.array([float(px.derivative()(lam)),float(py.derivative()(lam))]);norm=np.linalg.norm(dv)
   if not np.isfinite(norm) or norm<=0:raise SystemExit(f'zero PCHIP derivative branch={branch} wavelength={lam}')
   tangent=dv/norm
   # Project branch chief-ray samples onto the local dispersion tangent, then freeze
   # a monotone inverse PCHIP s->lambda for the fixed extraction profile.
   s_um=((xy-center[None,:])@tangent)*1000.
   sort=np.argsort(s_um);s_sorted=s_um[sort];lam_sorted=cal_lams_arr[sort]
   branch_s_ranges.append((float(s_sorted.min()),float(s_sorted.max())))
   if np.any(np.diff(s_sorted)<=1e-9) or np.any(np.diff(lam_sorted)<=0):raise SystemExit(f'nonmonotone chief-ray dispersion map branch={branch} target={lam}; s={s_sorted.tolist()}')
   direct=w.chief_detector(origin,lam/1000.,order)
   if direct.get('status')!='ok' or 'xy' not in direct:raise SystemExit(f'target chief-ray check failed branch={branch} wavelength={lam}: {direct}')
   residual=float(np.linalg.norm((np.asarray(direct['xy'],float)-center))*1000.)
   if str(r.get('role','')).endswith('holdout'):branch_holdout_residuals.append(residual)
   rec={k:r.get(k) for k in ('fiber','order','wavelength_nm','role','handoff_id','bracket_nm')}
   rec.update({'centerline_status':'branch_pchip_calibration','operator_manifest_sha256':opsha,'centerline_curve_id':f'f{fiber}_m{order}_chief_ray_pchip_v1','centerline_curve_sha256':curve_sha,'centerline_calibration_wavelengths_nm':cal_lams,'centerxy_mm':center.tolist(),'dispersion_vector_local':tangent.tolist(),'dispersion_um_per_nm':float(norm*1000.),'branch_dispersion_map':{'s_um':s_sorted.tolist(),'wavelength_nm':lam_sorted.tolist()},'centerline_holdout_residual_um':residual if str(r.get('role','')).endswith('holdout') else None,'calibration_target_residual_um':residual if not str(r.get('role','')).endswith('holdout') else None,'mapping_extrapolated':bool(lam<cal_lams_arr.min() or lam>cal_lams_arr.max()),'context_builder_sha256':sha(Path(__file__)),'source_node_table_sha256':sha(tabp),'wavefront_model_sha256':sha(code/'wavefront_huygens_pilot.py')})
   dest=out/f'f{fiber}_m{order}_row{row_index:04d}.json'
   write_json(dest,rec)
   rows.append({'fiber':fiber,'order':order,'wavelength_nm':lam,'role':r['role'],'handoff_id':r.get('handoff_id'),'context_path':str(dest),'context_sha256':sha(dest)})
  branch_summaries.append({'fiber':fiber,'order':order,'calibration_samples':len(cal_lams),'calibration_rows':len(cal),'holdout_rows':len(hold_by.get(branch,[])),'centerline_curve_sha256':curve_sha,'all_response_mapping_s_um_union_minmax':[min(x[0] for x in branch_s_ranges),max(x[1] for x in branch_s_ranges)],'holdout_centerline_residual_um_max':max(branch_holdout_residuals) if branch_holdout_residuals else None})
 manifest=out/'response_context_manifest.jsonl'
 manifest.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in sorted(rows,key=lambda r:(r['fiber'],r['order'],r['wavelength_nm'],r['role'],str(r.get('handoff_id'))))),encoding='utf-8')
 summary={'status':'CONTEXTS_BUILT_REQUIRES_MONOTONICITY_AND_HOLDOUT_REVIEW','operator_manifest_sha256':opsha,'context_builder_sha256':sha(Path(__file__)),'source_node_table_sha256':sha(tabp),'wavefront_model_sha256':sha(code/'wavefront_huygens_pilot.py'),'row_count':len(rows),'branch_count':len(branch_summaries),'branches':branch_summaries,'response_context_manifest':str(manifest),'response_context_manifest_sha256':sha(manifest),'not_acceptance':True,'limits':['chief-ray context generation only; does not run full-core response simulation','PCHIP map uses available calibration chief-ray rows and errors on nonmonotonic projected dispersion','extrapolation at wavelengths outside each branch calibration span is flagged and needs explicit review']}
 write_json(out/'summary.json',summary);print(json.dumps({'status':summary['status'],'rows':len(rows),'branches':len(branch_summaries),'manifest_sha256':summary['response_context_manifest_sha256'],'summary':str(out/'summary.json')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
