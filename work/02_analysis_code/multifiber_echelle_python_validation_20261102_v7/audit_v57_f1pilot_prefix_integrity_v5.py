#!/usr/bin/env python3
"""Audit a durable prefix of the v57 fiber1 1nm pilot ray JSONL."""
import argparse,hashlib,json,math
from collections import Counter
from pathlib import Path
ROOT=Path.cwd();RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
OUT=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4'
PITCH_MM=.009; HALF_MM=36.864; EXPECTED_NODES=37; EXPECTED_DIRECTIONS=16

def sha_bytes(b):return hashlib.sha256(b).hexdigest().upper()
def sha_prefix(path,nbytes):
 h=hashlib.sha256();left=nbytes
 with path.open('rb') as f:
  while left:
   b=f.read(min(1<<20,left))
   if not b:break
   h.update(b);left-=len(b)
 return h.hexdigest().upper(),left

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--max-tasks',type=int,default=None,help='audit up to this many already-checkpointed rows; default checkpoint completed count')
 ap.add_argument('--output',type=Path,required=True)
 args=ap.parse_args()
 cp=OUT/'checkpoint.json';rows=OUT/'order_samples.jsonl';manp=OUT/'task_manifest.json'
 cp0=cp.read_bytes();cpdoc=json.loads(cp0.decode('utf-8'));n=int(cpdoc.get('completed',0))
 if args.max_tasks is not None:n=min(n,args.max_tasks)
 if n<=0:raise SystemExit('no checkpointed rows available')
 manifest=json.loads(manp.read_text(encoding='utf-8'))
 task_map={(int(x['fiber']),float(x['wavelength_nm']),int(x['order'])):x for x in manifest['expanded_tasks']}
 node_rows=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
 weights={int(x['node']):float(x['area_weight']) for x in node_rows if int(x['fiber'])==1}
 errors=[];counts=Counter();seen=set();nbytes=0;hash_data=hashlib.sha256();last_complete=True;nonfinite=0;mask_mismatches=0;margin_mismatches=0;source_weight_bad=0;shape_bad=0;role_bad=0;unexpected_states=Counter()
 with rows.open('rb') as f:
  for ix in range(n):
   raw=f.readline()
   if not raw or not raw.endswith(b'\n'):
    last_complete=False;errors.append(f'row {ix+1} absent or partial');break
   nbytes+=len(raw);hash_data.update(raw)
   try:r=json.loads(raw)
   except Exception as e:errors.append(f'row {ix+1} JSON parse error: {type(e).__name__}');continue
   key=(int(r.get('fiber',-1)),float(r.get('wavelength_nm',float('nan'))),int(r.get('order',-1)))
   if key in seen:errors.append(f'duplicate row key {key}')
   seen.add(key)
   if key not in task_map:errors.append(f'row key not in frozen manifest {key}');continue
   if set(r.get('roles',[]))!=set(task_map[key].get('roles',[])):role_bad+=1
   nodes=r.get('nodes',[])
   if len(nodes)!=EXPECTED_NODES:shape_bad+=1;continue
   if [int(q.get('node',-1)) for q in nodes]!=list(range(1,EXPECTED_NODES+1)):shape_bad+=1
   wsum=0.0
   for q in nodes:
    nid=int(q.get('node',-1));w=float(q.get('area_weight',float('nan')));wsum+=w
    if nid not in weights or not math.isclose(w,weights.get(nid,float('nan')),rel_tol=0,abs_tol=1e-14):source_weight_bad+=1
    rays=q.get('ray_results',[])
    if len(rays)!=EXPECTED_DIRECTIONS or int(q.get('n_directions',-1))!=EXPECTED_DIRECTIONS:shape_bad+=1;continue
    mask=0
    for j,ray in enumerate(rays):
     state=str(ray.get('state','missing'));counts[state]+=1
     if state not in {'in_array','outside_array','nonpropagating_order','exception','parallel_detector','behind_detector','aperture_clip'} and state not in ('no_intersection','blocked','missed'):unexpected_states[state]+=1
     if state=='in_array':mask|=1<<j
     if state in ('in_array','outside_array'):
      xy=ray.get('detector_xy_mm');mm=ray.get('array_edge_margin_mm');px=ray.get('array_edge_margin_px')
      try:
       vals=[float(xy[0]),float(xy[1]),float(mm),float(px)]
       if not all(math.isfinite(v) for v in vals):nonfinite+=1
       expect_mm=HALF_MM-max(abs(vals[0]),abs(vals[1]))
       if abs(expect_mm-vals[2])>1e-10 or abs(vals[3]-vals[2]/PITCH_MM)>1e-8:margin_mismatches+=1
       if (state=='in_array')!=(vals[2]>=0):margin_mismatches+=1
      except Exception:margin_mismatches+=1
     elif ray.get('detector_xy_mm') is not None or ray.get('array_edge_margin_mm') is not None or ray.get('array_edge_margin_px') is not None:
      margin_mismatches+=1
    try:stored=int(q.get('accepted_mask_hex','0'),16)
    except Exception:stored=-1
    if stored!=mask or int(q.get('accepted_directions',-1))!=mask.bit_count():mask_mismatches+=1
   if not math.isclose(wsum,1.0,rel_tol=0,abs_tol=1e-10):source_weight_bad+=1
  cp1=cp.read_bytes();cpdoc1=json.loads(cp1.decode('utf-8'));file_hash,remaining=sha_prefix(rows,nbytes)
  prefix_hash=hash_data.hexdigest().upper();prefix_stable=(remaining==0 and file_hash==prefix_hash)
  checkpoint_stable=cp0==cp1;checkpoint_before=int(cpdoc.get('completed',-1));checkpoint_after=int(cpdoc1.get('completed',-1))
  if not prefix_stable:errors.append('captured row prefix changed or shortened during audit')
  if min(checkpoint_before,checkpoint_after)<n:errors.append('checkpoint never confirms all audited rows complete')
  if checkpoint_stable and n==checkpoint_before and cpdoc.get('rows_sha256')!=prefix_hash:errors.append('checkpoint rows_sha256 does not match audited checkpoint prefix')
 if mask_mismatches:errors.append(f'{mask_mismatches} accepted-mask mismatches')
 if margin_mismatches:errors.append(f'{margin_mismatches} detector-margin mismatches')
 if nonfinite:errors.append(f'{nonfinite} nonfinite detector values')
 if source_weight_bad:errors.append(f'{source_weight_bad} source-weight mismatches')
 if shape_bad:errors.append(f'{shape_bad} node/direction shape mismatches')
 if role_bad:errors.append(f'{role_bad} task-role mismatches')
 if unexpected_states:errors.append('unexpected ray status values: '+str(dict(unexpected_states)))
 result={'identity':'v57 fiber1 1nm pilot durable-prefix structural and margin audit',
  'checkpoint_sha256_before':sha_bytes(cp0),'checkpoint_sha256_after':sha_bytes(cp1),'checkpoint_stable_during_audit':checkpoint_stable,
  'checkpoint_completed_before':checkpoint_before,'checkpoint_completed_after':checkpoint_after,'checkpoint_grew_during_audit':checkpoint_after>checkpoint_before,'checkpoint_total':cpdoc1.get('total'),'audited_rows':n,'row_bytes':nbytes,
  'audited_prefix_sha256':prefix_hash,'audited_prefix_stable_against_source':prefix_stable,
  'checkpoint_rows_hash_matches_audited_prefix':cpdoc.get('rows_sha256')==prefix_hash if checkpoint_stable and n==checkpoint_before else None,
  'task_manifest_sha256':sha_bytes(manp.read_bytes()),'unique_keys':len(seen),'last_row_complete':last_complete,
  'ray_state_counts':dict(counts),'mask_mismatches':mask_mismatches,'margin_mismatches':margin_mismatches,'nonfinite_detector_values':nonfinite,
  'source_weight_mismatches':source_weight_bad,'shape_mismatches':shape_bad,'task_role_mismatches':role_bad,'unexpected_states':dict(unexpected_states),
  'errors':errors,'status':'PASS' if not errors else 'FAIL',
  'limits':['Audits only durable prefix; later rows remain unchecked.','Finite fiber1 1nm and 16-direction geometry only; no continuous-domain bound.','No mechanical bodies, physical order efficiency, diffraction PSF/LSF, or wavelength-resolution acceptance.']}
 out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(out.relative_to(ROOT)).replace('\\','/'),'sha256':sha_bytes(out.read_bytes()),'status':result['status'],'audited_rows':n,'ray_states':dict(counts),'errors':errors},indent=2))
if __name__=='__main__':main()
