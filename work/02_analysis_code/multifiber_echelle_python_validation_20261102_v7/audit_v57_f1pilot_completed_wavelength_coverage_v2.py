#!/usr/bin/env python3
"""Aggregate assigned-order detector coverage for complete wavelength rows of a live pilot prefix."""
import argparse, hashlib, json, math
from collections import defaultdict, Counter
from pathlib import Path
ROOT=Path.cwd(); BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
PILOT=BASE/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4'
NODES=BASE.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
N_EXPECT=37; NDIR_EXPECT=16

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def prefix_sha(path,nbytes):
 h=hashlib.sha256(); left=nbytes
 with path.open('rb') as f:
  while left:
   b=f.read(min(1<<20,left))
   if not b: break
   h.update(b);left-=len(b)
 return h.hexdigest().upper(),left

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--max-tasks',type=int,default=None)
 ap.add_argument('--output',type=Path,required=True)
 a=ap.parse_args(); cp=PILOT/'checkpoint.json'; rows=PILOT/'order_samples.jsonl'; mp=PILOT/'task_manifest.json'
 cp0=cp.read_bytes(); cj=json.loads(cp0.decode('utf-8')); n=int(cj['completed'])
 if a.max_tasks is not None: n=min(n,a.max_tasks)
 if n<=0: raise SystemExit('no completed tasks available')
 mb=mp.read_bytes(); manifest=json.loads(mb.decode('utf-8'))
 tasks={(int(t['fiber']),float(t['wavelength_nm']),int(t['order'])):t for t in manifest['expanded_tasks']}
 expected=defaultdict(set)
 for key,t in tasks.items():
  if 'assigned_schedule_order' in t.get('roles',[]): expected[(key[0],key[1])].add(key[2])
 tab=json.loads(NODES.read_text(encoding='utf-8'))['nodes']; weight={int(t['node']):float(t['area_weight']) for t in tab if int(t['fiber'])==1}
 grouped=defaultdict(dict); errors=[]; rowhash=hashlib.sha256(); nbytes=0; states=Counter(); unique=set()
 with rows.open('rb') as f:
  for i in range(n):
   raw=f.readline()
   if not raw or not raw.endswith(b'\n'):
    errors.append(f'row {i+1} missing or incomplete');break
   nbytes+=len(raw);rowhash.update(raw)
   try: r=json.loads(raw)
   except Exception as e: errors.append(f'row {i+1} JSON parse error: {type(e).__name__}');continue
   key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   if key in unique: errors.append(f'duplicate key {key}')
   unique.add(key)
   t=tasks.get(key)
   if t is None: errors.append(f'row not in frozen task manifest: {key}');continue
   if set(r.get('roles',[]))!=set(t.get('roles',[])): errors.append(f'role mismatch: {key}')
   if 'assigned_schedule_order' not in r.get('roles',[]): continue
   fw=(key[0],key[1]); rec=grouped[fw]
   if key[2] in rec: errors.append(f'duplicate assigned order {fw} m{key[2]}')
   rec[key[2]]=r
   for node in r.get('nodes',[]):
    for ray in node.get('ray_results',[]): states[ray.get('state','missing')]+=1
 cp1=cp.read_bytes(); cj1=json.loads(cp1.decode('utf-8')); mb1=mp.read_bytes()
 ph=rowhash.hexdigest().upper(); source_hash,remaining=prefix_sha(rows,nbytes)
 if remaining or source_hash!=ph: errors.append('captured row prefix changed or shortened')
 if int(cj.get('completed',-1))<n or int(cj1.get('completed',-1))<n: errors.append('checkpoint does not cover captured prefix')
 if mb!=mb1: errors.append('task manifest changed during audit')
 rows_out=[]
 for fw,orders in sorted(expected.items()):
  observed=grouped.get(fw,{})
  if not orders or not orders.issubset(observed): continue
  if len(weight)!=N_EXPECT: errors.append('source node weights missing or malformed');break
  bynode={nid:0 for nid in range(1,N_EXPECT+1)}; margin_min=(math.inf,None); per_state=Counter(); per_order=[]; wsum=sum(weight.values())
  for m in sorted(orders):
   r=observed[m]
   if len(r.get('nodes',[]))!=N_EXPECT: errors.append(f'bad node count {fw} m{m}');continue
   order_masks={}; order_margin=(math.inf,None)
   for node in r['nodes']:
    nid=int(node['node']); mask=int(node['accepted_mask_hex'],16)
    if nid not in bynode or len(node.get('ray_results',[]))!=NDIR_EXPECT: errors.append(f'bad node/direction shape {fw} m{m} node{nid}');continue
    bynode[nid]|=mask; order_masks[nid]=mask
    for j,ray in enumerate(node['ray_results']):
     st=ray.get('state','missing'); per_state[st]+=1
     mm=ray.get('array_edge_margin_mm')
     if mm is not None and math.isfinite(float(mm)):
      loc=(m,nid,j,st,float(ray.get('array_edge_margin_px')))
      if float(mm)<margin_min[0]: margin_min=(float(mm),loc)
      if float(mm)<order_margin[0]: order_margin=(float(mm),loc)
   order_cov=sum(weight[nid]*order_masks.get(nid,0).bit_count() for nid in range(1,N_EXPECT+1))/(wsum*NDIR_EXPECT)
   per_order.append({'order':m,'coverage_fraction':order_cov,'minimum_array_margin_mm':None if not math.isfinite(order_margin[0]) else order_margin[0],'minimum_array_margin_location':order_margin[1]})
  cov=sum(weight[nid]*bynode[nid].bit_count() for nid in bynode)/(wsum*NDIR_EXPECT)
  rows_out.append({'fiber':fw[0],'wavelength_nm':fw[1],'assigned_orders':sorted(orders),'tested_assigned_orders':sorted(observed),'assigned_order_union_coverage_fraction':cov,'minimum_individual_order_coverage_fraction':min(x['coverage_fraction'] for x in per_order),'minimum_array_margin_mm':None if not math.isfinite(margin_min[0]) else margin_min[0],'minimum_array_margin_location':margin_min[1],'per_order_results':per_order,'ray_state_counts':dict(per_state)})
 result={'identity':'v57 fiber1 1nm pilot assigned-order coverage from complete wavelength groups in an immutable-prefix audit',
  'checkpoint_completed_before':cj.get('completed'),'checkpoint_completed_after':cj1.get('completed'),'audited_rows':n,'unique_rows':len(unique),'captured_prefix_sha256':ph,'prefix_stable_against_source':remaining==0 and source_hash==ph,'task_manifest_sha256':sha(mb),'complete_wavelength_groups':len(rows_out),'wavelength_results':rows_out,'ray_state_counts_prefix':dict(states),'errors':errors,'status':'PASS' if not errors else 'FAIL',
  'limits':['Fiber 1 only; finite 37-node area quadrature and 16 NA directions.','Only complete scheduled assigned-order groups are aggregated; risk/exception/adjacent expansions are not substituted for physical order efficiency.','No continuous-wavelength/angular error bound, mechanical-body occlusion, diffraction, extraction, or resolution claim.']}
 out=a.output.resolve();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 if rows_out:
  worst=min(rows_out,key=lambda x:x['assigned_order_union_coverage_fraction'])
  worst_order=min(({'fiber':x['fiber'],'wavelength_nm':x['wavelength_nm'],**o} for x in rows_out for o in x['per_order_results']),key=lambda x:x['coverage_fraction'])
  edge=min((x for x in rows_out if x['minimum_array_margin_mm'] is not None),key=lambda x:x['minimum_array_margin_mm'])
 else: worst=edge=worst_order=None
 print(json.dumps({'output':str(out.relative_to(ROOT)).replace('\\','/'),'sha256':sha(out.read_bytes()),'status':result['status'],'rows':n,'complete_wavelength_groups':len(rows_out),'worst_union_coverage':worst,'worst_individual_order':worst_order,'minimum_margin':edge,'errors':errors},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
