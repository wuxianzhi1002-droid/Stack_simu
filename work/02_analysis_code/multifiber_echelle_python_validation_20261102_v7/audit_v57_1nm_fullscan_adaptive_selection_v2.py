#!/usr/bin/env python3
"""Audit completed v57 1 nm finite-grid geometry scan and select adaptive optical follow-ups.

This tool does not run ray tracing or claim optical acceptance. It binds the final JSONL
prefix to its checkpoint, verifies task keys against the frozen manifest, reconstructs
assigned/expanded per-ray unions, and emits candidate points for later p601/p801 work.
"""
from __future__ import annotations
import argparse, hashlib, json, math
from collections import Counter, defaultdict
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest().upper()


def key(row):
    return (int(row['fiber']), float(row['wavelength_nm']), int(row['order']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scan-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    scan = Path(a.scan_dir); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cp_path = scan / 'checkpoint.json'; rows_path = scan / 'order_samples.jsonl'
    cov_path = scan / 'coverage_by_fiber_wavelength.jsonl'; man_path = scan / 'task_manifest.json'
    cp = json.loads(cp_path.read_text(encoding='utf-8'))
    manifest = json.loads(man_path.read_text(encoding='utf-8'))
    if cp.get('stage') != 'complete' or cp.get('completed') != cp.get('total'):
        raise SystemExit('scan checkpoint is not complete')
    expected_n = int(cp['completed'])
    if expected_n != len(manifest['expanded_tasks']):
        raise SystemExit('checkpoint total differs from manifest expanded task count')
    input_hashes = {p.name: sha256(p) for p in (cp_path, man_path, rows_path, cov_path)}
    if input_hashes[rows_path.name] != cp['rows_sha256'].upper():
        raise SystemExit('full JSONL SHA differs from final checkpoint')
    if input_hashes[cov_path.name] != cp['coverage_sha256'].upper():
        raise SystemExit('coverage SHA differs from final checkpoint')
    summary_path = scan / 'summary.json'
    if sha256(summary_path) != cp['summary_sha256'].upper():
        raise SystemExit('summary SHA differs from final checkpoint')

    expected = {key(x) for x in manifest['expanded_tasks']}
    assigned = {key(x) for x in manifest['assigned_tasks']}
    if len(expected) != expected_n or len(assigned) != len(manifest['assigned_tasks']):
        raise SystemExit('manifest contains duplicate keys')
    seen = set(); malformed = 0; duplicates = 0
    pairs = defaultdict(lambda: {'orders': {}, 'assigned_orders': set(), 'roles': {}, 'masks_assigned': {}, 'masks_expanded': {}, 'weights': {}, 'min_margin_all': None, 'min_margin_assigned_accepted': None, 'states': Counter(), 'ray_count': 0})
    node_count_errors = 0; direction_errors = 0; unclassified = Counter(); all_states = Counter()
    with rows_path.open('r', encoding='utf-8') as f:
        for line_no, line in enumerate(f, 1):
            try:
                row = json.loads(line); k = key(row)
                if k in seen: duplicates += 1
                seen.add(k)
                if len(row['nodes']) != 37: node_count_errors += 1
                pair = (k[0], k[1]); rec = pairs[pair]
                roles = row.get('roles', [])
                rec['orders'][k[2]] = roles
                rec['roles'][k[2]] = roles
                row_assigned = k in assigned
                if row_assigned: rec['assigned_orders'].add(k[2])
                for nd in row['nodes']:
                    nid = int(nd['node']); mask = int(nd['accepted_mask_hex'], 16)
                    rec['weights'][nid] = float(nd['area_weight'])
                    if nd['n_directions'] != 16 or mask.bit_count() != int(nd['accepted_directions']):
                        direction_errors += 1
                    rec['masks_expanded'][nid] = rec['masks_expanded'].get(nid, 0) | mask
                    if row_assigned:
                        rec['masks_assigned'][nid] = rec['masks_assigned'].get(nid, 0) | mask
                    for rr in nd['ray_results']:
                        st = rr.get('state', 'missing_state'); rec['states'][st] += 1; all_states[st] += 1; rec['ray_count'] += 1
                        if st not in ('in_array','outside_array','aperture_clip','parallel_detector','behind_detector','exception'):
                            unclassified[st] += 1
                        mm = rr.get('array_edge_margin_mm')
                        if mm is not None:
                            value=float(mm)
                            if rec['min_margin_all'] is None or value < rec['min_margin_all']: rec['min_margin_all']=value
                            if row_assigned and st == 'in_array' and (rec['min_margin_assigned_accepted'] is None or value < rec['min_margin_assigned_accepted']): rec['min_margin_assigned_accepted']=value
            except Exception:
                malformed += 1
    missing = expected - seen; unexpected = seen - expected
    if len(seen) != expected_n or missing or unexpected or malformed or duplicates:
        raise SystemExit(f'task-key audit failed: seen={len(seen)} missing={len(missing)} unexpected={len(unexpected)} malformed={malformed} duplicate={duplicates}')
    if node_count_errors or direction_errors:
        raise SystemExit(f'node/direction audit failed: node_count_errors={node_count_errors}, direction_errors={direction_errors}')

    # Reconstruct per-pair coverage from raw masks, with each direction weighted 1/16
    # and each source node by its explicitly recorded area weight.
    pair_rows=[]; per_fiber=defaultdict(list)
    for (fiber, lam), rec in sorted(pairs.items()):
        n_assigned = sum(m.bit_count() for m in rec['masks_assigned'].values())
        n_expanded = sum(m.bit_count() for m in rec['masks_expanded'].values())
        w_assigned = sum(rec['weights'][nid] * m.bit_count()/16 for nid,m in rec['masks_assigned'].items())
        w_expanded = sum(rec['weights'][nid] * m.bit_count()/16 for nid,m in rec['masks_expanded'].items())
        union_by_node = [m.bit_count() for m in rec['masks_assigned'].values()]
        min_node_count = min(union_by_node) if union_by_node else 0
        min_margin = rec['min_margin_assigned_accepted']
        row={'fiber':fiber,'wavelength_nm':lam,'assigned_orders':sorted(rec['assigned_orders']),
             'tested_orders':sorted(rec['orders']),'raw_assigned_accepted':n_assigned,'raw_expanded_accepted':n_expanded,
             'weighted_assigned_union_fraction':w_assigned,'weighted_expanded_union_fraction':w_expanded,
             'minimum_source_node_assigned_directions':min_node_count,
             'minimum_assigned_accepted_edge_margin_mm':min_margin,
             'minimum_assigned_accepted_edge_margin_px':min_margin/0.009 if min_margin is not None else None,
             'ray_states':dict(rec['states'])}
        pair_rows.append(row); per_fiber[fiber].append(row)
    # Coverage output is validated structurally against raw row-derived union counts.
    cov=[]
    with cov_path.open('r',encoding='utf-8') as f:
        for line in f:
            cov.append(json.loads(line))
    cov_map={(int(x['fiber']),float(x['wavelength_nm'])):x for x in cov}
    cov_pair_mismatches=[]
    for row in pair_rows:
        c=cov_map.get((row['fiber'],row['wavelength_nm']))
        if c is None or int(c['raw_assigned_accepted_over_592']) != row['raw_assigned_accepted'] or int(c['raw_expanded_union_accepted_over_592']) != row['raw_expanded_accepted']:
            cov_pair_mismatches.append([row['fiber'],row['wavelength_nm']])
    if len(cov_map) != len(pair_rows): cov_pair_mismatches.append(['pair_count',len(cov_map),len(pair_rows)])

    # Adaptive candidate selection for later optical calculations: endpoints, every
    # assigned-order schedule transition with its ±1 nm neighbors, incomplete assigned
    # reception, five lowest-margin points/fiber, and abrupt neighboring change points.
    selected={}; transition_points={}; per_fiber_summary={}
    for fiber, seq in per_fiber.items():
        seq.sort(key=lambda r:r['wavelength_nm']); by_lam={r['wavelength_nm']:r for r in seq}
        lambdas=[r['wavelength_nm'] for r in seq]
        sel=set(); transitions=[]
        if seq: sel.update([lambdas[0],lambdas[-1]])
        for idx in range(1,len(seq)):
            if seq[idx]['assigned_orders'] != seq[idx-1]['assigned_orders']:
                center=seq[idx]['wavelength_nm']; transitions.append({'left_nm':seq[idx-1]['wavelength_nm'],'right_nm':center,'orders_left':seq[idx-1]['assigned_orders'],'orders_right':seq[idx]['assigned_orders']})
                sel.update(x for x in (center-1,center,center+1) if x in by_lam)
        for r in seq:
            if r['raw_assigned_accepted'] < 592 or r['minimum_source_node_assigned_directions'] < 16:
                sel.add(r['wavelength_nm'])
        finite_margin=[r for r in seq if r['minimum_assigned_accepted_edge_margin_px'] is not None]
        for r in sorted(finite_margin,key=lambda r:r['minimum_assigned_accepted_edge_margin_px'])[:8]: sel.add(r['wavelength_nm'])
        # Large discrete coverage changes: keep both sides and an extra neighboring point.
        jumps=[]
        for i in range(1,len(seq)):
            d=abs(seq[i]['weighted_assigned_union_fraction']-seq[i-1]['weighted_assigned_union_fraction'])
            if d >= 0.05:
                jumps.append({'left_nm':seq[i-1]['wavelength_nm'],'right_nm':seq[i]['wavelength_nm'],'delta':d})
                sel.update(x for x in (seq[i-1]['wavelength_nm']-1,seq[i-1]['wavelength_nm'],seq[i]['wavelength_nm'],seq[i]['wavelength_nm']+1) if x in by_lam)
        selected[fiber]=[by_lam[x] for x in sorted(sel)]
        transition_points[fiber]=transitions
        per_fiber_summary[fiber]={'n_pairs':len(seq),'n_transitions':len(transitions),'n_coverage_jumps_ge_0p05':len(jumps),'coverage_jumps':jumps,
          'min_assigned_raw_fraction':min(r['raw_assigned_accepted']/592 for r in seq),
          'min_assigned_weighted_fraction':min(r['weighted_assigned_union_fraction'] for r in seq),
          'min_assigned_accepted_margin_px':min((r['minimum_assigned_accepted_edge_margin_px'] for r in finite_margin),default=None),
          'min_margin_point':min(finite_margin,key=lambda r:r['minimum_assigned_accepted_edge_margin_px']) if finite_margin else None,
          'selected_point_count':len(selected[fiber])}

    plan=[]
    for f, recs in selected.items():
        for r in recs:
            # The PSF calculation should follow assigned work orders only. Adjacent orders
            # are separate sensitivity tasks, never silently blended as a physical signal.
            plan.append({'fiber':f,'wavelength_nm':r['wavelength_nm'],'assigned_orders':r['assigned_orders'],
                         'selection_reason':('band_edge' if r['wavelength_nm'] in (200.0,600.0) else 'handoff_or_margin_or_coverage_change'),
                         'assigned_weighted_geometry_fraction':r['weighted_assigned_union_fraction'],
                         'assigned_raw_acceptance':r['raw_assigned_accepted'],'minimum_node_direction_count':r['minimum_source_node_assigned_directions'],
                         'minimum_assigned_accepted_margin_px':r['minimum_assigned_accepted_edge_margin_px']})
    result={'status':'audit_pass_integrity_and_keys; geometry-only candidate list for later optical work',
      'scan_checkpoint':{'stage':cp['stage'],'completed':cp['completed'],'total':cp['total'],'ray_traces':cp['completed_rays'],'rows_sha256':cp['rows_sha256'],'coverage_sha256':cp['coverage_sha256'],'summary_sha256':cp['summary_sha256']},
      'input_hashes':input_hashes,'manifest_key_audit':{'expected':len(expected),'seen_unique':len(seen),'missing':len(missing),'unexpected':len(unexpected),'duplicates':duplicates,'malformed':malformed,'node_count_errors':node_count_errors,'direction_count_or_mask_errors':direction_errors},
      'coverage_reconciliation':{'pairs':len(pair_rows),'coverage_pairs':len(cov_map),'raw_union_mismatches':len(cov_pair_mismatches),'mismatch_examples':cov_pair_mismatches[:20]},
      'state_counts_total':dict(all_states),
      'unclassified_state_counts':dict(unclassified),'per_fiber_summary':per_fiber_summary,
      'schedule_transitions_by_fiber':transition_points,'adaptive_points':plan,
      'limits':'37 source nodes and 16 finite direction samples at 1 nm task grid; only candidate assigned orders and adjacent-order sensitivity. No continuous wavelength/NA bound, mechanical bodies, diffraction efficiencies, PSF/LSF, or FWHM validation. Adjacent-order sensitivity is not physical order efficiency or blend.'}
    out_path=out/'result.json'; out_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    plan_path=out/'gpu_adaptive_plan.json'; plan_path.write_text(json.dumps({'source_result_sha256':sha256(out_path),'points':plan,'selection_policy':'band endpoints; all assigned-order set transitions with ±1nm neighbors; any incomplete assigned union; eight lowest accepted detector-margin points per fiber; neighboring points around ≥0.05 weighted-coverage jumps. Preserve assigned branch and compute adjacent orders only as separate sensitivity cases.','p601_p801_guidance':'Start p601 at every selected calibration candidate using the frozen branch operator; compare common pixels/edge energy to existing matched anchor. Escalate only points whose perimeter/ROI leakage or profile/EE width changes fail established convergence gates to p801, then higher if still not converged. Keep source nodes and pupil quadrature controlled separately; this geometry scan does not choose FWHM or prove acceptance.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':str(out_path),'result_sha256':sha256(out_path),'plan':str(plan_path),'plan_sha256':sha256(plan_path),'pairs':len(pair_rows),'selected':len(plan),'coverage_mismatches':len(cov_pair_mismatches),'per_fiber_summary':per_fiber_summary},ensure_ascii=False))
if __name__=='__main__': main()
