from __future__ import annotations
import argparse,collections,hashlib,json
from pathlib import Path
ROOT=Path.cwd(); NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'; ORDERS=set(range(37,112))
def h(p):
 d=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): d.update(b)
 return d.hexdigest().upper()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--snapshot',required=True); ap.add_argument('--prefix-dir',required=True); a=ap.parse_args()
 snap=ROOT/a.snapshot; out=ROOT/a.prefix_dir; cp=json.loads((snap/'checkpoint.json').read_text(encoding='utf-8')); sm=json.loads((snap/'snapshot_manifest.json').read_text(encoding='utf-8')); p=out/'order_samples_checkpoint_bound.jsonl'
 if not p.is_file(): raise RuntimeError('bound prefix file missing')
 n=int(cp['completed_order_samples']); expected=cp['order_samples_sha256'].upper(); ph=h(p)
 if ph!=expected: raise RuntimeError(f'prefix hash mismatch {ph} != {expected}')
 if h(snap/'order_samples.jsonl')!=sm['jsonl_sha256'].upper(): raise RuntimeError('source snapshot changed relative to manifest')
 if int(sm['jsonl_rows'])-n<0: raise RuntimeError('checkpoint row count exceeds snapshot')
 nodes=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes']; weights={f:{int(q['node']):float(q['area_weight']) for q in nodes if int(q['fiber'])==f} for f in range(1,6)}
 if any(len(w)!=37 or abs(sum(w.values())-1)>1e-10 for w in weights.values()): raise RuntimeError('invalid core weights')
 g=collections.defaultdict(lambda:{'orders':set(),'masks':{i:0 for i in range(1,38)},'invalid':0,'exceptions':0}); seen=set(); malformed=dups=rows=0
 with p.open('rb') as f:
  for raw in f:
   rows+=1
   if not raw.endswith(b'\n'): raise RuntimeError('unterminated prefix row')
   try:r=json.loads(raw); key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   except Exception: malformed+=1; continue
   if key in seen: dups+=1
   seen.add(key); z=g[key[:2]]; z['orders'].add(key[2]); ns=r.get('nodes',[])
   if len(ns)!=37:z['invalid']+=1
   for q in ns:
    try:
     i=int(q['node']); m=int(q['accepted_direction_mask_hex'],16)
     if i not in z['masks'] or m>>16:z['invalid']+=1; continue
     z['masks'][i]|=m; z['exceptions']+=int(q.get('first_loss_counts',{}).get('exception',0))
    except Exception:z['invalid']+=1
 if rows!=n or malformed or dups: raise RuntimeError(f'row/schema audit failed rows={rows}, malformed={malformed}, duplicates={dups}')
 complete=[]; partial=[]
 for (fiber,lam),z in sorted(g.items()):
  if z['orders']!=ORDERS or z['invalid']:
   partial.append({'fiber':fiber,'wavelength_nm':lam,'orders_present':len(z['orders']),'missing_orders':sorted(ORDERS-z['orders']),'invalid_nodes':z['invalid']}); continue
  frac=sum(weights[fiber][i]*m.bit_count() for i,m in z['masks'].items())/16
  complete.append({'fiber':fiber,'wavelength_nm':lam,'area_weighted_union_fraction':frac,'sampled_directions_with_any_order_gap':sum(m!=65535 for m in z['masks'].values()),'legacy_exception_rays_across_tested_orders':z['exceptions']})
 summary={'identity':'checkpoint-bound immutable all-order prefix audit; finite-grid geometry only','source_snapshot':a.snapshot,'prefix_directory':a.prefix_dir,'snapshot_manifest_sha256':h(snap/'snapshot_manifest.json'),'checkpoint_sha256':h(snap/'checkpoint.json'),'source_full_jsonl_sha256':h(snap/'order_samples.jsonl'),'snapshot_manifest_full_jsonl_sha256':sm['jsonl_sha256'].upper(),'checkpoint_bound_rows':n,'prefix_rows':rows,'checkpoint_expected_prefix_sha256':expected,'prefix_sha256':ph,'excluded_post_checkpoint_rows':int(sm['jsonl_rows'])-n,'source_snapshot_rows':int(sm['jsonl_rows']),'duplicates':dups,'malformed':malformed,'complete_pairs':len(complete),'complete_pairs_by_fiber':{str(f):{'count':sum(r['fiber']==f for r in complete),'min_nm':min((r['wavelength_nm'] for r in complete if r['fiber']==f),default=None),'max_nm':max((r['wavelength_nm'] for r in complete if r['fiber']==f),default=None)} for f in range(1,6)},'sampled_gap_pairs':sum(r['sampled_directions_with_any_order_gap']>0 for r in complete),'minimum_union_fraction':min((r['area_weighted_union_fraction'] for r in complete),default=None),'limitations':['Only rows bound by checkpoint count and hash; appended tail excluded.','Finite 37-core × 16 direction samples on 2nm wavelength grid; no continuous lambda/NA bound.','Any-order geometric union only: no assigned schedule branch, order efficiency, diffraction, extraction/FWHM, or mechanical bodies.']}
 for name,obj in (('bound_prefix_manifest.json',summary),('coverage_audit.json',{**summary,'complete_pair_results':complete,'incomplete_pairs':partial})):
  target=out/name
  if target.exists(): raise RuntimeError(f'refuse overwrite {target}')
  target.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'rows':rows,'prefix_sha256':ph,'excluded_tail_rows':summary['excluded_post_checkpoint_rows'],'complete_pairs':len(complete),'pairs_by_fiber':summary['complete_pairs_by_fiber'],'sampled_gap_pairs':summary['sampled_gap_pairs'],'audit_sha256':h(out/'coverage_audit.json')},ensure_ascii=False))
if __name__=='__main__':main()
