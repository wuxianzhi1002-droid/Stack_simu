"""Bind early and tail local-envelope audits into a full88-order certificate.
Previously verified44-72 are reused by exact hashes. Tail72-131 recomputes72
only to establish the new72/73 boundary; none of the28 old pairs is repeated.
"""
from pathlib import Path
import json
from audit_stage2_envelopes_v1 import sha,cache
p=Path(__file__).resolve().parent
parents=[p/'stage2_local_envelopes044_072_audit_v1.json',p/'stage2_local_envelopes072_131_audit_v1.json'];checks={};orders={};pairs={};provenance=[]
for f in parents:
 r=json.loads(f.read_text(encoding='utf8'));checks[f.name+':parent_PASS']=r['status']=='PASS_LOCAL_PCHIP_BEZIER_ENVELOPES' and all(r['checks'].values());provenance.append({'file':f.name,'sha256':sha(f)})
 for o in r['orders']:
  m=o['order'];checks[f'{f.name}:m{m}:current_cache_hash']=sha(cache(m))==o['sha256']
  if m in orders:checks[f'boundary_m{m}:identical_summary']=o==orders[m]
  else:orders[m]=o
 for pair in r['pairs']:
  key=(pair['order'],pair['next_order'])
  if key in pairs:raise ValueError('Do not duplicate already audited adjacent pairs')
  pairs[key]=pair
 for k,v in r['checks'].items():
  if k in checks:checks[k]=checks[k] and bool(v)
  else:checks[k]=bool(v)
checks['all88_orders']=set(orders)==set(range(44,132));checks['all87_pairs']=set(pairs)=={(m,m+1) for m in range(44,131)};checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
report={'status':'PASS_ALL88_LOCAL_PCHIP_BEZIER_ENVELOPES' if ok else 'FAIL_ALL88_LOCAL_PCHIP_BEZIER_ENVELOPES','checks':checks,'failed':[k for k,v in checks.items() if not v],'parent_reports':provenance,'orders':[orders[m] for m in sorted(orders)],'pairs':[pairs[k] for k in sorted(pairs)],'order_count':len(orders),'adjacent_pair_count':len(pairs),'minimum_conservative_cross_gap_mm':min(x['conservative_minimum_cross_gap_mm'] for x in pairs.values() if x['conservative_minimum_cross_gap_mm'] is not None),'minimum_conservative_CCD_edge_margin_mm':min(x['conservative_interpolation_edge_margin_mm'] for x in orders.values()),'scope':'Complete interval enclosures of the fixed4704 PCHIP ray curves plus native holdout points. Verified partial results reused by cache hashes, no repeated unchanged old pair computation. Not a certified continuous-native interpolation-error bound or diffraction/straylight result.'}
f=p/'stage2_all_local_envelopes_audit_v1.json'
if f.exists():raise FileExistsError(f)
f.write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:report[k] for k in ['status','failed','order_count','adjacent_pair_count','minimum_conservative_cross_gap_mm','minimum_conservative_CCD_edge_margin_mm']},indent=2));raise SystemExit(0 if ok else 1)
