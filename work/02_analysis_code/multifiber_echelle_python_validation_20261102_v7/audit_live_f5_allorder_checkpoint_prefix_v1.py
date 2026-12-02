#!/usr/bin/env python3
"""Audit newly completed fiber-5 all-order wavelengths from a live checkpoint prefix."""
import argparse, collections, hashlib, json
from pathlib import Path

ORDERS=set(range(37,112))
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def file_sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest().upper()
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--run-dir',type=Path,required=True)
 ap.add_argument('--source-node-table',type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True)
 ap.add_argument('--fiber',type=int,default=5)
 a=ap.parse_args()
 cp_path=a.run_dir/'checkpoint.json'; rows_path=a.run_dir/'order_samples.jsonl'
 cp_bytes=cp_path.read_bytes(); cp=json.loads(cp_bytes.decode('utf-8'))
 n=int(cp['completed_order_samples']); expected=str(cp['order_samples_sha256']).upper()
 table_bytes=a.source_node_table.read_bytes(); table=json.loads(table_bytes.decode('utf-8'))
 if file_sha(a.source_node_table)!=str(cp['metadata']['source_table_sha256']).upper(): raise SystemExit('source node table hash differs from bound checkpoint')
 weights={int(r['node']):float(r['area_weight']) for r in table['nodes'] if int(r['fiber'])==a.fiber}
 if set(weights)!=set(range(1,38)) or abs(sum(weights.values())-1)>1e-10: raise SystemExit('invalid 37-node source weights')
 groups=collections.defaultdict(lambda:{'orders':set(),'masks':{i:0 for i in range(1,38)},'bad_nodes':0})
 h=hashlib.sha256(); rows=0; malformed=0; duplicates=0
 with rows_path.open('rb') as f:
  for raw in f:
   if rows>=n: break
   if not raw.endswith(b'\n'): raise SystemExit(f'partial JSONL row within checkpoint prefix at {rows+1}')
   h.update(raw); rows+=1
   try: r=json.loads(raw)
   except Exception: malformed+=1; continue
   try:
    if int(r['fiber'])!=a.fiber: continue
    lam=float(r['wavelength_nm']); order=int(r['order'])
   except Exception: malformed+=1; continue
   g=groups[lam]
   if order in g['orders']: duplicates+=1
   g['orders'].add(order)
   nodes=r.get('nodes',[])
   if len(nodes)!=37: g['bad_nodes']+=1
   for q in nodes:
    try:
     nid=int(q['node']); mask=int(q['accepted_direction_mask_hex'],16)
     if nid not in g['masks'] or mask>>16: g['bad_nodes']+=1; continue
     g['masks'][nid]|=mask
    except Exception: g['bad_nodes']+=1
 actual=h.hexdigest().upper()
 if rows!=n: raise SystemExit(f'only read {rows} rows; checkpoint binds {n}')
 if actual!=expected: raise SystemExit(f'checkpoint prefix hash mismatch: {actual} != {expected}')
 cp_end=cp_path.read_bytes()
 cp_end_sha=sha(cp_end)
 checkpoint_advanced=(cp_end_sha!=sha(cp_bytes))
 complete=[]; partial=[]
 for lam,g in sorted(groups.items()):
  missing=sorted(ORDERS-g['orders'])
  if missing or g['bad_nodes']:
   partial.append({'wavelength_nm':lam,'orders_present':len(g['orders']),'missing_order_count':len(missing),'bad_nodes':g['bad_nodes']})
   continue
  fraction=sum(weights[i]*g['masks'][i].bit_count()/16 for i in weights)
  complete.append({'wavelength_nm':lam,'area_weighted_any_order_union_fraction':fraction,'sampled_directions_with_gap':sum(g['masks'][i]!=0xffff for i in weights),'orders':len(g['orders'])})
 result={'status':'CHECKPOINT_BOUND_FINITE_GEOMETRIC_FIBER_WAVELENGTH_AUDIT','fiber':a.fiber,'checkpoint_sha256_at_start':sha(cp_bytes),'checkpoint_sha256_at_end':cp_end_sha,'checkpoint_advanced_during_audit':checkpoint_advanced,'checkpoint_rows':n,'checkpoint_prefix_sha256':expected,'source_node_table_sha256':file_sha(a.source_node_table),'unique_fiber_wavelength_groups':len(groups),'complete_pairs':len(complete),'complete_fiber_wavelength_pairs':complete,'partial_groups':partial,'duplicates':duplicates,'malformed':malformed,'limitations':['Only the exact checkpoint-bound prefix and selected fiber are considered.','Finite 37-core-node, 16-direction and 2nm all-order geometric union; no continuous wavelength/angular error bound.','No order efficiency, diffraction, solid-body obstruction, throughput or extracted FWHM is modeled.']}
 a.output.parent.mkdir(parents=True,exist_ok=True)
 a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({k:result[k] for k in ['status','checkpoint_rows','complete_pairs','complete_fiber_wavelength_pairs','partial_groups','checkpoint_prefix_sha256']},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
