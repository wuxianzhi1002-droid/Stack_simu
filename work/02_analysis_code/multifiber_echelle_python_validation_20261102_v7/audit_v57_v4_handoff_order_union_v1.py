from __future__ import annotations
import argparse, hashlib, json, math, time
from pathlib import Path
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
RUN=RES/'v57_prefix_adaptive_fullcore_refinement_f1_f3_v4'; ROWS=RUN/'groups.jsonl'; MAN=RUN/'selection_manifest.json'
def sha_bytes(b):return hashlib.sha256(b).hexdigest().upper()
def sha_file(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def radii(n):return [math.sqrt((i+.5)/n) for i in range(n)]
def child_weights():
 a=radii(4);b=radii(8);base=sorted(set(a+b));child=sorted(set(base+[(x+y)/2 for x,y in zip(base[:-1],base[1:])]));s=[x*x for x in child];edges=[0.]+[(x+y)/2 for x,y in zip(s[:-1],s[1:])]+[1.];rw=[edges[i+1]-edges[i] for i in range(len(child))];return [w/64 for w in rw for _ in range(64)]
W=child_weights()
def stable_prefix(p):
 b1=p.read_bytes(); end=b1.rfind(b'\n')+1
 if end<=0:raise RuntimeError('no complete JSONL rows')
 prefix=b1[:end]; b2=p.read_bytes()
 if b2[:end]!=prefix:raise RuntimeError('source prefix changed during read')
 return prefix
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='');a=ap.parse_args()
 raw=stable_prefix(ROWS); lines=raw.decode('utf-8').splitlines(); data=[json.loads(x) for x in lines if x.strip()]
 mf=json.loads(MAN.read_text(encoding='utf-8')); grouped={}
 for r in data:grouped.setdefault((int(r['fiber']),float(r['wavelength_nm'])),{})[int(r['order'])]=r
 results=[]
 for (f,lam),orders in sorted(grouped.items()):
  allsrc=[]
  for row in orders.values():allsrc.extend(row.get('source_provenance',[]))
  assigned=sorted({int(s['order']) for s in allsrc if s.get('kind')=='schedule_centerline_low_margin'})
  crossing=sorted({int(m) for s in allsrc for m in s.get('changing_orders',[])})
  target=sorted({m+d for m in set(assigned+crossing) for d in (-1,0,1) if 37<=m+d<=111});target=sorted(set(target)|set(orders))
  perlayer={}
  for layer in ('child_interior','child_rho1','holdout_interior','holdout_rho1','legacy_16'):
   nids=sorted(set(int(n['node']) for row in orders.values() for n in row['nodes']))
   total_per_node=next((int(n['angular'][layer]['total']) for row in orders.values() for n in row['nodes'] if n['angular'][layer]['total']>0),0)
   union_count=0; individual={}; weighted_total=0.; weighted_accept=0.; missing=[]
   for m in target:
    if m not in orders:missing.append(m);continue
    counts=sum(int(n['angular'][layer]['mask_hex'],16).bit_count() for n in orders[m]['nodes']); total=sum(int(n['angular'][layer]['total']) for n in orders[m]['nodes'])
    individual[str(m)]={'accepted':counts,'total':total,'fraction':counts/total if total else None}
   for nid in nids:
    present=[next((n for n in row['nodes'] if int(n['node'])==nid),None) for row in orders.values()];present=[n for n in present if n is not None]
    if not present:continue
    mask=0
    for n in present:mask |= int(n['angular'][layer]['mask_hex'],16)
    union_count+=mask.bit_count();sw=float(present[0]['source_area_weight']);weighted_total+=sw
    if layer=='child_interior':weighted_accept+=sw*sum(W[i] for i in range(len(W)) if (mask>>i)&1)
   denominator=len(nids)*total_per_node
   rec={'target_orders':target,'available_orders':sorted(orders),'missing_orders':missing,'individual_order_counts':individual,
        'finite_order_union_accepted':union_count,'finite_order_union_total':denominator,'finite_order_union_fraction':union_count/denominator if denominator else None}
   if layer=='child_interior':rec['source_area_weighted_direction_union_fraction']=weighted_accept/weighted_total if weighted_total else None
   perlayer[layer]=rec
  results.append({'fiber':f,'wavelength_nm':lam,'assigned_schedule_orders':assigned,'handoff_changing_orders':crossing,
                  'target_neighbor_orders':target,'available_order_keys':sorted(orders),'per_direction_layer':perlayer,
                  'interpretation':'finite sampled geometric union only; not physical order efficiency, optical signal combination, or FWHM'})
 output={'identity':'v57 v4 handoff adjacent-order same-ray-mask union audit','snapshot_kind':'stable complete-row prefix copied from active v4 output','rows':len(data),
         'source_jsonl_path':str(ROWS.relative_to(ROOT)),'source_prefix_bytes':len(raw),'source_prefix_sha256':sha_bytes(raw),
         'selection_manifest_sha256':sha_file(MAN),'v4_runner_sha256':mf['metadata']['input_sha256']['runner_sha256'],
         'direction_weights':'For child_interior only, repeated area weights in r^2 divided equally across 64 azimuths; boundary and holdout layers are raw counts, not area measure.',
         'groups':results}
 out=Path(a.output) if a.output else RES/f"v57_v4_handoff_order_union_audit_{time.strftime('%Y%m%dT%H%M%S')}.json"
 if not out.is_absolute():out=ROOT/out
 out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('x',encoding='utf-8',newline='\n') as f:json.dump(output,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
 print(json.dumps({'output':str(out.relative_to(ROOT)),'rows':len(data),'groups':len(results),'prefix_sha256':sha_bytes(raw),'output_sha256':sha_file(out)},ensure_ascii=False))
if __name__=='__main__':main()
