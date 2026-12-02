from __future__ import annotations
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SNAP=RES/'v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02'
AUDIT=SNAP/'coverage_audit.json'; ROWS=SNAP/'order_samples.jsonl'; CP=SNAP/'checkpoint.json'; SNAPMAN=SNAP/'snapshot_manifest.json'
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
NODES=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
PHYS=RES/'physics_and_signal_definition.md'
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
TABLE=RES.parent/'multifiber_echelle_zemax_20261101_v53/surface_table.json'
OUT=RES/'v57_prefix_adaptive_fullcore_refinement_f1_f3_v4'
NA=.00625; HALF=36.864; PITCH=.009; ORDER_RANGE=range(37,112)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def radii(n):return [math.sqrt((i+.5)/n) for i in range(n)]
def direction(r,phi):
 u=NA*r*math.cos(phi);v=NA*r*math.sin(phi);return [u,v,math.sqrt(max(0.,1-u*u-v*v))]
v1r=radii(4);v2r=radii(8);base_r=sorted(set(v1r+v2r));childr=sorted(set(base_r+[(a+b)/2 for a,b in zip(base_r[:-1],base_r[1:])]))
phi_i=[math.radians(11.25+5.625*k) for k in range(64)];phi_b=[math.radians(5.625+2.8125*k) for k in range(128)]
child_i=[direction(r,p) for r in childr for p in phi_i]; svals=[r*r for r in childr]; sb=[0.]+[(a+b)/2 for a,b in zip(svals[:-1],svals[1:])]+[1.]
radw=[sb[i+1]-sb[i] for i in range(len(childr))];child_i_w=[rw/64 for rw in radw for _ in phi_i]
child_b=[direction(1.,p) for p in phi_b]
def halton(i,b):
 f=1.;x=0.
 while i:f/=b;x+=f*(i%b);i//=b
 return x
hold_i=[direction(math.sqrt(halton(j,2)),2*math.pi*halton(j,3)) for j in range(1,129)]
hold_b=[direction(1.,2*math.pi*(k+.271828)/64) for k in range(64)]
legacy,_=w.angle_rule(2,8,NA)
def index_map(parent_r,parent_phi,child_r,child_phi):
 out=[]
 for r in parent_r:
  ri=min(range(len(child_r)),key=lambda i:abs(child_r[i]-r))
  if abs(child_r[ri]-r)>1e-12:raise AssertionError('parent radial node absent')
  for k in range(parent_phi):
   phi=(11.25+360/parent_phi*k) if parent_phi!=32 or parent_r!=[1.] else (5.625+360/parent_phi*k)
   if parent_r==[1.]: phi=5.625+360/parent_phi*k
   ck=min(range(len(child_phi)),key=lambda i:abs(((math.degrees(child_phi[i])-phi+180)%360)-180))
   if abs(((math.degrees(child_phi[ck])-phi+180)%360)-180)>1e-8:raise AssertionError('parent phi absent')
   out.append(ri*len(child_phi)+ck)
 return out
# Exact parent-membership assertions for the established v1/v2 nested grids.
idx_v1=index_map(v1r,16,childr,phi_i);idx_v2=index_map(v2r,32,childr,phi_i)
idx_b1=index_map([1.],32,[1.],phi_b);idx_b2=index_map([1.],64,[1.],phi_b)
assert len(idx_v1)==64 and len(set(idx_v1))==64 and len(idx_v2)==256 and len(set(idx_v2))==256
assert len(idx_b1)==32 and len(set(idx_b1))==32 and len(idx_b2)==64 and len(set(idx_b2))==64

def select():
 audit=json.loads(AUDIT.read_text(encoding='utf-8')); sched=json.loads(SCHED.read_text(encoding='utf-8'))
 if not audit.get('snapshot_stable') or audit.get('duplicates') or audit.get('malformed') or audit.get('trailing_partial_line'):
  raise RuntimeError('snapshot audit is not stable/clean')
 complete={(int(x['fiber']),float(x['wavelength_nm'])) for x in audit['complete_pair_results']}
 ranges={int(f): (float(v['min_nm']),float(v['max_nm'])) for f,v in audit['complete_pairs_by_fiber'].items() if int(f) in (1,2,3)}
 # The schedule's independent centerline candidates may be between 2 nm all-order nodes. Bound selection to the immutable prefix's completed spectral range, not exact coarse wavelengths.
 # Recompute centerline margins from coordinates; never use the known-invalid all-order min_edge_margin_px field.
 critical={}
 for f in (1,2,3):
  cand=[]
  for x in sched['lowest_centerline_margins_px']:
   if int(x['fiber'])!=f:continue
   lam=float(x['wavelength_nm']); xy=x.get('detector_xy_mm')
   if xy is None:xy=x.get('scan_row',{}).get('detector_xy_mm')
   if xy is None or f not in ranges or not (ranges[f][0] <= lam <= ranges[f][1]):continue
   margin_mm=HALF-max(abs(float(xy[0])),abs(float(xy[1])))
   cand.append({'fiber':f,'wavelength_nm':lam,'order':int(x['order']),'detector_xy_mm':list(map(float,xy)),
                'correct_margin_mm':margin_mm,'correct_margin_px':margin_mm/PITCH,'inside':margin_mm>=0,
                'schedule_margin_px_recomputed_from_xy':margin_mm/PITCH})
  if not cand:raise RuntimeError(f'no complete-pair centerline candidates for fiber {f}')
  critical[f]=sorted(cand,key=lambda z:z['correct_margin_px'])[:3]
 # Build a compact first adaptive shard: worst-point triples plus nearby handoff bracket five-point refinement.
 tasks={}
 def add(f,lam,m,role,priority,source):
  if not 200<=lam<=600 or m not in ORDER_RANGE:return
  key=(f,round(float(lam),9),int(m));r=tasks.setdefault(key,{'fiber':f,'wavelength_nm':key[1],'order':m,'roles':[],'priority':priority,'source':[]})
  if role not in r['roles']:r['roles'].append(role)
  r['priority']=min(r['priority'],priority);r['source'].append(source)
 handoffs=sched['coalesced_handoff_windows']
 handoff_manifest={}
 for f in (1,2,3):
  top=critical[f][0];lam0=top['wavelength_nm'];m0=top['order']
  for dl in (-.125,-.0625,0.,.0625,.125):
   lam=lam0+dl
   if f not in ranges or not (ranges[f][0] <= lam <= ranges[f][1]):continue
   for m in (m0-1,m0,m0+1):add(f,lam,m,'worst_margin_local_refinement',0 if dl==0 else (1 if abs(dl)==.0625 else 3),{'kind':'schedule_centerline_low_margin','lambda_nm':lam0,'order':m0,'delta_nm':dl})
  ws=[z for z in handoffs if int(z['fiber'])==f]
  near=min(ws,key=lambda z:abs(sum(z['bracket_nm'])/2-lam0))
  left,right=map(float,near['bracket_nm']); changed=list(map(int,near['orders_changing']))
  lambdas=[left+i*(right-left)/4 for i in range(5)]
  for j,lam in enumerate(lambdas):
   # Test changing orders and their immediate neighbors; each is a geometric branch sensitivity, not an efficiency model.
   for base_m in changed:
    for m in (base_m-1,base_m,base_m+1):add(f,lam,m,'nearest_handoff_refinement',1 if j==2 else (2 if j in (1,3) else 4),{'kind':'coalesced_handoff','bracket_nm':[left,right],'changing_orders':changed,'subdivision':j,'step_nm':(right-left)/4})
  handoff_manifest[str(f)]={'critical_worst_margin':top,'selected_handoff':near,'subdivision_lambdas_nm':lambdas,
                            'crossing_orders_plus_neighbors':sorted({m+d for m in changed for d in (-1,0,1) if m+d in ORDER_RANGE})}
 ordered=sorted(tasks.values(),key=lambda z:(z['priority'],z['fiber'],z['wavelength_nm'],z['order']))
 return audit,sched,critical,handoff_manifest,ordered

def input_manifest(audit):
 return {'stable_prefix_jsonl_sha256':audit['jsonl_sha256'],'stable_prefix_audit_sha256':sha(AUDIT),'stable_prefix_checkpoint_sha256':sha(CP),
         'snapshot_manifest_sha256':sha(SNAPMAN),'schedule_sha256':sha(SCHED),'physics_signal_definition_sha256':sha(PHYS),
         'source_node_table_sha256':sha(NODES),'v57_zmx_sha256':sha(MODEL),'v53_surface_table_sha256':sha(TABLE),
         'trace_code_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'runner_sha256':sha(__file__)}
def project_detector(q,det):
 den=float(det['R'][:,2]@q['direction'])
 if abs(den)<1e-12:return None,'parallel_detector'
 t=float((det['P']-q['p'])@det['R'][:,2]/den)
 if t<=0:return None,'behind_detector'
 xy=(det['R'].T@(q['p']+t*q['direction']-det['P']))[:2]
 return [float(xy[0]),float(xy[1])],'detector_plane'
def trace_one(origin,d,lam,m,det):
 try:q=w.trace_path(origin,d,lam/1000.,m)
 except Exception as e:
  try:q=w.trace_path(origin,d,lam/1000.,m)
  except Exception as e2:
   nonprop=isinstance(e2,ValueError) and 'nonpropagating grating order' in str(e2).lower()
   return {'state':'nonpropagating_order' if nonprop else 'exception','first_loss':'grating_equation_nonpropagating' if nonprop else 'exception',
           'error_type':type(e2).__name__,'error':str(e2)}
 if q.get('status')!='ok':
  return {'state':str(q.get('status')),'first_loss':q.get('at'),'clear_aperture_margin_mm':None}
 xy,plane=project_detector(q,det)
 if xy is None:return {'state':plane,'first_loss':'detector_plane'}
 margin=HALF-max(abs(xy[0]),abs(xy[1]))
 return {'state':'in_array' if margin>=0 else 'outside_array','detector_xy_mm':xy,'array_edge_margin_mm':margin,
         'array_edge_margin_px':margin/PITCH,'first_loss':None if margin>=0 else 'active_detector_edge'}
def run_group(task,nodes,det,dirs):
 masks={k:[] for k in ('child_interior','child_rho1','holdout_interior','holdout_rho1','legacy_16')}; node_results=[]
 for src in nodes:
  origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.]); stats={}; min_margin=None; min_xy=None; losses={}
  for label,dlist in dirs.items():
   bits=0; accepted=0
   for j,d in enumerate(dlist):
    r=trace_one(origin,d,task['wavelength_nm'],task['order'],det);state=r['state'];losses[state]=losses.get(state,0)+1
    if state=='in_array':bits|=1<<j;accepted+=1
    mm=r.get('array_edge_margin_mm')
    if mm is not None and (min_margin is None or mm<min_margin):min_margin=mm;min_xy=r.get('detector_xy_mm')
   masks[label].append(bits)
   stats[label]={'accepted':accepted,'total':len(dlist),'fraction':accepted/len(dlist),'mask_hex':format(bits,'X')}
  # Weighted child interior and direct parent subsets from exact nested IDs.
  child_mask=masks['child_interior'][-1]; bi_mask=masks['child_rho1'][-1]
  parent_counts={
   'v1_interior':sum((child_mask>>i)&1 for i in idx_v1),'v2_interior':sum((child_mask>>i)&1 for i in idx_v2),
   'v3_child_interior':child_mask.bit_count(),'v1_rho1':sum((bi_mask>>i)&1 for i in idx_b1),'v2_rho1':sum((bi_mask>>i)&1 for i in idx_b2),
   'v3_rho1':bi_mask.bit_count()}
  weighted=sum(child_i_w[i] for i in range(len(child_i_w)) if (child_mask>>i)&1)
  node_results.append({'node':int(src['node']),'source_area_weight':float(src['area_weight']),'angular':stats,
                       'nested_parent_counts':parent_counts,'child_interior_area_weighted_fraction':weighted,
                       'correct_min_detector_margin_mm':min_margin,'correct_min_detector_margin_px':None if min_margin is None else min_margin/PITCH,
                       'closest_ray_detector_xy_mm':min_xy,'state_counts':losses})
 return {'fiber':task['fiber'],'wavelength_nm':task['wavelength_nm'],'order':task['order'],'roles':task['roles'],
         'source_provenance':task['source'],'node_count':len(node_results),'angular_counts':{k:len(v) for k,v in dirs.items()},
         'nodes':node_results}

def main():
 ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--prepare-only',action='store_true');g.add_argument('--run',action='store_true')
 ap.add_argument('--max-groups',type=int,default=36);args=ap.parse_args()
 audit,sched,critical,handoff,tasks=select();ih=input_manifest(audit)
 nodes_src=json.loads(NODES.read_text(encoding='utf-8'))['nodes'];nodes={f:sorted([x for x in nodes_src if int(x['fiber'])==f],key=lambda x:int(x['node'])) for f in (1,2,3)}
 assert all(len(nodes[f])==37 and [int(x['node']) for x in nodes[f]]==list(range(1,38)) for f in nodes)
 meta={'identity':'adaptive selected full-core v57 geometry refinement v4; imports one audited v3 row with explicit lineage; finite geometry only, not optical acceptance/FWHM',
       'snapshot':str(SNAP.relative_to(ROOT)),'snapshot_prefix_rows':audit['jsonl_rows'],'snapshot_checkpoint_rows':audit['checkpoint_completed_order_samples'],
       'snapshot_unique_keys':audit['unique_keys'],'snapshot_extra_rows_after_checkpoint':audit['jsonl_rows']-audit['checkpoint_completed_order_samples'],
       'complete_pairs_by_fiber':audit['complete_pairs_by_fiber'],'sampled_order_union_gap_pairs':audit['sampled_gap_pairs'],
       'worst_points_recomputed_from_detector_xy':critical,'selected_handoff_refinement':handoff,
       'lambda_steps_nm':'critical point ±0.125/0.0625 nm; nearest 0.25 nm handoff bracket subdivided to 0.0625 nm',
       'angular_grid':{'nested_interior_radii':childr,'interior_phi_deg':'11.25 + 5.625*k, k=0..63','child_interior_count':len(child_i),
         'rho1_phi_deg':'5.625 + 2.8125*k, k=0..127','child_rho1_count':len(child_b),'holdout_interior_count':len(hold_i),
         'holdout_rho1_count':len(hold_b),'legacy_angle_rule':'angle_rule(2,8,NA), reported separately','parent_subsets':{'v1_interior':64,'v2_interior':256,'v1_rho1':32,'v2_rho1':64}},
       'source':'v60 full 37-node source-area rule; five-node proxy is not used',
       'physical_limits':'finite selected wavelengths, 37 source nodes and direction grids only; BODIES={} and order efficiency/diffraction/LSF extraction absent',
       'input_sha256':ih,'expected_group_count':len(tasks),'pilot_group_cap_default':args.max_groups,
       'lineage_policy':{'imported_parent_run':'v57_prefix_adaptive_fullcore_refinement_f1_f3_v3','source_runner_sha256':'D241EB27717ED4B46EBF3345D577F8EDEF25C2A3F3A536B9B7B1D524A4D14320','import_rule':'exact fiber/wavelength/order task key + exact roles/source provenance + 37 complete nodes + angular-count schema + common scientific input hashes; destination execution runner hash is distinct'}}
 OUT.mkdir(parents=True,exist_ok=True);manifest=OUT/'selection_manifest.json'
 mf={'metadata':meta,'selected_groups':tasks}
 if manifest.exists():
  old=json.loads(manifest.read_text(encoding='utf-8'))
  if old.get('metadata',{}).get('input_sha256')!=ih or old.get('metadata',{}).get('expected_group_count')!=len(tasks):raise RuntimeError('existing manifest identity mismatch; use a new output version')
 else:manifest.write_text(json.dumps(mf,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 if args.prepare_only:
  print(json.dumps({'stage':'prepared_only','manifest':str(manifest.relative_to(ROOT)),'manifest_sha256':sha(manifest),
                    'selected_groups':len(tasks),'groups_by_fiber':{str(f):sum(x['fiber']==f for x in tasks) for f in (1,2,3)},
                    'next_action':'after checking resource load, run --run --max-groups 36; no rays traced'},ensure_ascii=False));return
 # Bind resumed output only to this frozen manifest. Existing rows may not be overwritten.
 det=w.SURF['Fixed_8192_detector'];dirs={'child_interior':child_i,'child_rho1':child_b,'holdout_interior':hold_i,'holdout_rho1':hold_b,'legacy_16':legacy.tolist()}
 rows=OUT/'groups.jsonl';cp=OUT/'checkpoint.json';done=set()
 # Import only the one completed v3 task after exact identity/schema validation; preserve its row bytes.
 parent_dir=RES/'v57_prefix_adaptive_fullcore_refinement_f1_f3_v3'
 parent_rows=parent_dir/'groups.jsonl'; parent_manifest=parent_dir/'selection_manifest.json'
 parent_row_text=parent_rows.read_text(encoding='utf-8').splitlines()[0]
 parent_row=json.loads(parent_row_text); parent_mf=json.loads(parent_manifest.read_text(encoding='utf-8'))
 parent_runner=parent_mf['metadata']['input_sha256']['runner_sha256']
 if parent_runner!='D241EB27717ED4B46EBF3345D577F8EDEF25C2A3F3A536B9B7B1D524A4D14320':raise RuntimeError('parent runner hash changed; import refused')
 parent_key=(int(parent_row['fiber']),float(parent_row['wavelength_nm']),int(parent_row['order']))
 matching=[t for t in tasks if (int(t['fiber']),float(t['wavelength_nm']),int(t['order']))==parent_key]
 if len(matching)!=1:raise RuntimeError('parent row does not map to exactly one selected v4 task')
 task=matching[0]
 if parent_row.get('roles')!=task.get('roles') or parent_row.get('source_provenance')!=task.get('source'):raise RuntimeError('parent row task provenance mismatch')
 if parent_row.get('node_count')!=37 or [int(n['node']) for n in parent_row.get('nodes',[])]!=list(range(1,38)):raise RuntimeError('parent row is incomplete source-core data')
 expected_counts={'child_interior':1472,'child_rho1':128,'holdout_interior':128,'holdout_rho1':64,'legacy_16':16}
 if parent_row.get('angular_counts')!=expected_counts:raise RuntimeError('parent row angular schema mismatch')
 if any(any(n.get('angular',{}).get(k,{}).get('total')!=v for k,v in expected_counts.items()) for n in parent_row['nodes']):raise RuntimeError('parent row contains incomplete angular samples')
 parent_inputs=parent_mf['metadata']['input_sha256']
 if any(parent_inputs.get(k)!=ih.get(k) for k in ih if k!='runner_sha256'):raise RuntimeError('parent scientific input hashes differ')
 lineage={'identity':'v4 inherited completed group; source data remain from v3','task_key':list(parent_key),'source_runner_sha256':parent_runner,
          'destination_execution_runner_sha256':sha(__file__),'source_selection_manifest_sha256':sha(parent_manifest),
          'source_groups_jsonl_sha256':sha(parent_rows),'source_row_sha256':hashlib.sha256(parent_row_text.encode('utf-8')).hexdigest().upper(),
          'source_row_index':1,'source_row_validations':['exact task key','roles and source provenance match','same non-runner input hashes','37/37 nodes','all five angular layers complete'],
          'scope':'finite-grid geometry only; imported row is neighboring order m101, not assigned working-order optical acceptance/FWHM'}
 lineage_path=OUT/'imported_group_lineage.json'
 if rows.exists():
  if not lineage_path.exists():raise RuntimeError('existing v4 rows lack import lineage sidecar')
 else:
  rows.write_text(parent_row_text+'\n',encoding='utf-8')
  lineage_path.write_text(json.dumps(lineage,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
  tmp=cp.with_suffix('.json.tmp');tmp.write_text(json.dumps({'identity':meta['identity'],'input_sha256':ih,'completed_groups':1,'selected_total':len(tasks),'last_key':list(parent_key),'groups_sha256':sha(rows),'elapsed_s':0.0,'stage':'partial','imported_group_lineage_sha256':sha(lineage_path)},indent=2)+'\n',encoding='utf-8');os.replace(tmp,cp)
 done.add(parent_key)
 if rows.exists():
  for line in rows.read_text(encoding='utf-8').splitlines():
   if line.strip():r=json.loads(line);done.add((int(r['fiber']),float(r['wavelength_nm']),int(r['order'])))
 if cp.exists():
  c=json.loads(cp.read_text(encoding='utf-8'))
  if c.get('input_sha256')!=ih:raise RuntimeError('checkpoint input hash mismatch')
 remaining=[t for t in tasks if (t['fiber'],float(t['wavelength_nm']),t['order']) not in done]
 # Round-robin by fiber so every covered fiber gets a refinement checkpoint in each shard.
 byfiber={f:[t for t in remaining if t['fiber']==f] for f in (1,2,3)}
 queue=[]; cursor={f:0 for f in byfiber}
 while len(queue)<max(0,args.max_groups) and any(cursor[f]<len(byfiber[f]) for f in byfiber):
  for f in (1,2,3):
   if cursor[f]<len(byfiber[f]) and len(queue)<max(0,args.max_groups):queue.append(byfiber[f][cursor[f]]);cursor[f]+=1
 start=time.time()
 for j,t in enumerate(queue,1):
  r=run_group(t,nodes[t['fiber']],det,dirs);r['elapsed_s']=time.time()-start
  with rows.open('a',encoding='utf-8') as f:f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n');f.flush()
  done.add((t['fiber'],float(t['wavelength_nm']),t['order']))
  snap={'identity':meta['identity'],'input_sha256':ih,'completed_groups':len(done),'selected_total':len(tasks),
        'last_key':[t['fiber'],t['wavelength_nm'],t['order']],'groups_sha256':sha(rows),'elapsed_s':time.time()-start,'stage':'partial' if len(done)<len(tasks) else 'complete'}
  tmp=cp.with_suffix('.json.tmp');tmp.write_text(json.dumps(snap,indent=2)+'\n',encoding='utf-8');os.replace(tmp,cp)
  union_margin=[n['correct_min_detector_margin_px'] for n in r['nodes'] if n['correct_min_detector_margin_px'] is not None]
  print(json.dumps({'completed_in_this_shard':j,'total_done':len(done),'total_selected':len(tasks),'key':[t['fiber'],t['wavelength_nm'],t['order']],
    'min_core_detector_margin_px':min(union_margin) if union_margin else None,'elapsed_s':round(time.time()-start,1)},ensure_ascii=False),flush=True)
 print(json.dumps({'stage':'shard_finished','groups_this_shard':len(queue),'groups_done_total':len(done),'selected_total':len(tasks),'checkpoint':str(cp.relative_to(ROOT)),'sha256':sha(cp)},ensure_ascii=False))
if __name__=='__main__':main()
