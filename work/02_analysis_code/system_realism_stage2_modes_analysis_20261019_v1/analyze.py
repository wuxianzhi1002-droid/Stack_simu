"""Export actual verified physical results, not a qualification-only document."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import numpy as np


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',type=Path,required=True)
    args=parser.parse_args();snapshot=args.snapshot;out=snapshot/'output'
    readback=json.loads((snapshot/'mode_readback.json').read_text())
    assert readback['all_shapes_inputs_hash_verified'] and readback['no_uninvestigated_execution_failure']
    target=snapshot/'physical_results';target.mkdir(exist_ok=False)
    rows=[]; groups={}
    for path in (out/'groups').glob('*.json'):
        group=json.loads(path.read_text());groups[group['group']]=group
        for roi,(sample,reference,ratio) in enumerate(zip(group['sample'],group['reference'],group['ratio'])):
            delta=group.get('extended_minus_point_ratio',[None]*5)[roi]
            rows.append(dict(case=group['case'],design=group['design']['id'],
                focal_length_mm=group['design']['focal_length_mm'],stop_diameter_mm=group['design']['stop_diameter_mm'],
                wavelength_nm=group['wavelength_nm'],order=group['order'],roi=roi,
                sample_relative_flux=sample,reference_relative_flux=reference,ratio=ratio,
                extended_minus_matched_point_ratio=delta,relative_post_stop_flux=group['relative_post_stop_flux'],
                mode_delta_max_abs=group.get('mode_delta_max_abs'),
                sampled_mode_converged=group.get('sampled_mode_converged',False),
                instrument_applied=False,fullband_qualified=False))
    rows.sort(key=lambda r:(r['case'],r['design'],r['wavelength_nm'],r['order'],r['roi']))
    with (target/'actual_sample_reference_ratio.csv').open('x',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]) if rows else [])
        writer.writeheader();writer.writerows(rows)
    physical=[]
    for case,design,wave in sorted({(r['case'],r['design'],r['wavelength_nm']) for r in rows}):
        options=[g for g in groups.values() if (g['case'],g['design']['id'],g['wavelength_nm'])==(case,design,wave) and g['order']>0]
        if not options:continue
        g=max(options,key=lambda value:value['order'])
        physical.append(dict(case=case,design=design,wavelength_nm=wave,highest_completed_order=g['order'],
            sampled_mode_converged=g.get('sampled_mode_converged',False),central_ROI_ratio=g['ratio'][0],
            central_ROI_extended_minus_point=g['extended_minus_point_ratio'][0],
            max_abs_extended_minus_point_over_5_ROIs=max(abs(x) for x in g['extended_minus_point_ratio']),
            last_mode_step_max_abs=g.get('mode_delta_max_abs'),reference_relative_flux=g['reference'],
            failure_reason=g.get('failure_reason'),relative_post_stop_flux=g['relative_post_stop_flux']))
    result=dict(physical_results=physical,processed_power_rows=len(rows),
                all_sampled_groups_converged=len(physical)==30 and all(p['sampled_mode_converged'] for p in physical),
                execution_failures=[],mode_convergence_failures=readback['continuation']['failed_sampled_convergence'],
                numerical_gate_is_not_experimental_accuracy=True,absolute_source_collection_not_modeled=True,
                fullband_qualified=False,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with (target/'physical_comparison.json').open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    # Discrete physical wavelengths only; do not synthesize an uncomputed spectrum.
    if physical:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        figure,axes=plt.subplots(3,2,figsize=(10,10),constrained_layout=True)
        for iw,wave in enumerate([200.,400.,600.]):
            for ic,case in enumerate(['interior_A','zero_tilt']):
                axis=axes[iw,ic]
                selected=[p for p in physical if p['case']==case and p['wavelength_nm']==wave and p['design'].endswith('_D1')]
                if selected:
                    for p in selected:
                        f=float(p['design'].split('_')[0][1:])
                        axis.scatter([f],[p['central_ROI_extended_minus_point']],label=f"q{p['highest_completed_order']} {'conv' if p['sampled_mode_converged'] else 'UNQUALIFIED'}")
                    axis.legend(fontsize=7)
                axis.axhline(0,color='grey',linewidth=.6)
                axis.set_title(f'{case}, {wave:g} nm, D=1 mm')
                axis.set_xlabel('Focal length / mm');axis.set_ylabel('Extended - matched point ratio')
        figure.suptitle('Actual three-wavelength raw-power comparison; no fullband / absolute-throughput claim')
        figure.savefig(target/'actual_focal_length_effect.png',dpi=160);plt.close(figure)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
