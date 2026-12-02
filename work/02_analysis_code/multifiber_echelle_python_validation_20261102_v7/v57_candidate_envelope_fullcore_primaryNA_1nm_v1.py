from __future__ import annotations
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
NODES_FILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
BINDING=RES/'input_binding.json'; PRESCRIPTION=RES/'prescription_table_v57.json'
IDENTITY_AUDIT=RES/'v57_surface_material_binding_audit_v1/summary.json'
GEOMETRY=RES/'v57_fullband_geometry_coarse_2nm.json'
SEED=RES/'v57_fullband_core_na_candidate_grid_v1/order_samples.jsonl'
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json'
OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_v1'
HALF=36.864; PITCH=.009; PRIMARY_NA=.00625; FIBERS=range(1,6); ORDER_RANGE=range(37,112)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest().upper()
def input_hashes():
 return {'runner':sha(__file__),'trace_code':sha(CODE/'wavefront_huygens_pilot.py'),'schedule':sha(SCHED),
         'source_node_table':sha(NODES_FILE),'v57_zmx':sha(MODEL),'v53_surface_table':sha(TABLE),
         'input_binding':sha(BINDING),'prescription_table':sha(PRESCRIPTION),'binding_audit':sha(IDENTITY_AUDIT),
         'coarse_all_order_geometry':sha(GEOMETRY),'candidate_seed':sha(SEED)}
def build_tasks(schedule):
 lambdas=list(range(200,601)); assigned={}
 for f in FIBERS:
  for lam in lambdas:
   ms=sorted({int(x['order']) for x in schedule['branch_segment_minima']
              if int(x['fiber'])==f and float(x['segment_nm'][0])-1e-9<=lam<=float(x['segment_nm'][1])+1e-9})
   if not ms: raise RuntimeError(f'No frozen schedule order for fiber={f}, lambda={lam} nm')
   for m in ms: assigned[(f,float(lam),m)]={'roles':['assigned_schedule_order'],'assigned_orders':ms}
 expanded={k:{'roles':list(v['roles']),'assigned_orders':list(v['assigned_orders'])} for k,v in assigned.items()}
 for (f,lam,m),v in list(assigned.items()):
  for neighbor in (m-1,m+1):
   if neighbor in ORDER_RANGE:
    key=(f,lam,neighbor)
    expanded.setdefault(key,{'roles':[],'assigned_orders':list(v['assigned_orders'])})
    if 'adjacent_order_sensitivity' not in expanded[key]['roles']: expanded[key]['roles'].append('adjacent_order_sensitivity')
 tasks=sorted(expanded)
 return assigned,expanded,tasks
def edge_margin(local,surface):
 ap=surface.get('aperture')
 if not ap or local is None:return None
 v=np.asarray(local[:2],float)-np.array([ap.get('dx',0.),ap.get('dy',0.)])
 if ap['type']=='circle': return float(ap['radius']-np.linalg.norm(v))
 if ap['type']=='rect': return float(np.min(np.asarray(ap['half'],float)-np.abs(v)))
 return None
def trace(origin,d,lam_nm,m,DET):
 try:q=w.trace_path(origin,d,lam_nm/1000.,m)
 except Exception as e:return {'state':'exception','first_loss':'exception','error':type(e).__name__,'detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':None}
 if q.get('status')!='ok':
  at=q.get('at'); apm=edge_margin(q.get('local'),w.SURF[at]) if at in w.SURF else None
  return {'state':str(q.get('status')),'first_loss':at,'detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':apm}
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:return {'state':'parallel_detector','first_loss':'detector_plane','detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':None}
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:return {'state':'behind_detector','first_loss':'detector_plane','detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':None}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2]
 mm=float(HALF-max(abs(float(xy[0])),abs(float(xy[1]))))
 apm=min((edge_margin(h['local'],w.SURF[h['surface']]) for h in q['hits'] if edge_margin(h['local'],w.SURF[h['surface']]) is not None),default=None)
 return {'state':'in_array' if mm>=0 else 'outside_array','first_loss':None if mm>=0 else 'active_detector_edge',
         'detector_xy_mm':[float(xy[0]),float(xy[1])],'array_edge_margin_mm':mm,'array_edge_margin_px':mm/PITCH,
         'clear_aperture_margin_mm':apm}
def run():
 pa=argparse.ArgumentParser(description='Frozen-schedule 1 nm full-core finite-grid screening; prepare only unless --run is explicit.')
 pa.add_argument('--prepare-only',action='store_true',help='write/read task manifest and exit without ray tracing (default)')
 pa.add_argument('--run',action='store_true',help='execute missing tasks in the independent output directory')
 args=pa.parse_args()
 if args.run and args.prepare_only: pa.error('choose either --run or --prepare-only')
 schedule=json.loads(SCHED.read_text(encoding='utf-8')); source=json.loads(NODES_FILE.read_text(encoding='utf-8'))['nodes']
 nodes={f:sorted([x for x in source if int(x['fiber'])==f],key=lambda q:int(q['node'])) for f in FIBERS}
 assert all(len(nodes[f])==37 for f in FIBERS)
 assigned,expanded,tasks=build_tasks(schedule)
 meta={'identity':'v57 frozen LSF schedule 1nm full-core finite-grid coverage envelope plus adjacent-order sensitivity; not P4 A/B',
       'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','wavelength_nm':[200,600,1],'fiber_ids':list(FIBERS),
       'assigned_schedule_tasks':len(assigned),'candidate_plus_adjacent_tasks':len(expanded),'candidate_plus_adjacent_rays':len(expanded)*37*16,
       'orders_m37_to_m111':list(ORDER_RANGE),'source_nodes_per_fiber':37,'angular_rule':'w.angle_rule(2,8,0.00625): 16 equal-solid-angle direction-cosine cell centers',
       'detector_margin_px_formula':'(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009; detector margin saved in mm and px separately',
       'candidate_schedule_input':str(SCHED.relative_to(ROOT)),'adjacent_order_rule':'include m-1 and m+1 at every assigned (fiber,lambda,m), clipped to m37..m111; label role separately',
       'physical_limits':'finite 1nm wavelengths and 16 NA directions; no continuous-domain error bound, no diffraction efficiency/PSF, no mechanical solids (BODIES={})',
       'input_sha256':input_hashes()}
 OUT.mkdir(parents=True,exist_ok=True); manifest=OUT/'task_manifest.json'
 if manifest.exists():
  old=json.loads(manifest.read_text(encoding='utf-8'))
  if old.get('metadata',{}).get('input_sha256')!=meta['input_sha256']: raise RuntimeError('manifest input identity mismatch; preserve old and use new output version')
 else:
  manifest.write_text(json.dumps({'metadata':meta,'assigned_tasks':[{'fiber':f,'wavelength_nm':lam,'order':m} for f,lam,m in sorted(assigned)],
                                  'expanded_tasks':[{'fiber':f,'wavelength_nm':lam,'order':m,'roles':expanded[(f,lam,m)]['roles'],'assigned_orders':expanded[(f,lam,m)]['assigned_orders']} for f,lam,m in tasks]},indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 if not args.run:
  print(json.dumps({'stage':'prepare_only','manifest':str(manifest.relative_to(ROOT)),'manifest_sha256':sha(manifest),
                    'assigned_tasks':len(assigned),'expanded_tasks':len(expanded),'expanded_rays':len(expanded)*37*16,
                    'wavelength_count':401,'all_fiber_lambda_pairs_have_assignment':True,'no_ray_tracing_started':True},indent=2))
  return
 DET=w.SURF['Fixed_8192_detector']; dirs,dir_weights=w.angle_rule(2,8,PRIMARY_NA); assert len(dirs)==16
 rows=OUT/'order_samples.jsonl'; cp=OUT/'checkpoint.json'; coverage=OUT/'coverage_by_fiber_wavelength.jsonl'
 done=set()
 if rows.exists():
  with rows.open('r',encoding='utf-8') as fh:
   for line in fh:
    r=json.loads(line); done.add((int(r['fiber']),float(r['wavelength_nm']),int(r['order'])))
 missing=[k for k in tasks if k not in done]; start=time.time()
 if cp.exists():
  prior=json.loads(cp.read_text(encoding='utf-8'))
  if prior['metadata']['input_sha256']!=meta['input_sha256']: raise RuntimeError('checkpoint input hash mismatch')
 else:
  cp.write_text(json.dumps({'metadata':meta,'stage':'initialized','completed':len(done),'total':len(tasks)},indent=2)+'\n',encoding='utf-8')
 for ix,(f,lam,m) in enumerate(missing,1):
  nrows=[]
  for src in nodes[f]:
   origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.])
   ray_results=[trace(origin,d,lam,m,DET) for d in dirs]
   mask=sum((1<<j) for j,r in enumerate(ray_results) if r['state']=='in_array')
   nrows.append({'node':int(src['node']),'area_weight':float(src['area_weight']),'accepted_directions':mask.bit_count(),
                 'n_directions':len(dirs),'accepted_mask_hex':format(mask,'04X'),'ray_results':ray_results})
  rec={'fiber':f,'wavelength_nm':lam,'order':m,'roles':expanded[(f,lam,m)]['roles'],
       'assigned_schedule_orders':expanded[(f,lam,m)]['assigned_orders'],'nodes':nrows}
  with rows.open('a',encoding='utf-8') as fh:fh.write(json.dumps(rec,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');fh.flush()
  done.add((f,lam,m))
  if len(done)%25==0 or len(done)==len(tasks):
   tmp=cp.with_suffix('.json.tmp');tmp.write_text(json.dumps({'metadata':meta,'stage':'running','completed':len(done),'total':len(tasks),
          'completed_rays':len(done)*37*16,'current':[f,lam,m],'rows_sha256':sha(rows),'elapsed_s':time.time()-start},indent=2)+'\n',encoding='utf-8');os.replace(tmp,cp)
   print(json.dumps({'completed':len(done),'total':len(tasks),'current':[f,lam,m],'elapsed_s':round(time.time()-start,1)}),flush=True)
 # Aggregate exact direction counts; keep assigned-order and expanded-order unions separate.
 grouped={}
 with rows.open('r',encoding='utf-8') as fh:
  for line in fh:
   rec=json.loads(line); grouped.setdefault((rec['fiber'],rec['wavelength_nm']),[]).append(rec)
 with coverage.open('w',encoding='utf-8') as out:
  for (f,lam),rr in sorted(grouped.items()):
   per_node=[]
   for node in nodes[f]:
    nid=int(node['node']);base_mask=0;expanded_mask=0
    for rec in rr:
     rec_node=rec['nodes'][nid-1];mask=int(rec_node['accepted_mask_hex'],16);expanded_mask|=mask
     if 'assigned_schedule_order' in rec['roles']:base_mask|=mask
    per_node.append({'node':nid,'area_weight':float(node['area_weight']),'assigned_accepted_count':base_mask.bit_count(),
                     'expanded_accepted_count':expanded_mask.bit_count(),'n_directions':16})
   raw_base=sum(x['assigned_accepted_count'] for x in per_node);raw_exp=sum(x['expanded_accepted_count'] for x in per_node)
   area_base=sum(x['area_weight']*x['assigned_accepted_count'] for x in per_node)/(37*16)
   area_exp=sum(x['area_weight']*x['expanded_accepted_count'] for x in per_node)/(37*16)
   out.write(json.dumps({'fiber':f,'wavelength_nm':lam,'assigned_orders':sorted({r['order'] for r in rr if 'assigned_schedule_order' in r['roles']}),
     'tested_adjacent_orders':sorted({r['order'] for r in rr if 'adjacent_order_sensitivity' in r['roles']}),
     'raw_assigned_accepted_over_592':raw_base,'raw_expanded_union_accepted_over_592':raw_exp,
     'area_weighted_assigned_union_fraction':area_base,'area_weighted_expanded_union_fraction':area_exp,'nodes':per_node},separators=(',',':'),ensure_ascii=False)+'\n')
 summary={'metadata':meta,'completed_order_samples':len(done),'expected_order_samples':len(tasks),'ray_traces':len(done)*37*16,
          'fiber_wavelength_pairs':len(grouped),'rows_sha256':sha(rows),'coverage_sha256':sha(coverage),
          'status':'finite 1nm/sampled-NA geometry screen only; not continuous-band or physical-obscuration proof'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 tmp=cp.with_suffix('.json.tmp');tmp.write_text(json.dumps({'metadata':meta,'stage':'complete','completed':len(done),'total':len(tasks),
   'completed_rays':len(done)*37*16,'rows_sha256':sha(rows),'coverage_sha256':sha(coverage),'summary_sha256':sha(sp)},indent=2)+'\n',encoding='utf-8');os.replace(tmp,cp)
 print(json.dumps({'stage':'complete','summary':str(sp.relative_to(ROOT)),'summary_sha256':sha(sp)},indent=2))
if __name__=='__main__': run()
