"""Local persisted-result validation and plots; never reruns physical calculations."""
import csv
import hashlib
import json
from pathlib import Path
import tarfile
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name


def main():
    unpacked = OUT/'unpacked'
    if not unpacked.exists():
        unpacked.mkdir()
        with tarfile.open(OUT/'results.tar.gz') as tar:
            for member in tar.getmembers():
                target = (unpacked/member.name).resolve()
                if not target.is_relative_to(unpacked.resolve()) or member.issym() or member.islnk():
                    raise ValueError('Unsafe archive member')
            tar.extractall(unpacked, filter='data')
    directory = unpacked/'output'
    smoke = json.loads((directory/'smoke.json').read_text())
    assert smoke['passed']
    axis = 200+np.arange(20001)*.02
    checked = []
    for path in directory.glob('na*.npz'):
        with np.load(path, allow_pickle=False) as data:
            assert data['ratio'].shape == axis.shape and np.all(np.isfinite(data['ratio']))
            np.testing.assert_array_equal(data['wavelength_nm'], axis)
            checked.append(path.name)
    fits = [json.loads(p.read_text()) for p in sorted(directory.glob('fit_*.json'))]
    if fits:
        with (OUT/'gap_bias.csv').open('x', newline='', encoding='utf-8') as stream:
            keys = ['na', 'chief_deg', 'model', 'gap_um', 'gap_error_nm', 'residual_rms',
                'residual_max', 'de_success', 'local_success', 'global_seconds', 'local_seconds']
            writer = csv.DictWriter(stream, keys, extrasaction='ignore'); writer.writeheader(); writer.writerows(fits)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    rows = list(csv.DictReader((directory/'forward.csv').open()))
    for chief in sorted({float(r['chief_deg']) for r in rows}):
        subset = [r for r in rows if float(r['chief_deg']) == chief]
        axes[0].plot([float(r['na']) for r in subset], [float(r['max_vs_zero']) for r in subset],
            marker='o', label=f'chief {chief:g} deg')
    axes[0].set(xlabel='Illumination NA (air, hard cone)', ylabel='Max absolute ratio difference vs NA=0, chief=0')
    axes[0].legend(fontsize=8)
    for mode in ['single_angle', 'matched']:
        subset = [r for r in fits if r['model'] == mode and r['chief_deg'] == .1]
        axes[1].plot([r['na'] for r in subset], [r['gap_error_nm'] for r in subset], marker='o', label=mode)
    axes[1].set(xlabel='Illumination NA', ylabel='Known-film gap error (nm), chief=0.1 deg')
    axes[1].legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT/'NA_angle_results.png', dpi=180)
    report = dict(spectrum_files_checked=len(checked), fits_checked=len(fits), smoke=smoke,
        archive_sha256=hashlib.sha256((OUT/'results.tar.gz').read_bytes()).hexdigest(),
        runtime_exit=(unpacked/'run.exit').read_text().strip(),
        complete=(directory/'complete.json').exists(), scope='uniform parallel sample; ideal collection; known-film gap only')
    with (OUT/'local_verification.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
