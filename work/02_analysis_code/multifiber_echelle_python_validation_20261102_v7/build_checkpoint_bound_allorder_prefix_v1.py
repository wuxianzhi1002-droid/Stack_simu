from __future__ import annotations
import argparse, collections, hashlib, json
from pathlib import Path

ROOT=Path.cwd()
NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
ORDERS=set(range(37,112))

def sha_file(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest().upper()

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--snapshot',required=True)
 ap.add_argument('--output',required=True)
 a=ap.parse_args()
 snap=(ROOT/a.snapshot).resolve(); out=(ROOT/a.output).resolve()
 if not snap.is_dir(): raise RuntimeError(f'missing snapshot: {snap}')
 if out.exists(): raise RuntimeError(f'refusing to overwrite output: {out}')
 src=snap/'order_samples.jsonl'; cp_path=snap/'checkpoint.json'; snapshot_manifest=snap/'snapshot_manifest.json'
 cp=json.loads(cp_path.read_text(encoding='utf-8')); sm=json.loads(snapshot_manifest.read_text(encoding='utf-8'))
 n=int(cp['completed_order_samples']); expected=cp['order_samples_sha256'].upper()
 if n<=0 or not expected: raise RuntimeError('checkpoint lacks a positive row count/hash')
 out.mkdir(parents=True,exist_ok=False)
 prefix=out/'order_samples_checkpoint_bound.jsonl'; groups=collections.defaultdict(lambda:{'orders':set(),'masks':{i:0 for i in range(1,38)},'exceptions':0,'invalid_nodes':0})
 seen=set(); malformed=duplicates=0; rows=0
 with src.open('rb') as fin, prefix.open('wb') as fout:
  for raw in fin:
   if rows>=n: break
   if not raw.endswith(b'\n'): raise RuntimeError(f'partial row inside checkpoint prefix at row {rows+1}')
   fout.write(raw); rows+=1
   try: r=json.loads(raw)
   except Exception: malformed+=1; continue
   try: f=int(r['fiber']); lam=float(r['wavelength_nm']); m=int(r['order']); key=(f,lam,m)
   except Exception: malformed+=1; continue
   if key in seen: duplicates+=1
   seen.add(key); g=groups[(f,lam)]; g['orders'].add(m)
   nodes=r.get('nodes',[])
   if len(nodes)!=37: g['invalid_nodes']+=1
   for q in nodes:
    try:
     nid=int(q['node']); mask=int(q['accepted_direction_mask_hex'],16)
     if nid not in g['masks'] or mask>>16: g['invalid_nodes']+=1; continue
     g['masks'][nid]|=mask
     g['exceptions']+=int(q.get('first_loss_counts',{}).get('exception',0))
    except Exception: g['invalid_nodes']+=1
 fout.flush()
 prefix_sha=sha_file(prefix)
 if rows!=n: raise RuntimeError(f'prefix rows {rows} != checkpoint count {n}')
 if prefix_sha!=expected: raise RuntimeError(f'checkpoint-bound prefix hash mismatch: {prefix_sha} != {expected}')
 # Validate the captured parent snapshot itself without modifying it.
 full_rows=int(sm['jsonl_rows']); full_sha=sm['jsonl_sha256'].upper()
 if sha_file(src)!=full_sha: raise RuntimeError('snapshot JSONL no longer matches its manifest')
 tail_rows=full_rows-n
 if tail_rows<0: raise RuntimeError('checkpoint count exceeds snapshot rows')
 if malformed or duplicates: raise RuntimeError(f'malformed={malformed}, duplicate keys={duplicates}')
 nodes=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes']
 weights={f:{int(q['node']):float(q['area_weight']) for q in nodes if int(q['fiber'])==f} for f in range(1,6)}
 for f,w in weights.items():
  if len(w)!=37 or abs(sum(w.values())-1)>1e-10: raise RuntimeError(f'invalid source weights for fiber {f}')
 complete=[]; partial=[]
 for (f,lam),g in sorted(groups.items()):
  is_complete=(g['orders']==ORDERS and g['invalid_nodes']==0)
  if not is_complete:
   partial.append({'fiber':f,'wavelength_nm':lam,'orders_present':len(g['orders']),'missing_orders':sorted(ORDERS-g['orders']),'invalid_nodes':g['invalid_nodes']})
   continue
  weighted=sum(weights[f][nid]*mask.bit_count() for nid,mask in g['masks'].items())/16
  complete.append({'fiber':f,'wavelength_nm':lam,'area_weighted_union_fraction':weighted,
   'sampled_directions_with_any_order_gap':sum(mask!=0xFFFF for mask in g['masks'].values()),'legacy_exception_rays_across_tested_orders':g['exceptions']})
 complete.sort(key=lambda x:(x['fiber'],x['wavelength_nm']))
 summary={'identity':'checkpoint-bound immutable all-order JSONL prefix; finite-grid geometry only',
  'source_snapshot':str(snap.relative_to(ROOT)).replace('\\','/'),'output_directory':str(out.relative_to(ROOT)).replace('\\','/'),
  'source_snapshot_manifest_sha256':sha_file(snapshot_manifest),'source_snapshot_checkpoint_sha256':sha_file(cp_path),
  'source_full_jsonl_sha256':full_sha,'source_full_jsonl_rows':full_rows,'source_snapshot_checkpoint_rows_hash_matches_full_file':bool(sm.get('checkpoint_rows_hash_matches_snapshot')),
  'checkpoint_completed_rows':n,'checkpoint_expected_prefix_sha256':expected,'bound_prefix_sha256':prefix_sha,
  'bound_prefix_rows':rows,'excluded_post_checkpoint_rows':tail_rows,'excluded_rows_are_not_used':True,
  'unique_keys':len(seen),'duplicates':duplicates,'malformed':malformed,'group_pairs':len(groups),
  'complete_pairs':len(complete),'complete_pairs_by_fiber':{str(f):{'count':sum(x['fiber']==f for x in complete),'min_nm':min((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None),'max_nm':max((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None)} for f in range(1,6)},
  'minimum_area_weighted_union_fraction':min((x['area_weighted_union_fraction'] for x in complete),default=None),
  'sampled_gap_pairs':sum(x['sampled_directions_with_any_order_gap']>0 for x in complete),
  'complete_pair_results':complete,'incomplete_pairs':partial,
  'scope_limits':['Only checkpoint-bound complete rows; later six rows are excluded.','Finite 37 source-core nodes and 16 interior NA directions on the 2nm wavelength grid.','Geometric union across any of orders 37..111; not task-assigned branch, efficiency, diffraction, fixed extraction/FWHM, continuous wavelength/NA bound, or mechanical-body obstruction.','Exception counts are retained as a separate diagnostic and are not interpreted as accepted rays.']}
 (out/'bound_prefix_manifest.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 audit={k:v for k,v in summary.items() if k not in ('complete_pair_results','incomplete_pairs')}; audit['complete_pair_results']=complete; audit['incomplete_pairs']=partial
 (out/'coverage_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':summary['output_directory'],'rows':rows,'prefix_sha256':prefix_sha,'excluded_tail_rows':tail_rows,'complete_pairs':len(complete),'pairs_by_fiber':summary['complete_pairs_by_fiber'],'sampled_gap_pairs':summary['sampled_gap_pairs'],'coverage_audit_sha256':sha_file(out/'coverage_audit.json')},ensure_ascii=False))
if __name__=='__main__': main()