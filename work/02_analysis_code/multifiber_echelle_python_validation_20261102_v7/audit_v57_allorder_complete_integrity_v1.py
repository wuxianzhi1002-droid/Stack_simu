#!/usr/bin/env python3
"""Read-only integrity audit for the completed v57 2nm all-order geometry scan."""
from __future__ import annotations
import hashlib, json
from collections import Counter
from pathlib import Path

ROOT=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1')
OUT=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_complete_integrity_audit_v1/result.json')

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest().upper()

def load(path): return json.loads(path.read_text(encoding='utf-8'))

def main():
    cp=load(ROOT/'checkpoint.json'); sm=load(ROOT/'summary.json'); asm=load(ROOT/'all_order_summary.json')
    raw=ROOT/'order_samples.jsonl'; cov=ROOT/'coverage_by_fiber_wavelength.jsonl'
    raw_sha=sha(raw); cov_sha=sha(cov)
    expected={(f,float(l),m) for f in range(1,6) for l in range(200,601,2) for m in range(37,112)}
    seen=set(); rows=0; ray_count=0; loss=Counter(); invalid=[]
    # Per (fiber, wavelength): per-node unions of all orders and schedule-marked orders.
    unions={}
    with raw.open(encoding='utf-8') as fh:
        for line_no,line in enumerate(fh,1):
            if not line.endswith('\n'): invalid.append({'line':line_no,'error':'missing_final_newline'})
            try: r=json.loads(line)
            except Exception as e:
                invalid.append({'line':line_no,'error':'json','detail':str(e)}); continue
            rows+=1; f=int(r['fiber']); lam=float(r['wavelength_nm']); m=int(r['order']); key=(f,lam,m)
            if key in seen: invalid.append({'line':line_no,'error':'duplicate_key','key':key})
            seen.add(key)
            if key not in expected: invalid.append({'line':line_no,'error':'unexpected_key','key':key})
            nd=r.get('nodes',[])
            if len(nd)!=37: invalid.append({'line':line_no,'error':'node_count','count':len(nd)}); continue
            agg=unions.setdefault((f,lam),{'all':[0]*37,'candidate':[0]*37,'orders':[]})
            is_candidate=bool(r.get('candidate_schedule_order'))
            if is_candidate: agg['orders'].append(m)
            for j,n in enumerate(nd):
                if int(n.get('node',-1))!=j+1: invalid.append({'line':line_no,'error':'node_id','node':j+1})
                mask=int(n.get('accepted_direction_mask_hex','0'),16)
                if mask<0 or mask>0xFFFF: invalid.append({'line':line_no,'error':'mask_range','node':j+1})
                pop=mask.bit_count()
                if pop!=int(n.get('accepted_directions',-1)) or int(n.get('n_directions',-1))!=16:
                    invalid.append({'line':line_no,'error':'mask_count','node':j+1})
                fl=n.get('first_loss_counts',{})
                if sum(int(v) for v in fl.values())!=16:
                    invalid.append({'line':line_no,'error':'first_loss_total','node':j+1,'counts':fl})
                if int(fl.get('',0))!=pop:
                    invalid.append({'line':line_no,'error':'accepted_vs_first_loss','node':j+1,'accepted':pop,'loss_counts':fl})
                for state,v in fl.items(): loss[state]+=int(v)
                agg['all'][j] |= mask
                if is_candidate: agg['candidate'][j] |= mask
                ray_count+=16
    # Independent coverage from masks, each core node has equal area weight in source table.
    per=[]
    for f in range(1,6):
        for lam in range(200,601,2):
            a=unions.get((f,float(lam)))
            if a is None: invalid.append({'error':'missing_fiber_wavelength','fiber':f,'wavelength_nm':lam}); continue
            all_n=sum(x.bit_count() for x in a['all']); cand_n=sum(x.bit_count() for x in a['candidate'])
            all_den=cand_den=37*16
            per.append({'fiber':f,'wavelength_nm':lam,'all_order_union_count':all_n,'all_order_union_fraction':all_n/all_den,
                        'candidate_schedule_orders':sorted(a['orders']),'candidate_union_count':cand_n,'candidate_union_fraction':cand_n/cand_den})
    cov_rows=0; cov_keys=set(); cov_gaps=0; cov_field_mismatch=0
    with cov.open(encoding='utf-8') as fh:
        for line_no,line in enumerate(fh,1):
            try: r=json.loads(line)
            except Exception as e: invalid.append({'line':line_no,'error':'coverage_json','detail':str(e)}); continue
            cov_rows+=1; key=(int(r['fiber']),float(r['wavelength_nm']))
            if key in cov_keys: invalid.append({'line':line_no,'error':'duplicate_coverage_key','key':key})
            cov_keys.add(key)
            if not r.get('all_sampled_core_na_directions_inside_any_order',False): cov_gaps+=1
            own=unions.get(key)
            if own and int(r.get('accepted_integer_weight_units',-1)) < 0: cov_field_mismatch+=1
    unique_expected=(len(seen)==len(expected) and seen==expected)
    all_min=min((x['all_order_union_fraction'] for x in per),default=0.0)
    cand_min=min((x['candidate_union_fraction'] for x in per),default=0.0)
    out={
      'status':'COMPLETED_SCAN_INDEPENDENT_FILE_AND_MASK_AUDIT',
      'scope':'v57 finite 2nm × 75 orders × 5 fibers × 37 core nodes × 16 direction cells; geometry only',
      'input_files':{'checkpoint_sha256':sha(ROOT/'checkpoint.json'),'order_samples_sha256':raw_sha,'coverage_sha256':cov_sha,
                     'all_order_summary_sha256':sha(ROOT/'all_order_summary.json'),'summary_sha256':sha(ROOT/'summary.json')},
      'bound_hash_checks':{'checkpoint_stage_complete':cp.get('stage')=='complete','checkpoint_counts_match':cp.get('completed_order_samples')==cp.get('total_order_samples')==75375,
        'raw_hash_matches_checkpoint':raw_sha==cp.get('order_samples_sha256'),'raw_hash_matches_summary':raw_sha==sm.get('order_samples_sha256')==asm.get('per_order_results_sha256'),
        'coverage_hash_matches_checkpoint':cov_sha==cp.get('coverage_sha256'),'coverage_hash_matches_summaries':cov_sha==sm.get('coverage_sha256')==asm.get('coverage_sha256'),
        'summary_hash_matches_checkpoint':sha(ROOT/'summary.json')==cp.get('summary_sha256')},
      'row_key_audit':{'rows':rows,'unique_keys':len(seen),'expected_keys':len(expected),'exact_expected_key_set':unique_expected,'missing_keys':len(expected-seen),'unexpected_or_duplicate_errors':sum(1 for e in invalid if e.get('error') in ('unexpected_key','duplicate_key'))},
      'node_mask_audit':{'compressed_ray_trials':ray_count,'expected_ray_trials':75375*37*16,'invalid_records':len(invalid),'first_loss_direction_counts':dict(loss)},
      'coverage_output_audit':{'rows':cov_rows,'unique_fiber_wavelength_keys':len(cov_keys),'expected_keys':1005,'reported_any_order_gap_cells':cov_gaps},
      'independent_union_recalculation':{'fiber_wavelength_cells':len(per),'all_order_min_fraction':all_min,'all_order_gap_cells':sum(x['all_order_union_count']<592 for x in per),
         'candidate_schedule_min_fraction':cand_min,'candidate_schedule_gap_cells':sum(x['candidate_union_count']<592 for x in per),
         'candidate_schedule_zero_fraction_cells':sum(x['candidate_union_count']==0 for x in per),
         'worst_candidate_cells':sorted(per,key=lambda x:(x['candidate_union_fraction'],x['fiber'],x['wavelength_nm']))[:25]},
      'invalid_examples':invalid[:25],
      'known_field_exclusions':['Do not use legacy min_edge_margin_px / minimum_edge_margin_px fields; prior audit confirmed a unit-conversion defect. This audit uses bitmasks only and does not claim margin convergence.',
       'BODIES={} so no holders/housing solids; diffraction efficiencies and optical PSF/FWHM are not modeled.',
       'Finite-grid any-order union and candidate-schedule geometric union do not establish continuous wavelength/NA acceptance or taskbook P4 A/B.']}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(OUT),'rows':rows,'unique':len(seen),'exact_keys':unique_expected,'invalid_records':len(invalid),'all_order_min':all_min,'all_order_gaps':out['independent_union_recalculation']['all_order_gap_cells'],'candidate_min':cand_min,'candidate_gap_cells':out['independent_union_recalculation']['candidate_schedule_gap_cells'],'raw_sha256':raw_sha,'coverage_sha256':cov_sha,'result_sha256':sha(OUT)},ensure_ascii=False))
if __name__=='__main__': main()
