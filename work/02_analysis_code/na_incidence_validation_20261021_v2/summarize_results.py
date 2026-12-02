"""Post-process immutable spectra; quantify the four-control interaction, no physics rerun."""
import csv
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/'work/04_results_and_datasets'/HERE.name
DATA = OUT/'unpacked/output'


def read(na, chief):
    with np.load(DATA/f'na{na:g}_chief{chief:g}.npz', allow_pickle=False) as values:
        return values['ratio'].copy()


base = read(0, 0)
rows = []
for na in [.001, .002, .003, .005, .01, .02, .05, .1]:
    for chief in [.01, .05, .1]:
        broad = read(na, 0)
        tilt = read(0, chief)
        both = read(na, chief)
        interaction = both-broad-tilt+base
        rows.append(dict(na=na, chief_deg=chief,
            only_na_max=float(np.max(abs(broad-base))),
            only_chief_max=float(np.max(abs(tilt-base))),
            combined_max=float(np.max(abs(both-base))),
            nonadditive_coupling_max=float(np.max(abs(interaction))),
            nonadditive_coupling_rms=float(np.sqrt(np.mean(interaction**2)))))
with (OUT/'four_control_coupling.csv').open('x', newline='', encoding='utf-8') as stream:
    writer = csv.DictWriter(stream, rows[0].keys()); writer.writeheader(); writer.writerows(rows)
forward = list(csv.DictReader((DATA/'forward.csv').open()))
fits = [json.loads(p.read_text()) for p in sorted(DATA.glob('fit_*.json'))]
summary = dict(forward_cases=len(forward), converged_cases=sum(r['converged']=='True' for r in forward),
    max_angular_error=max(float(r['convergence_max']) for r in forward),
    known_film_fits=len(fits), all_local_success=all(r['local_success'] for r in fits),
    fit_results=fits, four_controls=[r for r in rows if r['chief_deg']==.1],
    complete=(DATA/'complete.json').exists(),
    limits=['uniform parallel sample', 'ideal all-angle collection', 'no noise',
        'known films and chief angle; only gap fitted', 'not experimental accuracy or NA acceptance certification'])
with (OUT/'numerical_summary.json').open('x', encoding='utf-8') as stream:
    json.dump(summary, stream, indent=2, allow_nan=False)
print(json.dumps(summary, indent=2))
