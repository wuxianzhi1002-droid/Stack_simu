"""Compare independently regenerated control data, not ZIP/metadata timestamps."""
from pathlib import Path
import argparse, hashlib, json, sys
import numpy as np
from zbf_reader import read_zbf


def main(first, second, output):
    first=first.resolve();second=second.resolve();output=output.resolve()
    if output.exists(): raise FileExistsError(output)
    reports=[json.loads((p/'run_report.json').read_text(encoding='utf-8')) for p in (first,second)]
    rows=[]
    for case in reports[0]['cases']:
        case2=next(c for c in reports[1]['cases'] if c['id']==case['id'])
        for i,one in enumerate(case['files']):
            two=case2['files'][i]
            a=read_zbf(one['local']);b=read_zbf(two['local'])
            exact=all(np.array_equal(a[k],b[k]) for k in ('Ex','Ey','x_m','y_m'))
            rows.append(dict(case=case['id'],surface_file_index=i,
                             binary_sha256_exact=one['sha256']==two['sha256'],arrays_exact=exact,
                             max_complex_difference=max(float(np.max(abs(a[k]-b[k]))) for k in ('Ex','Ey'))))
    report=dict(scope='This synthetic control and exact local environment only; no universal GPU/real-source determinism claim',
                first=str(first),second=str(second),files=rows,
                all_binary_files_exact=all(r['binary_sha256_exact'] for r in rows),
                all_complex_arrays_exact=all(r['arrays_exact'] for r in rows),
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    output.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('all_binary_files_exact','all_complex_arrays_exact')}))
    return 0 if report['all_complex_arrays_exact'] else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--first',type=Path,required=True);p.add_argument('--second',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.first,a.second,a.output))
