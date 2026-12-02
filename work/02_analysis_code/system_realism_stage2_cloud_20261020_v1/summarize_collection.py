"""Export already-verified physical group arrays; no new model or GPU calls."""
from pathlib import Path
from collections import Counter
import argparse
import csv
import hashlib
import json
import os


def main(path):
    ordinary=Path(path).resolve()
    snapshot=Path('\\\\?\\'+str(ordinary)) if os.name=='nt' else ordinary
    read=lambda name:json.loads((snapshot/name).read_text(encoding='utf-8'))
    migration=read('migration_readback.json');arrays=read('mode_readback.json')
    assert migration['passed'] and arrays['all_shapes_inputs_hash_verified']
    assert arrays['no_uninvestigated_execution_failure']
    run=migration['job_id'];assert read(f'output/cloud_finished_{run}.json')['passed']
    groups=[json.loads(p.read_text()) for p in sorted((snapshot/'output/groups').glob('*.json'))]
    assert len(groups)==migration['completed_groups']
    assert arrays['mode_cache_entries']==migration['mode_cache_entries']
    target=snapshot/'physical_summary';target.mkdir()
    rows=[]
    for group in groups:
        for roi in range(5):
            rows.append(dict(group=group['group'],case=group['case'],design=group['design']['id'],
                wavelength_nm=group['wavelength_nm'],order=group['order'],roi=roi,
                sample_relative_flux=group['sample'][roi],reference_relative_flux=group['reference'][roi],
                ratio=group['ratio'][roi],extended_minus_matched_point_ratio=group.get('extended_minus_point_ratio',[None]*5)[roi],
                sampled_mode_converged=group.get('sampled_mode_converged'),instrument_applied=group['instrument_applied']))
    with (target/'actual_sample_reference_ratio.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    q9=[{key:g[key] for key in ['group','ratio','extended_minus_point_ratio','mode_delta_max_abs','sampled_mode_converged']}
        for g in groups if g['order']==9]
    result=dict(run_id=run,completed_groups=len(groups),total_groups=150,remaining_groups=150-len(groups),
        exact_cache_entries=migration['mode_cache_entries'],groups_by_order=dict(Counter(g['order'] for g in groups)),
        q9_groups=q9,failed_sampled_convergence=migration['continuation']['failed_sampled_convergence'],
        csv_rows=len(rows),all_shapes_inputs_hash_verified=True,fullband_qualified=False,production_release=False,
        scope='three physical wavelengths, nominal materials, ideal RF design; not experimental accuracy',
        original_migration_readback_sha256=hashlib.sha256((snapshot/'migration_readback.json').read_bytes()).hexdigest(),
        export_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with (target/'summary.json').open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    print(json.dumps(result,indent=2));print(ordinary/'physical_summary')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',required=True)
    main(parser.parse_args().snapshot)
