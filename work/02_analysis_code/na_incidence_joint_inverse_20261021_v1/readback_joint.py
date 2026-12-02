"""Post-hoc truth scoring locally, never accessible to the cloud inverse."""
import csv
import json
from pathlib import Path
import tarfile
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/'work/04_results_and_datasets'/HERE.name
truth = json.loads((HERE.parent/'na_incidence_validation_20261021_v2/generator_truth.json').read_text())
expected = np.array([truth['gap_um'], *truth['films_nm']])
unpacked = OUT/'unpacked'; unpacked.mkdir(exist_ok=False)
with tarfile.open(OUT/'results.tar.gz') as tar:
    for member in tar.getmembers():
        target = (unpacked/member.name).resolve()
        assert target.is_relative_to(unpacked.resolve()) and not member.issym() and not member.islnk()
    tar.extractall(unpacked, filter='data')
q = json.loads((unpacked/'output/qualification.json').read_text()); assert q['passed']
rows = []
for p in sorted((unpacked/'output').glob('fit_*.json')):
    data = json.loads(p.read_text())
    fitted = np.asarray(data['best']['parameters'])
    error = fitted-expected
    row = dict(na=data['na'], chief_deg=data['chief_deg'], model=data['model'],
        gap_error_nm=float(error[0]*1000), hsq_error_nm=float(error[1]), pss_error_nm=float(error[2]),
        soc_error_nm=float(error[3]), tio2_error_nm=float(error[4]), rms=data['best']['rms'],
        local_success=data['best']['local_success'], global_success=data['global_success'],
        global_seconds=data['global_seconds'], local_seconds=data['local_seconds'])
    rows.append(row)
for p in (unpacked/'output').glob('residual_*.npz'):
    with np.load(p, allow_pickle=False) as a:
        assert a['observed'].shape == (20001,) and a['predicted'].shape == (20001,)
        assert np.all(np.isfinite(a['predicted']))
        np.testing.assert_array_equal(a['wavelength_nm'], 200+np.arange(20001)*.02)
with (OUT/'joint_parameter_errors.csv').open('x', newline='', encoding='utf-8') as stream:
    writer = csv.DictWriter(stream, rows[0].keys()); writer.writeheader(); writer.writerows(rows)
report = dict(qualification=q, completed_fits=len(rows), results=rows,
    complete=(unpacked/'output/complete.json').exists(), runtime_exit=(unpacked/'run.exit').read_text().strip(),
    scope='uniform parallel sample; known chief/NA; unknown gap and four films; no noise; no uniqueness certification')
with (OUT/'local_verification.json').open('x', encoding='utf-8') as stream:
    json.dump(report, stream, indent=2, allow_nan=False)
print(json.dumps(report, indent=2))
