#!/usr/bin/env python3
"""Independently verify the fiber1 1nm pilot manifest roles against frozen inputs."""
import hashlib,json
from pathlib import Path
from collections import Counter
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
SNAP=RES/'v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T133104/attempt_01'
SCHED=RES/'v57_fullband_lsf_candidate_schedule_20261103.json'
MAN=RES/'v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/task_manifest.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def main():
 snap=json.loads((SNAP/'snapshot_manifest.json').read_text(encoding='utf-8'))
 rows_path=SNAP/'order_samples.jsonl'; cp_path=SNAP/'checkpoint.json'
 if snap.get('snapshot_stable') is not True:raise SystemExit('source snapshot is not stable')
 if snap.get('jsonl_sha256')!=sha(rows_path) or snap.get('checkpoint_sha256')!=sha(cp_path):raise SystemExit('snapshot hash mismatch')
 schedule=json.loads(SCHED.read_text(encoding='utf-8')); manifest=json.loads(MAN.read_text(encoding='utf-8'))
 expected_parent={(1,float(l),m) for l in range(200,601,2) for m in range(37,112)}
 seen=set(); risk={}; exc={}; rows=0
 with rows_path.open(encoding='utf-8') as fh:
  for line in fh:
   r=json.loads(line);rows+=1
   if int(r['fiber'])!=1:continue
   key=(1,float(r['wavelength_nm']),int(r['order']))
   if key in seen:raise SystemExit(f'duplicate parent key {key}')
   seen.add(key)
   hit=any(int(n.get('accepted_direction_mask_hex','0'),16)!=0 for n in r['nodes'])
   if not r.get('candidate_schedule_order',False) and hit:risk.setdefault((1,key[1]),set()).add(key[2])
   if sum(int(n.get('first_loss_counts',{}).get('exception',0)) for n in r['nodes']):exc.setdefault((1,key[1]),set()).add(key[2])
 if seen!=expected_parent:raise SystemExit(f'incomplete parent fiber1 keys: {len(seen)}/{len(expected_parent)}')
 assigned={};expanded={}
 for lam in range(200,601):
  orders=sorted({int(x['order']) for x in schedule['branch_segment_minima'] if int(x['fiber'])==1 and float(x['segment_nm'][0])-1e-9<=lam<=float(x['segment_nm'][1])+1e-9})
  if not orders:raise SystemExit(f'missing schedule assignment at {lam}')
  for m in orders:assigned[(1,float(lam),m)]={'assigned_schedule_order'}
  parents=[lam] if lam%2==0 else [lam-1,lam+1]
  rr=set();ee=set();rs=[];es=[]
  for pl in parents:
   if 200<=pl<=600:
    rr|=risk.get((1,float(pl)),set());ee|=exc.get((1,float(pl)),set())
    if risk.get((1,float(pl))):rs.extend([pl for m in risk[(1,float(pl))]])
    if exc.get((1,float(pl))):es.extend([pl for m in exc[(1,float(pl))]])
  base=set(orders)|rr|ee
  for m in rr:expanded.setdefault((1,float(lam),m),set()).add('allorder_2nm_noncandidate_hit')
  for m in ee:expanded.setdefault((1,float(lam),m),set()).add('allorder_exception_retrace')
  for m in base:
   for neighbor in (m-1,m+1):
    if 37<=neighbor<=111:expanded.setdefault((1,float(lam),neighbor),set()).add('adjacent_order_sensitivity')
 expected=assigned.copy()
 for k,v in expanded.items():expected.setdefault(k,set()).update(v)
 actual={}
 for r in manifest['expanded_tasks']:
  k=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
  if k in actual:raise SystemExit(f'duplicate manifest task {k}')
  actual[k]=set(r.get('roles',[]))
 expected_keys=set(expected);actual_keys=set(actual)
 missing=sorted(expected_keys-actual_keys);extra=sorted(actual_keys-expected_keys)
 role_mismatch=[{'key':list(k),'expected':sorted(expected[k]),'actual':sorted(actual[k])} for k in sorted(expected_keys&actual_keys) if expected[k]!=actual[k]]
 counts=Counter(role for roles in actual.values() for role in roles)
 meta=manifest['metadata']; errors=[]
 if missing:errors.append(f'missing {len(missing)} expected task keys')
 if extra:errors.append(f'{len(extra)} unexpected task keys')
 if role_mismatch:errors.append(f'{len(role_mismatch)} role provenance mismatches')
 if len(manifest['assigned_tasks'])!=len(assigned):errors.append('assigned task count mismatch')
 if meta.get('input_sha256',{}).get('allorder_2nm_rows')!=snap.get('jsonl_sha256'):errors.append('manifest parent JSONL hash mismatch')
 if meta.get('noncandidate_risk_source',{}).get('noncandidate_hit_keys')!=sum(map(len,risk.values())):errors.append('manifest risk source count mismatch')
 result={'identity':'independent fiber1 1nm pilot task-manifest role and key audit',
  'snapshot_directory':str(SNAP.relative_to(ROOT)).replace('\\','/'),'snapshot_jsonl_sha256':sha(rows_path),'snapshot_checkpoint_sha256':sha(cp_path),
  'manifest_sha256':sha(MAN),'parent_fiber1_keys':len(seen),'expected_parent_fiber1_keys':len(expected_parent),'parent_rows_total':rows,
  'assigned_tasks_expected':len(assigned),'assigned_tasks_actual':len(manifest['assigned_tasks']),
  'expanded_tasks_expected':len(expected),'expanded_tasks_actual':len(actual),'missing_keys':missing,'extra_keys':extra,'role_mismatch_count':len(role_mismatch),'role_mismatch_examples':role_mismatch[:10],
  'role_counts':dict(counts),'actual_non_candidate_hit_tasks':sum('allorder_2nm_noncandidate_hit' in v for v in actual.values()),
  'actual_exception_retrace_tasks':sum('allorder_exception_retrace' in v for v in actual.values()),
  'actual_adjacent_sensitivity_tasks':sum('adjacent_order_sensitivity' in v for v in actual.values()),
  'errors':errors,'status':'PASS' if not errors else 'FAIL'}
 out=MAN.parent/'manifest_audit.json';out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(out.relative_to(ROOT)).replace('\\','/'),'sha256':sha(out),'status':result['status'],'expected_tasks':len(expected),'actual_tasks':len(actual),'role_mismatches':len(role_mismatch),'errors':errors,'role_counts':dict(counts)},indent=2))
if __name__=='__main__':main()
