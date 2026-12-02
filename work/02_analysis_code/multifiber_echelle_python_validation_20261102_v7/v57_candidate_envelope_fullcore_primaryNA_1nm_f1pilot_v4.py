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
ALLORDER=RES/'v57_allorder_fullcore_primaryNA_2nm_v1'
ALL_ROWS=ALLORDER/'order_samples.jsonl'; ALL_CP=ALLORDER/'checkpoint.json'; ALL_SUM=ALLORDER/'summary.json'
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json'
OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4'
HALF=36.864; PITCH=.009; PRIMARY_NA=.00625; FIBERS=(1,); ORDER_RANGE=range(37,112)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest().upper()
def input_hashes(all_hashes):
 return {'runner':sha(__file__),'trace_code':sha(CODE/'wavefront_huygens_pilot.py'),'schedule':sha(SCHED),
         'source_node_table':sha(NODES_FILE),'v57_zmx':sha(MODEL),'v53_surface_table':sha(TABLE),
         'input_binding':sha(BINDING),'prescription_table':sha(PRESCRIPTION),'binding_audit':sha(IDENTITY_AUDIT),
         'coarse_all_order_geometry':sha(GEOMETRY),'candidate_seed':sha(SEED),**all_hashes}
def load_non_candidate_hits():
 manifest=json.loads(ALL_SUM.read_text(encoding='utf-8'))
 if manifest.get('snapshot_stable') is not True:
  raise RuntimeError('source prefix is not a stable frozen snapshot')
 rowhash=sha(ALL_ROWS); cp_hash=sha(ALL_CP)
 if manifest.get('jsonl_sha256')!=rowhash or manifest.get('checkpoint_sha256')!=cp_hash:
  raise RuntimeError('snapshot JSONL/checkpoint hash mismatch')
 expected={(1,float(lam),m) for lam in range(200,601,2) for m in ORDER_RANGE}
 risk={}; exception_orders={}; exceptions=0; rows=0; keys=set(); fiber1_keys=set()
 with ALL_ROWS.open('r',encoding='utf-8') as fh:
  for line in fh:
   r=json.loads(line); rows+=1
   if int(r['fiber'])!=1: continue
   key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   if key in keys: raise RuntimeError(f'duplicate fiber1 key {key}')
   keys.add(key); fiber1_keys.add(key); f,lam,m=key
   if not 200<=lam<=600 or abs((lam-200.)/2-round((lam-200.)/2))>1e-8: raise RuntimeError(f'bad fiber1 coarse wavelength {lam}')
   hit=any(int(n.get('accepted_direction_mask_hex','0'),16)!=0 for n in r['nodes'])
   if not r.get('candidate_schedule_order',False) and hit: risk.setdefault((f,lam),set()).add(m)
   exc=sum(int(n.get('first_loss_counts',{}).get('exception',0)) for n in r['nodes'])
   exceptions+=exc
   if exc: exception_orders.setdefault((f,lam),set()).add(m)
 if fiber1_keys!=expected:
  missing=expected-fiber1_keys; extra=fiber1_keys-expected
  raise RuntimeError(f'fiber1 prefix incomplete: got={len(fiber1_keys)} expected={len(expected)} missing={len(missing)} extra={len(extra)}')
 return risk,exception_orders,{'rows_in_snapshot':rows,'fiber1_rows':len(fiber1_keys),'unique_fiber1_keys':len(fiber1_keys),
   'fiber1_expected_keys':len(expected),'fiber1_complete_2nm_grid':True,'allorder_2nm_rows_sha256':rowhash,
   'snapshot_checkpoint_sha256':cp_hash,'snapshot_manifest_sha256':sha(ALL_SUM),
   'order_samples_sha256':rowhash,'checkpoint_sha256':cp_hash,'summary_sha256':sha(ALL_SUM),
   'noncandidate_hit_keys':sum(len(v) for v in risk.values()),'noncandidate_hit_lambda_pairs':len(risk),
   'legacy_exception_ray_count':exceptions,'legacy_exception_order_keys':sum(len(v) for v in exception_orders.values()),
   'legacy_exception_lambda_pairs':len(exception_orders),'snapshot_checkpoint_hash_bound_to_entire_scan':bool(manifest.get('checkpoint_rows_hash_matches_snapshot'))}

def build_tasks(schedule,risk_by_coarse_lambda,exception_by_coarse_lambda):
 lambdas=list(range(200,601)); assigned={}
 for f in FIBERS:
  for lam in lambdas:
   ms=sorted({int(x['order']) for x in schedule['branch_segment_minima']
              if int(x['fiber'])==f and float(x['segment_nm'][0])-1e-9<=lam<=float(x['segment_nm'][1])+1e-9})
   if not ms: raise RuntimeError(f'No frozen schedule order for fiber={f}, lambda={lam} nm')
   for m in ms: assigned[(f,float(lam),m)]={'roles':['assigned_schedule_order'],'assigned_orders':ms,'risk_source_lambdas':[]}
 expanded={k:{'roles':list(v['roles']),'assigned_orders':list(v['assigned_orders']),'risk_source_lambdas':[],'exception_source_lambdas':[]} for k,v in assigned.items()}
 for f in FIBERS:
  for lam in lambdas:
   ms=sorted({int(x['order']) for x in schedule['branch_segment_minima']
              if int(x['fiber'])==f and float(x['segment_nm'][0])-1e-9<=lam<=float(x['segment_nm'][1])+1e-9})
   if not ms: raise RuntimeError(f'No frozen schedule order for fiber={f}, lambda={lam} nm')
   parents=[lam] if lam%2==0 else [lam-1,lam+1]
   risk_orders=set(); exception_orders=set()
   for parent_lam in parents:
    if 200<=parent_lam<=600:
     risk_orders |= risk_by_coarse_lambda.get((f,float(parent_lam)),set())
     exception_orders |= exception_by_coarse_lambda.get((f,float(parent_lam)),set())
   for m in sorted(risk_orders | exception_orders):
    key=(f,float(lam),m); expanded.setdefault(key,{'roles':[],'assigned_orders':sorted({o for (ff,ll,o),v in assigned.items() if ff==f and ll==lam}),'risk_source_lambdas':[],'exception_source_lambdas':[]})
    if m in risk_orders:
     if 'allorder_2nm_noncandidate_hit' not in expanded[key]['roles']: expanded[key]['roles'].append('allorder_2nm_noncandidate_hit')
     expanded[key]['risk_source_lambdas'].extend([x for x in parents if 200<=x<=600 and m in risk_by_coarse_lambda.get((f,float(x)),set())])
    if m in exception_orders:
     if 'allorder_exception_retrace' not in expanded[key]['roles']: expanded[key]['roles'].append('allorder_exception_retrace')
     expanded[key]['exception_source_lambdas'].extend([x for x in parents if 200<=x<=600 and m in exception_by_coarse_lambda.get((f,float(x)),set())])
   base_orders=set(ms) | risk_orders | exception_orders
   for m in base_orders:
    for neighbor in (m-1,m+1):
     if neighbor in ORDER_RANGE:
      key=(f,float(lam),neighbor)
      expanded.setdefault(key,{'roles':[],'assigned_orders':ms,'risk_source_lambdas':[]})
      if 'adjacent_order_sensitivity' not in expanded[key]['roles']: expanded[key]['roles'].append('adjacent_order_sensitivity')
      expanded[key].setdefault('exception_source_lambdas',[])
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
 recovered_exception=None
 try:
  q=w.trace_path(origin,d,lam_nm/1000.,m)
 except Exception as e:
  recovered_exception={'type':type(e).__name__,'message':str(e)}
  try:
   q=w.trace_path(origin,d,lam_nm/1000.,m)
  except Exception as e2:
   err={'type':type(e2).__name__,'message':str(e2)}
   is_nonprop=(isinstance(e2,ValueError) and 'nonpropagating grating order' in str(e2).lower())
   return {'state':'nonpropagating_order' if is_nonprop else 'exception',
           'first_loss':'grating_equation_nonpropagating' if is_nonprop else 'exception',
           'error':err,'first_error':recovered_exception,'retraced_once':True,
           'recovered_exception':False,'detector_xy_mm':None,'array_edge_margin_mm':None,
           'array_edge_margin_px':None,'clear_aperture_margin_mm':None}
  else:
   recovered_exception={'type':recovered_exception['type'],'message':recovered_exception['message'],'recovered':True}
 if q.get('status')!='ok':
  at=q.get('at'); apm=edge_margin(q.get('local'),w.SURF[at]) if at in w.SURF else None
  status=str(q.get('status'))
  return {'state':status,'first_loss':at,'detector_xy_mm':None,'array_edge_margin_mm':None,
          'array_edge_margin_px':None,'clear_aperture_margin_mm':apm,
          'retraced_once':recovered_exception is not None,'recovered_exception':recovered_exception}
 den=float(DET['R'][:,2]@q['direction'])
 if abs(den)<1e-12:return {'state':'parallel_detector','first_loss':'detector_plane','detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':None,'retraced_once':recovered_exception is not None,'recovered_exception':recovered_exception}
 t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
 if t<=0:return {'state':'behind_detector','first_loss':'detector_plane','detector_xy_mm':None,'array_edge_margin_mm':None,'array_edge_margin_px':None,'clear_aperture_margin_mm':None,'retraced_once':recovered_exception is not None,'recovered_exception':recovered_exception}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2]
 mm=float(HALF-max(abs(float(xy[0])),abs(float(xy[1]))))
 apm=min((edge_margin(h['local'],w.SURF[h['surface']]) for h in q['hits'] if edge_margin(h['local'],w.SURF[h['surface']]) is not None),default=None)
 return {'state':'in_array' if mm>=0 else 'outside_array','first_loss':None if mm>=0 else 'active_detector_edge',
         'detector_xy_mm':[float(xy[0]),float(xy[1])],'array_edge_margin_mm':mm,'array_edge_margin_px':mm/PITCH,
         'clear_aperture_margin_mm':apm,'retraced_once':recovered_exception is not None,'recovered_exception':recovered_exception}

def run():
 pa=argparse.ArgumentParser(description='Fiber 1 1nm pilot risk envelope from a frozen complete-fiber 2nm prefix; not final five-fiber acceptance.')
 pa.add_argument('--prepare-only',action='store_true',help='write/read task manifest and exit without ray tracing (default)')
 pa.add_argument('--run',action='store_true',help='execute missing tasks in the independent output directory')
 pa.add_argument('--snapshot-dir',type=Path,required=True,help='stable_prefix_snapshot timestamp/attempt directory containing JSONL, checkpoint, and snapshot_manifest.json')
 args=pa.parse_args()
 if args.run and args.prepare_only: pa.error('choose either --run or --prepare-only')
 global ALL_ROWS, ALL_CP, ALL_SUM
 snapshot=args.snapshot_dir.resolve()
 try: snapshot.relative_to(ALLORDER.resolve())
 except ValueError: pa.error('snapshot directory must be inside the v57 all-order result directory')
 ALL_ROWS=snapshot/'order_samples.jsonl'; ALL_CP=snapshot/'checkpoint.json'; ALL_SUM=snapshot/'snapshot_manifest.json'
 if not (ALL_ROWS.exists() and ALL_CP.exists() and ALL_SUM.exists()): pa.error('snapshot directory is missing a required immutable input')
 schedule=json.loads(SCHED.read_text(encoding='utf-8')); source=json.loads(NODES_FILE.read_text(encoding='utf-8'))['nodes']
 nodes={f:sorted([x for x in source if int(x['fiber'])==f],key=lambda q:int(q['node'])) for f in FIBERS}
 assert all(len(nodes[f])==37 and [int(x['node']) for x in nodes[f]]==list(range(1,38)) for f in FIBERS)
 risk_by_lambda,exception_by_lambda,risk_source_meta=load_non_candidate_hits()
 assigned,expanded,tasks=build_tasks(schedule,risk_by_lambda,exception_by_lambda)
 meta={'identity':'v57 fiber1 1nm full-core finite-grid risk-envelope pilot v4 with corrected role provenance and per-wavelength adjacent orders; not five-fiber final acceptance',
       'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','wavelength_nm':[200,600,1],'fiber_ids':list(FIBERS),'pilot_scope':'fiber1 only, full 200-600nm 1nm grid; continue v4 after five-fiber 2nm parent completes',
       'assigned_schedule_tasks':len(assigned),'candidate_plus_risk_exception_adjacent_tasks':len(expanded),'candidate_plus_risk_exception_adjacent_rays':len(expanded)*37*16,
       'orders_m37_to_m111':list(ORDER_RANGE),'source_nodes_per_fiber':37,'angular_rule':'w.angle_rule(2,8,0.00625): 16 equal-solid-angle direction-cosine cell centers',
       'detector_margin_px_formula':'(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009; detector margin saved in mm and px separately',
       'candidate_schedule_input':str(SCHED.relative_to(ROOT)),'partial_parent_snapshot':str(snapshot.relative_to(ROOT)),'noncandidate_risk_source':risk_source_meta,'adjacent_order_rule':'include m-1 and m+1 at every assigned (fiber,lambda,m), clipped to m37..m111; label role separately',
       'physical_limits':'fiber1 only; finite 1nm wavelengths and 16 NA directions; exception rays are counted separately from geometric losses; parent 2nm prefix is stable but not bound to entire five-fiber scan; no continuous-domain error bound, no diffraction efficiency/PSF, no mechanical solids (BODIES={})',
       'input_sha256':input_hashes({'allorder_2nm_rows':risk_source_meta['order_samples_sha256'],'allorder_2nm_checkpoint':risk_source_meta['checkpoint_sha256'],'allorder_2nm_summary':risk_source_meta['summary_sha256']})}
 OUT.mkdir(parents=True,exist_ok=True); manifest=OUT/'task_manifest.json'
 if manifest.exists():
  old=json.loads(manifest.read_text(encoding='utf-8'))
  if old.get('metadata',{}).get('input_sha256')!=meta['input_sha256']: raise RuntimeError('manifest input identity mismatch; preserve old and use new output version')
 else:
  manifest.write_text(json.dumps({'metadata':meta,'assigned_tasks':[{'fiber':f,'wavelength_nm':lam,'order':m} for f,lam,m in sorted(assigned)],
                                  'expanded_tasks':[{'fiber':f,'wavelength_nm':lam,'order':m,'roles':expanded[(f,lam,m)]['roles'],'assigned_orders':expanded[(f,lam,m)]['assigned_orders']} for f,lam,m in tasks]},indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 if not args.run:
  print(json.dumps({'stage':'prepare_only','manifest':str(manifest.relative_to(ROOT)),'manifest_sha256':sha(manifest),
                    'assigned_tasks':len(assigned),'allorder_noncandidate_risk_tasks':risk_source_meta['noncandidate_hit_keys'],'expanded_tasks':len(expanded),'expanded_rays':len(expanded)*37*16,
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
  rec={'fiber':f,'wavelength_nm':lam,'order':m,'roles':expanded[(f,lam,m)]['roles'],'risk_source_2nm_lambdas':sorted(set(expanded[(f,lam,m)]['risk_source_lambdas'])),'exception_source_2nm_lambdas':sorted(set(expanded[(f,lam,m)]['exception_source_lambdas'])),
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
   weight_sum=sum(x['area_weight'] for x in per_node)
   n_directions=per_node[0]['n_directions'] if per_node else 0
   if not math.isfinite(weight_sum) or weight_sum<=0 or n_directions<=0 or any(x['n_directions']!=n_directions for x in per_node):
    raise RuntimeError(f'invalid source/angular weights for fiber={f}, wavelength={lam}: weight_sum={weight_sum}, n_directions={n_directions}')
   denominator=weight_sum*n_directions
   area_base=sum(x['area_weight']*x['assigned_accepted_count'] for x in per_node)/denominator
   area_exp=sum(x['area_weight']*x['expanded_accepted_count'] for x in per_node)/denominator
   out.write(json.dumps({'fiber':f,'wavelength_nm':lam,'assigned_orders':sorted({r['order'] for r in rr if 'assigned_schedule_order' in r['roles']}),
     'tested_adjacent_orders':sorted({r['order'] for r in rr if 'adjacent_order_sensitivity' in r['roles']}),
     'raw_assigned_accepted_over_592':raw_base,'raw_expanded_union_accepted_over_592':raw_exp,
     'area_weighted_assigned_union_fraction':area_base,'area_weighted_expanded_union_fraction':area_exp,'nodes':per_node},separators=(',',':'),ensure_ascii=False)+'\n')
 exception_type_counts={}
 for recs in grouped.values():
  for row in recs:
   for node in row['nodes']:
    for ray in node['ray_results']:
     if ray['state'] in ('exception','nonpropagating_order'):
      err=ray.get('error'); label=(err.get('type','unknown')+': '+err.get('message','')) if isinstance(err,dict) else str(err or 'unknown')
      exception_type_counts[label]=exception_type_counts.get(label,0)+1
 summary={'metadata':meta,'completed_order_samples':len(done),'expected_order_samples':len(tasks),'ray_traces':len(done)*37*16,
          'legacy_2nm_exception_ray_count_retraced_on_candidate_risk_keys':risk_source_meta['legacy_exception_ray_count'],
           'retrace_exception_ray_count':sum(1 for rec in grouped.values() for row in rec for node in row['nodes'] for ray in node['ray_results'] if ray.get('retraced_once')),
          'recovered_exception_ray_count':sum(1 for rec in grouped.values() for row in rec for node in row['nodes'] for ray in node['ray_results'] if ray.get('recovered_exception') and ray['recovered_exception'] is not False),
          'nonpropagating_order_ray_count':sum(1 for rec in grouped.values() for row in rec for node in row['nodes'] for ray in node['ray_results'] if ray['state']=='nonpropagating_order'),
          'unresolved_exception_ray_count':sum(1 for rec in grouped.values() for row in rec for node in row['nodes'] for ray in node['ray_results'] if ray['state']=='exception'),
          'exception_type_counts':exception_type_counts,
          'fiber_wavelength_pairs':len(grouped),'rows_sha256':sha(rows),'coverage_sha256':sha(coverage),
          'status':'finite 1nm/sampled-NA geometry screen only; noncandidate hits are neighbor-even-grid carry-forward risk candidates, not proof at odd wavelengths; not continuous-band or physical-obscuration proof'}
 sp=OUT/'summary.json';sp.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 tmp=cp.with_suffix('.json.tmp');tmp.write_text(json.dumps({'metadata':meta,'stage':'complete','completed':len(done),'total':len(tasks),
   'completed_rays':len(done)*37*16,'rows_sha256':sha(rows),'coverage_sha256':sha(coverage),'summary_sha256':sha(sp)},indent=2)+'\n',encoding='utf-8');os.replace(tmp,cp)
 print(json.dumps({'stage':'complete','summary':str(sp.relative_to(ROOT)),'summary_sha256':sha(sp)},indent=2))
if __name__=='__main__': run()
