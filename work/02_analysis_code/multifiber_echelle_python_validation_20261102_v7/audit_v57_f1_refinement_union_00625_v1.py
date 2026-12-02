#!/usr/bin/env python3
"""Hash-bound postprocess of adaptive 0.25 nm fiber1 assigned-order refinement."""
import hashlib,json,math
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path.cwd(); BASE=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_226p4375_229p5625nm_00625_v2'
NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
EXPECTED_N=37; NDIR=16

def sha(b):return hashlib.sha256(b).hexdigest().upper()
def main():
 mp=BASE/'task_manifest.json'; cp=BASE/'checkpoint.json'; rows=BASE/'order_samples.jsonl'; rawm=mp.read_bytes(); rawc=cp.read_bytes(); man=json.loads(rawm); c=json.loads(rawc)
 if c.get('completed_tasks')!=c.get('total_tasks'):raise RuntimeError('refinement checkpoint is incomplete')
 if c.get('rows_sha256')!=sha(rows.read_bytes()):raise RuntimeError('checkpoint row hash mismatch')
 expected={(1,float(l),int(m)) for l,orders in man['orders_per_wavelength'].items() for m in orders}
 source=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes']; weights={int(x['node']):float(x['area_weight']) for x in source if int(x['fiber'])==1}
 if len(weights)!=EXPECTED_N or not math.isclose(sum(weights.values()),1.,rel_tol=0,abs_tol=1e-10):raise RuntimeError('invalid source node table')
 seen=set(); group={}; states=Counter(); per_order=[]; errors=[]
 with rows.open('r',encoding='utf-8') as f:
  for line in f:
   r=json.loads(line); key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   if key in seen:errors.append(f'duplicate task {key}')
   seen.add(key)
   if key not in expected:errors.append(f'unexpected task {key}')
   masks={}; weight_sum=0.
   if len(r.get('nodes',[]))!=EXPECTED_N:errors.append(f'bad core count {key}')
   for node in r.get('nodes',[]):
    nid=int(node['node']); mask=int(node['accepted_mask_hex'],16); weight_sum+=float(node['area_weight'])
    if nid not in weights or len(node.get('ray_results',[]))!=NDIR:errors.append(f'bad node/direction {key} node{nid}')
    elif not math.isclose(float(node['area_weight']),weights[nid],rel_tol=0,abs_tol=1e-14):errors.append(f'weight mismatch {key} node{nid}')
    masks[nid]=mask
    states.update(x.get('state','missing') for x in node.get('ray_results',[]))
   if not math.isclose(weight_sum,1.,rel_tol=0,abs_tol=1e-10):errors.append(f'weight sum mismatch {key}')
   cov=sum(weights[n]*masks.get(n,0).bit_count() for n in weights)/(sum(weights.values())*NDIR)
   group.setdefault(key[1],{})[key[2]]=masks
   per_order.append({'wavelength_nm':key[1],'order':key[2],'coverage_fraction':cov})
 if seen!=expected:errors.append(f'task set mismatch: missing={len(expected-seen)} extra={len(seen-expected)}')
 union=[]
 for lam,orders in sorted(man['orders_per_wavelength'].items(),key=lambda t:float(t[0])):
  x=float(lam); actual=group.get(x,{})
  if set(map(int,orders))!=set(actual):errors.append(f'order set mismatch at {x} nm');continue
  masks={n:0 for n in range(1,EXPECTED_N+1)}
  for om in actual.values():
   for n,m in om.items():masks[n]|=m
  cov=sum(weights[n]*masks[n].bit_count() for n in weights)/(sum(weights.values())*NDIR)
  porders=[p for p in per_order if p['wavelength_nm']==x]
  union.append({'wavelength_nm':x,'orders':sorted(actual),'union_coverage_fraction':cov,'minimum_individual_order_coverage_fraction':min(p['coverage_fraction'] for p in porders),'per_order':sorted(porders,key=lambda p:p['order'])})
 result={'identity':'fiber1 adaptive assigned-order 0.0625 nm refinement; hash-bound per-order and union geometry audit','task_count':len(seen),'expected_task_count':len(expected),'wavelength_count':len(union),'task_manifest_sha256':sha(rawm),'checkpoint_sha256':sha(rawc),'rows_sha256':sha(rows.read_bytes()),'source_node_table_sha256':sha(NODEFILE.read_bytes()),'ray_state_counts':dict(states),'coverage_by_wavelength':union,'worst_union':min(union,key=lambda x:x['union_coverage_fraction']) if union else None,'worst_individual_order':min(per_order,key=lambda x:x['coverage_fraction']) if per_order else None,'errors':errors,'status':'PASS' if not errors else 'FAIL','limits':['Only fiber1, 219-231 nm, 0.25 nm grid, 37 area-weighted source nodes and 16 NA directions.','Geometry-only; no continuous wavelength/angular error bound, real order efficiency, physical obscuration, diffraction, extraction or FWHM.']}
 out=BASE/'coverage_audit.json';out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(out.relative_to(ROOT)).replace('\\','/'),'sha256':sha(out.read_bytes()),'status':result['status'],'worst_union':result['worst_union'],'worst_individual_order':result['worst_individual_order'],'errors':errors},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
