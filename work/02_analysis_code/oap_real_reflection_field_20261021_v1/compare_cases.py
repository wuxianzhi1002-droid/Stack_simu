"""Explicit cross-run native sampling/window sensitivity; unchanged full-field gate."""
import argparse,json
from pathlib import Path
from common import OUT,save
from native_fields import read_zbf
from verify_fields import compare

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--coarse',type=Path,required=True)
    p.add_argument('--fine',type=Path,required=True);p.add_argument('--name',required=True)
    args=p.parse_args();output=OUT/args.name;output.mkdir(exist_ok=False)
    a=json.loads((args.coarse/'complete.json').read_text(encoding='utf-8'))
    b=json.loads((args.fine/'complete.json').read_text(encoding='utf-8'))
    for key in ('wavelength_nm','polarization'):assert a[key]==b[key]
    assert a['changes']==b['changes'],'Geometry/alignment differs'
    rows={}
    for filename in ('after_oap.zbf','physical_stop_input.zbf','at_rf.zbf'):
        rows[filename]=compare(read_zbf(args.coarse/filename),read_zbf(args.fine/filename))
    result={'coarse':str(args.coarse),'fine':str(args.fine),'comparisons':rows,
            'full_field_sampling_gate':all(r['complex_relative_L2_after_global_piston']<1e-3 and r['total_power_relative_change']<1e-3 for r in rows.values()),
            'criterion_unchanged':'Full common-support complex L2 and power delta <1e-3; no ROI exclusion or changed threshold',
            'window_comparison_limited_to_common_support':True}
    save(output/'comparison.json',result);print(json.dumps(result,indent=2),flush=True)
