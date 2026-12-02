"""Local saved-array audit, tables and paper-style plots; no optical FFT/model."""
from pathlib import Path
import csv
import hashlib
import json
import shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT/'work/04_results_and_datasets'/HERE.name
DATA = OUT/'collection_01/output'
DEST = OUT/'readback_01'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    DEST.mkdir(exist_ok=False)
    summary = json.loads((DATA/'summary.json').read_text())
    assert summary['completed'] and (OUT/'collection_01/exit_code.txt').read_text().strip() == '0'
    controls = json.loads((DATA/'controls.json').read_text())
    assert controls['pass']
    extra = json.loads((OUT/'additional_checks.json').read_text())
    assert extra['pass_controls']
    records = summary['results']
    assert len(records) == 15
    by = {(r['wavelength_nm'], r['order'], r['padding']): r for r in records}
    inputs = json.loads((OUT/'input_manifest.json').read_text(encoding='utf-8'))
    identity = []
    for row in inputs:
        assert sha(row['local']) == row['sha256']
        identity.append(dict(path=row['local'], sha256=row['sha256'], bytes=row['bytes']))
    arrays = []
    for p in sorted(DATA.glob('*.npz')):
        with np.load(p) as f:
            for key in f.files:
                assert np.isfinite(f[key]).all(), (p, key)
                if key == 'flux':
                    assert f[key].ndim == 3 and f[key].shape[0] == 2
                arrays.append(dict(file=p.name, key=key, shape=list(f[key].shape), dtype=str(f[key].dtype)))
    rows, convergence = [], []
    for w in (200, 400, 600):
        r = by[w, 5, 2]
        zero, end = r['propagation'][:2]
        zwidth, ewidth = np.array(zero['D4sigma_m']), np.array(end['D4sigma_m'])
        a = r['air']
        g = r['glass']
        row = dict(wavelength_nm=w, glass_index=r['index_glass'],
                   glass_center_x_deg=g['center_x_deg'], air_center_x_deg=a['center_x_deg'],
                   air_center_y_deg=a['center_y_deg'], glass_theta95_half_mrad=g['theta95_half_mrad'],
                   air_theta95_half_mrad=a['theta95_half_mrad'], air_full95_mrad=2*a['theta95_half_mrad'],
                   NA95=a['NA95'], air_rms_x_mrad=a['rms_x_mrad'], air_rms_y_mrad=a['rms_y_mrad'],
                   D4sigma_x_um=zwidth[0]*1e6, D4sigma_y_um=zwidth[1]*1e6,
                   delta_Dx_at100um_nm=(ewidth[0]-zwidth[0])*1e9,
                   delta_Dy_at100um_nm=(ewidth[1]-zwidth[1])*1e9,
                   delta_Dx_at100um_percent=100*(ewidth[0]/zwidth[0]-1),
                   delta_Dy_at100um_percent=100*(ewidth[1]/zwidth[1]-1),
                   RF_power_transmission=r['RF_transmitted_power_fraction'],
                   theta95_center_point_mrad=by[w, 1, 2]['air']['theta95_half_mrad'])
        rows.append(row)
        comparisons = []
        for label, test in [('GH3_to_GH5', by[w, 3, 2]), ('GH5_to_GH7', by[w, 7, 2]),
                            ('padding2_to4', by[w, 5, 4])]:
            reference, other = (test, r) if label == 'GH3_to_GH5' else (r, test)
            item = dict(test=label, air_NA95_relative_change=other['air']['NA95']/reference['air']['NA95']-1,
                        air_rms_x_relative_change=other['air']['rms_x_mrad']/reference['air']['rms_x_mrad']-1,
                        air_rms_y_relative_change=other['air']['rms_y_mrad']/reference['air']['rms_y_mrad']-1,
                        air_center_x_change_deg=other['air']['center_x_deg']-reference['air']['center_x_deg'])
            if other['propagation'] and reference['propagation']:
                for zi, zlabel in ((0, 'RF'), (1, '100um'), (-1, '100mm')):
                    item['D4sigma_relative_change_'+zlabel] = (np.array(other['propagation'][zi]['D4sigma_m'])/
                                                               reference['propagation'][zi]['D4sigma_m']-1).tolist()
            comparisons.append(item)
        convergence.append(dict(wavelength_nm=w, comparisons=comparisons))
    with (DEST/'main_metrics.csv').open('x', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    native = summary['native']
    native_change = {key: native[1]['glass_beam_frame'][key]/native[0]['glass_beam_frame'][key]-1
                     for key in ('NA95', 'rms_x_mrad', 'rms_y_mrad')}
    verification = dict(completed=True, controls=controls, additional_checks=extra,
                        input_identity=identity, arrays=arrays, results=rows, convergence=convergence,
                        native400_1024_to2048_relative_change=native_change,
                        propagation_power_closure_max=max(abs(p['relative_power']-1) for r in records for p in r['propagation']),
                        negative_local_flux_fraction_max=max(p['negative_flux_fraction'] for r in records for p in r['propagation']),
                        original_native_sampling_qualified=False, source_transport_is_proxy=True,
                        actual_apparatus_collimation_certified=False,
                        fullband_or_web_changed=False)
    (DEST/'verification.json').write_text(json.dumps(verification, indent=2), encoding='utf-8')
    plt.rcParams.update({'font.family':'serif', 'font.serif':['Times New Roman'],
                         'mathtext.fontset':'stix', 'font.size':10, 'axes.spines.top':False,
                         'axes.spines.right':False, 'svg.fonttype':'none'})
    colors = ['#2166ac', '#1b7837', '#b2182b']
    fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.0))
    for color, row in zip(colors, rows):
        w = row['wavelength_nm']
        r = by[w, 5, 2]
        arr = np.load(DATA/f'angles_w{w}_GH5_pad2.npz')
        theta = (arr['theta_edges_rad'][:-1]+arr['theta_edges_rad'][1:])*500
        cdf = np.cumsum(arr['air_power'])/np.sum(arr['air_power'])
        selected = (theta > .02)&(theta < 30.)
        ax[0, 0].semilogx(theta[selected], cdf[selected], color=color, label=f'{w} nm')
        ax[0, 0].axvline(row['air_theta95_half_mrad'], color=color, lw=.7, alpha=.4)
        vals = [by[w, order, 2]['air']['NA95']*1000 for order in (1, 3, 5, 7)]
        ax[0, 1].plot([1, 3, 5, 7], vals, '-o', color=color, ms=4, label=f'{w} nm')
        ax[0, 1].plot(5, by[w, 5, 4]['air']['NA95']*1000, marker='s', mfc='white', mec=color, ls='none', ms=7)
        z = np.array([v['z_m'] for v in r['propagation']])*1000
        widths = np.array([v['D4sigma_m'] for v in r['propagation']])
        for j, ls in ((0, '-'), (1, '--')):
            ax[1, 0].plot(z, 100*(widths[:, j]/widths[0, j]-1), color=color, ls=ls,
                          label=f'{w} nm, '+('x' if j == 0 else 'y'))
        ax[1, 1].plot(w, row['air_center_x_deg'], 'o', color=color, ms=6)
        ax[1, 1].plot(w, row['glass_center_x_deg'], 's', color=color, ms=5, mfc='white')
    ax[0, 0].axhline(.95, color='.4', ls=':', lw=.8)
    ax[0, 0].set(xlabel='Cone half-angle about own power centroid (mrad)', ylabel='Encircled angular power', ylim=(0, 1.02))
    ax[0, 0].legend(frameon=False)
    ax[0, 1].set(xlabel='Gauss-Hermite order (1 = central source only)', ylabel=r'$10^3\,NA_{95}$', xticks=[1, 3, 5, 7])
    ax[0, 1].text(.03, .97, 'Open square: 4x padding (GH5)', transform=ax[0, 1].transAxes, va='top', fontsize=8)
    ax[1, 0].set(xlabel='Homogeneous air propagation from RF (mm)', ylabel=r'Change in $D_{4\sigma}$ (%)')
    ax[1, 0].legend(frameon=False, fontsize=8, ncol=2)
    ax[1, 1].axhline(.1, color='.45', ls=':', lw=.8, label='Nominal air chief at 400 nm')
    ax[1, 1].set(xlabel='Vacuum wavelength (nm)', ylabel='Power-centroid angle to RF normal (deg)', xticks=[200, 400, 600])
    ax[1, 1].text(.04, .97, 'Filled: air; open: glass', transform=ax[1, 1].transAxes, va='top', fontsize=8)
    for letter, axis in zip('abcd', ax.flat):
        axis.text(-.15, 1.03, '('+letter+')', transform=axis.transAxes, fontweight='bold', fontsize=12)
        axis.grid(alpha=.15, lw=.5)
    fig.tight_layout(pad=2.)
    fig.subplots_adjust(bottom=.14)
    fig.text(.5, .025, 'Saved corrected-OAP field + nominal incoherent finite source (GH5); no receiving-NA filtering.\n'
             '100 mm is a homogeneous-air diagnostic, not the actual optical train. Native field qualification remains incomplete.',
             ha='center', fontsize=8)
    for ext in ('png', 'svg'):
        fig.savefig(DEST/('collimation_diagnostics.'+ext), dpi=350, bbox_inches='tight')
    plt.close(fig)
    for name in ('readback.py', 'additional_checks.py', 'repair_deploy.py'):
        if (HERE/name).exists():
            shutil.copy2(HERE/name, OUT/'source_snapshot'/name)
    manifest = {str(p.relative_to(OUT)):sha(p) for p in DEST.iterdir() if p.is_file()}
    (DEST/'artifact_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(dict(rows=rows, convergence=convergence, native_change=native_change), indent=2))


if __name__ == '__main__':
    main()
