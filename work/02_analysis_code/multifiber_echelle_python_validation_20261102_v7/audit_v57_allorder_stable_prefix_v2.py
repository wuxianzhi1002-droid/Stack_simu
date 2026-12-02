#!/usr/bin/env python3
"""Freeze a stable live all-order prefix and audit complete fiber/wavelength pairs."""
from __future__ import annotations
import collections, datetime, hashlib, json, shutil, time
from pathlib import Path
import numpy as np

ROOT=Path.cwd()
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUN=RES/'v57_allorder_fullcore_primaryNA_2nm_v1'
ROWS=RUN/'order_samples.jsonl'
CP=RUN/'checkpoint.json'
NODEFILE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'

def hash_bytes(b): return hashlib.sha256(b).hexdigest().upper()
def hash_file(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest().upper()
def stat_sig(p):
 s=p.stat(); return (s.st_size,s.st_mtime_ns)
def main():
 stamp=datetime.datetime.now().strftime('%Y%m%dT%H%M%S')
 base=RUN/f'stable_prefix_snapshot_v2_{stamp}'
 chosen=None; attempts=[]
 for i in range(1,11):
  out=base/f'attempt_{i:02d}'; out.mkdir(parents=True,exist_ok=False)
  r0=stat_sig(ROWS); c0=stat_sig(CP); cp0=CP.read_bytes(); c1=stat_sig(CP)
  if c0!=c1 or len(cp0)!=c1[0]:
   attempts.append({'attempt':i,'stable':False,'reason':'checkpoint changed during read'}); time.sleep(.1); continue
  prefix_bytes=r0[0]
  rows_copy=out/'order_samples.jsonl'; cp_copy=out/'checkpoint.json'
  remaining=prefix_bytes
  with ROWS.open('rb') as src, rows_copy.open('wb') as dst:
   while remaining:
    chunk=src.read(min(1<<20,remaining))
    if not chunk: break
    dst.write(chunk); remaining-=len(chunk)
  copied=rows_copy.stat().st_size
  if copied!=prefix_bytes:
   attempts.append({'attempt':i,'stable':False,'reason':'source prefix shortened during copy','captured_bytes':copied,'requested_bytes':prefix_bytes}); time.sleep(.1); continue
  # Drop an in-progress trailing JSONL record, if the captured size landed inside an append.
  with rows_copy.open('r+b') as f:
   f.seek(0,2); endpos=f.tell()
   if endpos:
    f.seek(endpos-1); last=f.read(1)
    if last!=b'\n':
     f.seek(0); data=f.read(); cut=data.rfind(b'\n')+1
     f.truncate(cut); prefix_bytes=cut
  cp_copy.write_bytes(cp0)
  local_hash=hash_file(rows_copy)
  # Verify the bytes already copied are unchanged at the source; appends beyond the captured prefix are allowed.
  source_hash=hashlib.sha256(); read_left=prefix_bytes
  with ROWS.open('rb') as src:
   while read_left:
    chunk=src.read(min(1<<20,read_left))
    if not chunk: break
    source_hash.update(chunk); read_left-=len(chunk)
  r1=stat_sig(ROWS); c2=stat_sig(CP); cp2=CP.read_bytes(); c3=stat_sig(CP)
  stable=(read_left==0 and source_hash.hexdigest().upper()==local_hash and c0==c2==c3 and cp0==cp2)
  attempts.append({'attempt':i,'stable':stable,'source_rows_size_before':r0[0],'source_rows_size_after':r1[0],
    'captured_prefix_bytes':prefix_bytes,'checkpoint_source_before':c0,'checkpoint_source_after':c3,
    'prefix_hash_matches_source_after_copy':source_hash.hexdigest().upper()==local_hash})
  if stable:
   chosen=(out,rows_copy,cp_copy,cp0); break
  time.sleep(.1)
 if chosen is None: raise SystemExit('Could not verify an immutable row prefix and stable checkpoint in 10 attempts; failed attempts preserved.')
 out,rows_copy,cp_copy,cpbytes=chosen
 cp=json.loads(cpbytes.decode('utf-8'))
 nodes_raw=json.loads(NODEFILE.read_text(encoding='utf-8'))['nodes']
 weights={f:{int(n['node']):float(n['area_weight']) for n in nodes_raw if int(n['fiber'])==f} for f in range(1,6)}
 for f,w in weights.items():
  if len(w)!=37 or abs(sum(w.values())-1)>1e-10: raise RuntimeError(f'invalid source weights for fiber {f}')
 groups=collections.defaultdict(list); seen=set(); duplicates=malformed=0; trailing=False; line_count=0
 with rows_copy.open('rb') as fh:
  for raw in fh:
   if not raw.endswith(b'\n'): trailing=True; continue
   line_count+=1
   try: r=json.loads(raw)
   except Exception: malformed+=1; continue
   try: key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   except Exception: malformed+=1; continue
   if key in seen: duplicates+=1
   seen.add(key); groups[key[:2]].append(r)
 complete=[]; order_range=set(range(37,112))
 for (f,lam),records in groups.items():
  if {int(r['order']) for r in records}!=order_range: continue
  masks={n:0 for n in range(1,38)}; exceptions=0
  for r in records:
   for n in r['nodes']:
    nid=int(n['node']); mask=int(n['accepted_direction_mask_hex'],16)
    if nid not in masks or mask>>16: raise RuntimeError(f'invalid mask at fiber={f}, lambda={lam}, node={nid}')
    masks[nid]|=mask; exceptions+=int(n.get('first_loss_counts',{}).get('exception',0))
  frac=sum(weights[f][nid]*mask.bit_count() for nid,mask in masks.items())/(sum(weights[f].values())*16)
  complete.append({'fiber':f,'wavelength_nm':lam,'area_weighted_union_fraction':frac,
    'sampled_directions_with_any_order_gap':sum(mask!=0xFFFF for mask in masks.values()),
    'legacy_exception_rays_across_tested_orders':exceptions})
 complete.sort(key=lambda x:(x['fiber'],x['wavelength_nm']))
 raw_hash=hash_file(rows_copy); cp_hash=hash_bytes(cpbytes)
 cp_row_hash=cp.get('order_samples_sha256')
 full=(cp.get('stage')=='complete' and cp.get('completed_order_samples')==75375 and line_count==75375 and len(seen)==75375 and duplicates==0 and malformed==0 and not trailing)
 summary={'identity':'immutable stable-prefix snapshot audit; finite-grid all-order geometry only',
  'snapshot_directory':str(out.relative_to(ROOT)).replace('\\','/'),
  'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'snapshot_stable':True,'snapshot_attempts':attempts,
  'checkpoint_sha256':cp_hash,'checkpoint_stage':cp.get('stage'),
  'checkpoint_completed_order_samples':cp.get('completed_order_samples'),
  'checkpoint_order_samples_sha256':cp_row_hash,
  'checkpoint_rows_hash_matches_snapshot':cp_row_hash==raw_hash,
  'jsonl_sha256':raw_hash,'jsonl_size_bytes':rows_copy.stat().st_size,
  'jsonl_rows':line_count,'unique_keys':len(seen),'duplicates':duplicates,'malformed':malformed,'trailing_partial_line':trailing,
  'complete_fiber_wavelength_pairs':len(complete),
  'complete_pairs_by_fiber':{str(f):{'count':sum(x['fiber']==f for x in complete),
    'min_nm':min((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None),
    'max_nm':max((x['wavelength_nm'] for x in complete if x['fiber']==f),default=None)} for f in range(1,6)},
  'sampled_gap_pairs':sum(any(x['sampled_directions_with_any_order_gap'] for x in complete if x['fiber']==f) for f in range(1,6)),
  'minimum_fraction_over_complete_pairs':min((x['area_weighted_union_fraction'] for x in complete),default=None),
  'complete_pair_results':complete,'scan_complete_and_hash_bound':full,
  'limitations':['Only immutable rows present in this prefix; incomplete fiber-wavelength pairs are excluded.',
   'Finite 37-core-node and 16-direction sample; no continuous wavelength/NA bound.',
   'Clear-aperture geometric union only; no order efficiency, diffraction, fixed extraction, or physical solid bodies.',
   'Nonpropagating orders are not counted as accepted; exception classification remains separate.']}
 (out/'snapshot_manifest.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 # Copy completed pair detail into a separately named concise audit output.
 audit={k:v for k,v in summary.items() if k!='complete_pair_results'}
 audit['complete_pair_results']=complete
 audit_path=out/'coverage_audit.json'; audit_path.write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'snapshot':str(out.relative_to(ROOT)).replace('\\','/'),'rows':line_count,
  'complete_pairs':len(complete),'pairs_by_fiber':summary['complete_pairs_by_fiber'],
  'min_fraction':summary['minimum_fraction_over_complete_pairs'],'sampled_gap_pairs':summary['sampled_gap_pairs'],
  'checkpoint_hash_matches_rows':summary['checkpoint_rows_hash_matches_snapshot'],
  'full_scan':full,'audit_sha256':hash_file(audit_path)},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
