#!/usr/bin/env python3
"""Stream-audit the 1nm candidate±adjacent task manifest against complete 2nm all-order detector masks."""
from __future__ import annotations
import argparse, hashlib, json, math, os, sys, time
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
MANIFEST=RES/"v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json"
ALLDIR=RES/"v57_allorder_fullcore_primaryNA_2nm_v1"
ALLROWS=ALLDIR/"order_samples.jsonl"
ALLCP=ALLDIR/"checkpoint.json"
ALLSUMMARY=ALLDIR/"summary.json"
ALLCOVERAGE=ALLDIR/"coverage_by_fiber_wavelength.jsonl"
OUT=RES/"v57_candidate_v1_allorder_hit_key_audit_v2_even_alignment"
EXPECTED_ROWS=75375
EXPECTED_RAW_SHA="2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4"
EXPECTED_MANIFEST_SHA="2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706"
ORDER_MIN,ORDER_MAX=37,111


def sha_file(p:Path)->str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest().upper()

def preflight():
    for p in (MANIFEST,ALLROWS,ALLCP,ALLSUMMARY,ALLCOVERAGE):
        if not p.is_file(): raise FileNotFoundError(p)
    mh=sha_file(MANIFEST); cp=json.loads(ALLCP.read_text(encoding='utf-8')); sm=json.loads(ALLSUMMARY.read_text(encoding='utf-8'))
    if cp.get('stage')!='complete' or cp.get('completed_order_samples')!=EXPECTED_ROWS or cp.get('total_order_samples')!=EXPECTED_ROWS:
        raise RuntimeError(f"all-order scan not complete: {cp.get('completed_order_samples')}/{cp.get('total_order_samples')} stage={cp.get('stage')}")
    if cp.get('order_samples_sha256')!=EXPECTED_RAW_SHA or sm.get('order_samples_sha256')!=EXPECTED_RAW_SHA:
        raise RuntimeError('checkpoint/summary raw row hash does not match frozen expected source SHA')
    if mh!=EXPECTED_MANIFEST_SHA: raise RuntimeError(f"candidate manifest hash changed: {mh}")
    manifest=json.loads(MANIFEST.read_text(encoding='utf-8'))
    if len(manifest.get('expanded_tasks',[]))!=8421 or len(manifest.get('assigned_tasks',[]))!=4481:
        raise RuntimeError('candidate manifest task counts differ from frozen v1 identity')
    return manifest,cp,sm,mh

def emit_json(p:Path,obj):
    p.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')

def run(preflight_only=False):
    manifest,cp,sm,mh=preflight()
    if preflight_only:
        print(json.dumps({'stage':'preflight_pass','manifest_sha256':mh,'manifest_expanded_tasks':len(manifest['expanded_tasks']),
          'allorder_expected_rows':EXPECTED_ROWS,'allorder_expected_sha256':EXPECTED_RAW_SHA,'allorder_bytes':ALLROWS.stat().st_size,
          'no_scan_started':True},indent=2)); return
    assigned=set(); expanded=set(); roles={}; assigned_by_pair=defaultdict(set); expanded_by_pair=defaultdict(set)
    for r in manifest['assigned_tasks']:
        k=(int(r['fiber']),float(r['wavelength_nm']),int(r['order'])); assigned.add(k); assigned_by_pair[k[:2]].add(k[2])
    for r in manifest['expanded_tasks']:
        k=(int(r['fiber']),float(r['wavelength_nm']),int(r['order'])); expanded.add(k); roles[k]=list(r.get('roles',[])); expanded_by_pair[k[:2]].add(k[2])
    if len(assigned)!=4481 or len(expanded)!=8421: raise RuntimeError('duplicate or malformed candidate manifest keys')

    if OUT.exists(): raise RuntimeError(f'audit output already exists; preserve it and choose a new version: {OUT}')
    OUT.mkdir(parents=True,exist_ok=False)
    omitted_path=OUT/'omitted_2nm_detector_hit_keys.jsonl'
    exception_path=OUT/'uncovered_2nm_legacy_exception_keys.jsonl'
    seen=set(); pair_hit_orders=defaultdict(set); pair_exception_orders=defaultdict(set); pair_non_candidate_hits=defaultdict(set); pair_candidate_orders=defaultdict(set)
    metrics=Counter(); first_losses=Counter(); task_role_hit=Counter(); hit_by_fiber=Counter(); omitted_by_fiber=Counter()
    omitted_nonadjacent=Counter(); omitted_adjacent=Counter(); candidate_mismatch=[]; schema_errors=[]
    raw_hasher=hashlib.sha256(); t0=time.time(); n=0
    with ALLROWS.open('rb',buffering=1024*1024) as src, omitted_path.open('w',encoding='utf-8',newline='\n') as om, exception_path.open('w',encoding='utf-8',newline='\n') as exout:
        for raw in src:
            raw_hasher.update(raw); n+=1
            try: r=json.loads(raw)
            except Exception as e: raise RuntimeError(f'malformed row {n}: {e}') from e
            f=int(r['fiber']); lam=float(r['wavelength_nm']); m=int(r['order']); key=(f,lam,m); pair=(f,lam)
            if key in seen: raise RuntimeError(f'duplicate all-order key {key}')
            seen.add(key)
            if not (lam.is_integer() and int(lam)%2==0): raise RuntimeError(f'unexpected wavelength grid key {key}')
            nodes=r.get('nodes')
            if not isinstance(nodes,list) or len(nodes)!=37: raise RuntimeError(f'node count invalid row {n}: {key}')
            accepted_total=0; exception_total=0; row_first=Counter()
            node_ids=set()
            for nd in nodes:
                nid=int(nd['node']); node_ids.add(nid)
                if int(nd.get('n_directions',-1))!=16: raise RuntimeError(f'direction count invalid row {n} {key} node{nid}')
                mask=int(nd.get('accepted_direction_mask_hex',''),16)
                if mask<0 or mask>0xFFFF: raise RuntimeError(f'invalid direction mask row {n} {key} node{nid}')
                if int(nd.get('accepted_directions',-1))!=mask.bit_count(): raise RuntimeError(f'mask/count mismatch row {n} {key} node{nid}')
                accepted_total+=mask.bit_count()
                fl=nd.get('first_loss_counts',{})
                if not isinstance(fl,dict) or sum(int(v) for v in fl.values())!=16: raise RuntimeError(f'first_loss counts do not sum to 16 row {n} {key} node{nid}')
                for state,count in fl.items():
                    row_first[str(state)]+=int(count); first_losses[str(state)]+=int(count)
                exception_total+=int(fl.get('exception',0))
            if node_ids!=set(range(1,38)): raise RuntimeError(f'node id set mismatch row {n} {key}')
            if bool(r.get('candidate_schedule_order',False)): pair_candidate_orders[pair].add(m)
            hit=accepted_total>0
            if hit:
                metrics['allorder_rows_with_detector_hits']+=1
                pair_hit_orders[pair].add(m); hit_by_fiber[f]+=1
                if not bool(r.get('candidate_schedule_order',False)):
                    pair_non_candidate_hits[pair].add(m)
                if key in expanded:
                    metric='assigned' if 'assigned_schedule_order' in roles[key] else 'adjacent'
                    task_role_hit[metric]+=1
                else:
                    metrics['v1_manifest_omitted_detector_hit_keys']+=1; omitted_by_fiber[f]+=1
                    assigned_ms=assigned_by_pair.get(pair,set())
                    dist=min((abs(m-a) for a in assigned_ms),default=10**6)
                    category='candidate_order_omission' if bool(r.get('candidate_schedule_order',False)) else ('adjacent_omission' if dist==1 else 'nonadjacent_nonassigned_hit')
                    metrics[category]+=1; omitted_nonadjacent[f]+=int(category=='nonadjacent_nonassigned_hit'); omitted_adjacent[f]+=int(category=='adjacent_omission')
                    om.write(json.dumps({'fiber':f,'wavelength_nm':lam,'order':m,'accepted_sampled_rays':accepted_total,
                      'candidate_schedule_order':bool(r.get('candidate_schedule_order',False)),'nearest_assigned_order_distance':None if dist==10**6 else dist,
                      'omission_class':category,'first_loss_counts':dict(row_first)},separators=(',',':'),allow_nan=False)+'\n')
            if exception_total:
                metrics['legacy_exception_order_keys']+=1; metrics['legacy_exception_ray_count']+=exception_total
                pair_exception_orders[pair].add(m)
                if key not in expanded:
                    metrics['legacy_exception_keys_omitted_by_v1_manifest']+=1
                    exout.write(json.dumps({'fiber':f,'wavelength_nm':lam,'order':m,'legacy_exception_rays':exception_total,
                      'detector_hit_in_same_order':hit,'candidate_schedule_order':bool(r.get('candidate_schedule_order',False)),
                      'in_v1_manifest':False,'status':'legacy exception not retried/classified in 2nm source'},separators=(',',':'),allow_nan=False)+'\n')
            if n%10000==0:
                print(json.dumps({'rows_scanned':n,'bytes_scanned_approx':None,'elapsed_s':round(time.time()-t0,1),'omitted_hits_so_far':metrics['v1_manifest_omitted_detector_hit_keys']}),flush=True)
    actual_raw_sha=raw_hasher.hexdigest().upper()
    if n!=EXPECTED_ROWS: raise RuntimeError(f'row count mismatch {n}/{EXPECTED_ROWS}')
    if actual_raw_sha!=EXPECTED_RAW_SHA: raise RuntimeError(f'raw file hash mismatch {actual_raw_sha}')

    # Compare schedule-assigned keys against the all-order row flags, then emulate v4's risk/exception/adjacent closure.
    v4_expanded=set(); assigned_mismatch=[]; all_pairs=0; v4_coarse_hit_missing=0
    odd_lambda_pairs_not_scanned=0
    for pair in sorted(set(assigned_by_pair)|set(pair_candidate_orders)):
        if not float(pair[1]).is_integer() or int(pair[1])%2!=0:
            odd_lambda_pairs_not_scanned+=1
            continue
        if assigned_by_pair.get(pair,set())!=pair_candidate_orders.get(pair,set()):
            assigned_mismatch.append({'fiber':pair[0],'wavelength_nm':pair[1],
                'manifest_orders':sorted(assigned_by_pair.get(pair,set())),
                'allorder_candidate_flag_orders':sorted(pair_candidate_orders.get(pair,set()))})
    for f in range(1,6):
      for lam_i in range(200,601):
        lam=float(lam_i); pair=(f,lam); all_pairs+=1
        ms=assigned_by_pair.get(pair,set())
        parents=sorted({float(max(200,min(600,math.floor(lam/2)*2))),float(max(200,min(600,math.ceil(lam/2)*2)))})
        risk=set(); excs=set()
        for pl in parents:
            pp=(f,pl); risk |= pair_non_candidate_hits.get(pp,set()); excs |= pair_exception_orders.get(pp,set())
        base=set(ms)|risk|excs
        expanded_orders=set(base)
        for m in base:
            for adj in (m-1,m+1):
                if ORDER_MIN<=adj<=ORDER_MAX: expanded_orders.add(adj)
        for m in expanded_orders: v4_expanded.add((f,lam,m))
        if lam_i%2==0:
            for m in pair_hit_orders.get(pair,set()):
                if (f,lam,m) not in v4_expanded: v4_coarse_hit_missing+=1
    omitted_path_hash=sha_file(omitted_path); exception_path_hash=sha_file(exception_path)
    out={
      'status':'COMPLETE_HASH_BOUND_FINITE_GRID_CROSSCHECK_NOT_ACCEPTANCE',
      'inputs':{'candidate_manifest':str(MANIFEST.relative_to(ROOT)).replace('\\','/'),'candidate_manifest_sha256':mh,
        'allorder_rows':str(ALLROWS.relative_to(ROOT)).replace('\\','/'),'allorder_rows_expected_sha256':EXPECTED_RAW_SHA,
        'allorder_rows_actual_sha256':actual_raw_sha,'allorder_checkpoint_sha256':sha_file(ALLCP),'allorder_summary_sha256':sha_file(ALLSUMMARY),
        'allorder_coverage_aggregate_sha256':sha_file(ALLCOVERAGE)},
      'counts':{'manifest_assigned_tasks':len(assigned),'manifest_candidate_plus_adjacent_tasks':len(expanded),
        'allorder_rows_scanned':n,'allorder_unique_keys':len(seen),'fiber_lambda_pairs':all_pairs,
        'allorder_rows_with_detector_hits':metrics['allorder_rows_with_detector_hits'],
        'v1_manifest_omitted_detector_hit_keys':metrics['v1_manifest_omitted_detector_hit_keys'],
        'odd_lambda_fiber_pairs_not_comparable_to_2nm_scan':odd_lambda_pairs_not_scanned,
        'omitted_hit_class_counts':{k:metrics[k] for k in ['candidate_order_omission','adjacent_omission','nonadjacent_nonassigned_hit']},
        'v1_hit_keys_captured_by_role':dict(task_role_hit),'legacy_exception_order_keys':metrics['legacy_exception_order_keys'],
        'legacy_exception_ray_count':metrics['legacy_exception_ray_count'],
        'legacy_exception_keys_omitted_by_v1_manifest':metrics['legacy_exception_keys_omitted_by_v1_manifest'],
        'first_loss_counts_all_directions':dict(first_losses),'v4_emulated_tasks':len(v4_expanded),
        'v4_emulated_even_grid_hit_keys_missing':v4_coarse_hit_missing,'assigned_manifest_pair_mismatches':len(assigned_mismatch)},
      'by_fiber':{str(f):{'allorder_hit_keys':hit_by_fiber[f],'v1_omitted_hit_keys':omitted_by_fiber[f],
          'omitted_adjacent':omitted_adjacent[f],'omitted_nonadjacent_nonassigned':omitted_nonadjacent[f]} for f in range(1,6)},
      'example_omissions':[],
      'validation':{'exact_unique_key_count':len(seen)==EXPECTED_ROWS,'all_rows_37_nodes_16_dirs':True,
        'mask_popcount_matches_count':True,'first_loss_count_sum_16_per_node':True,
        'candidate_manifest_assigned_pairs_match_on_scanned_even_lambda':len(assigned_mismatch)==0,
        'unscanned_odd_lambda_pairs_explicitly_excluded':odd_lambda_pairs_not_scanned==1000,
        'raw_rows_hash_matches_checkpoint':actual_raw_sha==cp.get('order_samples_sha256')==sm.get('order_samples_sha256'),
        'v4_even_grid_hit_closure_complete':v4_coarse_hit_missing==0},
      'sidecars':{'omitted_hit_keys_jsonl':str(omitted_path.relative_to(ROOT)).replace('\\','/'),'omitted_hit_keys_sha256':omitted_path_hash,
        'uncovered_legacy_exception_keys_jsonl':str(exception_path.relative_to(ROOT)).replace('\\','/'),'uncovered_legacy_exception_keys_sha256':exception_path_hash},
      'interpretation_limits':['The 2nm scan is finite 37-core-node ×16-direction geometry only; masks indicate sampled detector-array intersection, not diffraction efficiency, signal extraction, continuous-NA/band coverage, or solid-body obstruction.',
        'All-order legacy exception counts are generic first_loss_counts; this scanner records the raw state but does not classify the exceptions. They are not detector hits. The 1nm v1 trace stores arbitrary exceptions as state=exception and its coverage aggregation only unions in_array masks, so exceptions do not become false accepted bits but are not separately surfaced in its aggregate coverage summary.',
        'The emulated v4 expansion is a task-set closure check only. Risk from neighboring even-grid wavelengths is not proof of an odd-nm trace result.']
    }
    with omitted_path.open(encoding='utf-8') as f:
      for _ in range(20):
        line=f.readline()
        if not line: break
        out['example_omissions'].append(json.loads(line))
    result=OUT/'result.json'; emit_json(result,out)
    print(json.dumps({'stage':'complete','result':str(result.relative_to(ROOT)).replace('\\','/'),
      'result_sha256':sha_file(result),'rows':n,'raw_sha256':actual_raw_sha,'omitted_hits':metrics['v1_manifest_omitted_detector_hit_keys'],
      'nonadjacent_hits':metrics['nonadjacent_nonassigned_hit'],'v4_even_hit_closure_missing':v4_coarse_hit_missing,'elapsed_s':round(time.time()-t0,1)},indent=2),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--preflight-only',action='store_true'); ap.add_argument('--run',action='store_true'); a=ap.parse_args()
    if a.preflight_only==a.run: ap.error('choose exactly one of --preflight-only or --run')
    run(a.preflight_only)
