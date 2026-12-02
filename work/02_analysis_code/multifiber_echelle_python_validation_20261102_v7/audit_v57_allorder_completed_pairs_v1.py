from __future__ import annotations
import collections, datetime, hashlib, json, math
from pathlib import Path
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUN=RES/'v57_allorder_fullcore_primaryNA_2nm_v1'; ROWS=RUN/'order_samples.jsonl'; CP=RUN/'checkpoint.json'
NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
def sha_bytes(b:bytes)->str:return hashlib.sha256(b).hexdigest().upper()
def sha_file(p:Path)->str:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def main():
 before=ROWS.stat().st_size; cp_before=json.loads(CP.read_text(encoding='utf-8'))
 nodes_raw=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes']
 weights={f:{int(n['node']):float(n['area_weight']) for n in nodes_raw if int(n['fiber'])==f} for f in range(1,6)}
 for f,w in weights.items():
  if len(w)!=37 or abs(sum(w.values())-1)>1e-10:raise RuntimeError(f'invalid source weights for fiber {f}: count={len(w)} sum={sum(w.values())}')
 raw_groups=collections.defaultdict(list); seen=set(); duplicate=0; malformed=0; trailing_partial=False; raw_hash=hashlib.sha256(); line_count=0
 with ROWS.open('rb') as fh:
  for raw in fh:
   raw_hash.update(raw)
   if not raw.endswith(b'\n'):
    trailing_partial=True;continue
   line_count+=1
   try:r=json.loads(raw)
   except Exception:
    malformed+=1;continue
   try:key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   except Exception:malformed+=1;continue
   if key in seen:duplicate+=1
   seen.add(key);raw_groups[key[:2]].append(r)
 after=ROWS.stat().st_size; cp_after=json.loads(CP.read_text(encoding='utf-8'))
 complete=[]; order_range=set(range(37,112))
 for (f,lam),records in raw_groups.items():
  if {int(r['order']) for r in records}!=order_range:continue
  masks={n:0 for n in range(1,38)}; exceptions=0
  for r in records:
   for n in r['nodes']:
    nid=int(n['node']);m=int(n['accepted_direction_mask_hex'],16)
    if nid not in masks or m>>16:raise RuntimeError(f'invalid node/mask at {(f,lam,nid)}')
    masks[nid]|=m;exceptions+=int(n.get('first_loss_counts',{}).get('exception',0))
  numerator=sum(weights[f][nid]*mask.bit_count() for nid,mask in masks.items())
  denominator=sum(weights[f].values())*16
  frac=numerator/denominator
  complete.append({'fiber':f,'wavelength_nm':lam,'area_weighted_union_fraction':frac,
                   'sampled_directions_with_any_order_gap':sum(mask!=0xFFFF for mask in masks.values()),
                   'legacy_exception_rays_across_tested_orders':exceptions})
 complete.sort(key=lambda x:(x['fiber'],x['wavelength_nm']))
 stable=(before==after and cp_before==cp_after and not trailing_partial)
 full=(cp_after.get('stage')=='complete' and cp_after.get('completed_order_samples')==75375 and line_count==75375 and len(seen)==75375 and duplicate==0 and malformed==0 and not trailing_partial)
 summary={'identity':'read-only all-order coverage audit over complete fiber-wavelength cells from a live or completed 2nm scan; finite-grid only',
  'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checkpoint_before':cp_before,'checkpoint_after':cp_after,
  'jsonl_bytes_before':before,'jsonl_bytes_after':after,'jsonl_snapshot_sha256':raw_hash.hexdigest().upper(),'checkpoint_rows_sha256_matches_snapshot':cp_after.get('order_samples_sha256')==raw_hash.hexdigest().upper(),
  'snapshot_stable_during_read':stable,'scan_complete_and_hash_bound':full,'jsonl_rows_read':line_count,'unique_keys':len(seen),'duplicates':duplicate,'malformed_lines':malformed,'trailing_partial_line':trailing_partial,
  'complete_fiber_wavelength_pairs':len(complete),'complete_pairs_by_fiber':{str(f):{'count':sum(x['fiber']==f for x in complete),'min_nm':min((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None),'max_nm':max((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None)} for f in range(1,6)},
  'sampled_gap_pairs':sum(any(x['sampled_directions_with_any_order_gap'] for x in complete if x['fiber']==f) for f in range(1,6)),
  'minimum_fraction_over_complete_pairs':min((x['area_weighted_union_fraction'] for x in complete),default=None),
  'complete_pair_results':complete,
  'limitations':['A complete pair means all 75 orders m37..m111 were traced for that fiber and 2nm wavelength cell.','Finite 37-core-node and 16-direction sample only; no continuous wavelength/angle bound.','All-order union is geometric reachability in the clear-aperture model; efficiencies, diffraction, fixed extraction, and BODIES physical solids are excluded.','A nonpropagating-order exception is not counted as an accepted hit; exception classification remains a separate audit.','A live partial snapshot is diagnostic and is not a full-band acceptance result.']}
 ts=datetime.datetime.now().strftime('%Y%m%dT%H%M%S')
 out=RUN/f'completed_pair_coverage_audit_{ts}.json';out.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(out.relative_to(ROOT)),'complete_pairs':len(complete),'scan_complete_and_hash_bound':full,'stable_snapshot':stable,'minimum_fraction':summary['minimum_fraction_over_complete_pairs'],'sampled_gap_pairs':summary['sampled_gap_pairs'],'sha256':sha_file(out)},indent=2))
if __name__=='__main__':main()
