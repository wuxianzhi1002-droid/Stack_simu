"""V1 readback plus actually completed independent composite reproduction."""
import argparse,json,sys
from pathlib import Path
import numpy as np
import audit_delivery as initial

def main(results,out):
    rc=initial.main(results,out)
    report=initial.load(out/'delivery_audit.json');repro=results/'reproduction_01'
    state=initial.load(repro/'split/split_report.json');science=initial.load(repro/'cavity/smoke_report.json')
    if not state.get('exports_pass') or not science.get('finite_positive_pass'):raise ValueError('Independent composite reproduction not complete')
    rows=[]
    for w in (200,400,600):
        for pol in ('x','y'):
            file=repro/f'cavity/{w}nm_{pol}.npz'
            with np.load(file,allow_pickle=False) as data:
                finite=all(np.isfinite(data[k]).all() for k in data.files)
                row={'wave':w,'pol':pol,'file':str(file),'sha256':initial.sha(file),'all_arrays_finite':bool(finite)}
                if pol=='x':
                    with np.load(results/f'cavity_single_stop_04/{w}nm_x.npz',allow_pickle=False) as old:
                        row['ratio_max_abs_vs_independent_reference']=float(np.max(abs(old['ratio']-data['ratio'])))
                        row['RF_array_exact_vs_independent_reference']=bool(np.array_equal(old['rf_field'],data['rf_field']))
                rows.append(row)
    report['independent_composite_reproduction']={'rows':rows,'all_arrays_finite':all(r['all_arrays_finite'] for r in rows),
        'x_mode_ratio_max_abs':max(r.get('ratio_max_abs_vs_independent_reference',0.) for r in rows),
        'x_RF_arrays_all_exact':all(r.get('RF_array_exact_vs_independent_reference',True) for r in rows),
        'six_mode_actual_exports':len(state['cases']),'three_wave_only':True}
    report['source_freeze']=str(results/'source_freeze_04/source_environment_manifest.json')
    report['pending'][0]='User choice pending: explicitly labeled Al / Gaussian-source / ideal-receiver engineering approximation versus actual input data'
    (out/'delivery_audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report['independent_composite_reproduction'],indent=2))
    return rc if report['independent_composite_reproduction']['all_arrays_finite'] and report['independent_composite_reproduction']['x_mode_ratio_max_abs']<1e-12 else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.results,a.output))
