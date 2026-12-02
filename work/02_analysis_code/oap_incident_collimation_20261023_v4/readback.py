"""Read every returned array; export final metrics and paper-style figures.

Local post-processing only: no optical evaluation, propagation, or FFT.
"""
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
OLD = OUT.with_name(OUT.name[:-2]+'v3')


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def write_csv(path, rows):
    with Path(path).open('x', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    DEST.mkdir(exist_ok=False)
    summary = json.loads((DATA/'summary.json').read_text())
    assert summary['completed'] and (OUT/'collection_01/exit_code.txt').read_text().strip() == '0'
    assert json.loads((DATA/'controls.json').read_text())['pass']
    assert json.loads((DATA/'mapping_controls.json').read_text())['pass_controls']
    records = summary['results']
    assert len(records) == 16
    by = {(r['wavelength_nm'], r['order']):r for r in records}
    old = json.loads((OLD/'collection_01/output/summary.json').read_text())['results']
    old = {(r['wavelength_nm'], r['order'], r['padding']):r for r in old}
    arrays = []
    for folder in (DATA, OUT/'collection_01/inputs'):
        for p in sorted(folder.glob('*.npz')):
            with np.load(p) as f:
                for key in f.files:
                    a = f[key]
                    assert np.isfinite(a).all(), (p, key)
                    arrays.append(dict(file=str(p.relative_to(OUT)), key=key, shape=list(a.shape), dtype=str(a.dtype)))
    inputs = json.loads((OUT/'input_manifest.json').read_text(encoding='utf-8'))
    for row in inputs:
        assert sha(row['local']) == row['sha256'], row
    rows, sensitivity, propagation, windows = [], [], [], []
    metadata_closure = []
    for w in (200, 400, 600):
        new_md = json.loads((OUT/f'collection_01/inputs/field_{w:.6f}.json').read_text())
        seed_md = json.loads((ROOT/f'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_{w:.6f}.json').read_text())
        assert sha(OUT/f'collection_01/inputs/field_{w:.6f}.npz') == new_md['sha256']
        errs = {}
        for key in ('xy_mm', 'weight', 'shift_m', 'carrier', 'mix_real', 'mix_imag'):
            a = np.array([p[key] for p in new_md['source_tables']['5']])
            b = np.array([p[key] for p in seed_md['source_tables']['5']])
            errs[key] = float(np.max(abs(a-b)))
        assert max(errs.values()) < 1e-12, errs
        metadata_closure.append(dict(wavelength_nm=w, GH5_max_abs_difference=errs))
        order = 21 if w == 200 else 15
        r = by[w, order]
        a, g = r['air'], r['glass']
        z0, z1 = r['propagation'][:2]
        initial, final = np.array(z0['D4sigma_m']), np.array(z1['D4sigma_m'])
        delta = (final/initial-1)*100
        row = dict(wavelength_nm=w, GH_order=order, source_points=r['source_points'],
                   glass_index=r['index_glass'], air_center_x_deg=a['center_x_deg'],
                   air_center_y_deg=a['center_y_deg'], glass_center_x_deg=g['center_x_deg'],
                   theta95_air_half_mrad=a['theta95_half_mrad'], theta95_air_half_deg=np.degrees(a['theta_quantiles_rad']['95']),
                   NA95_air=a['NA95'], theta95_glass_half_mrad=g['theta95_half_mrad'], NA95_glass=g['NA95'],
                   air_RMS_x_mrad=a['rms_x_mrad'], air_RMS_y_mrad=a['rms_y_mrad'],
                   D4sigma_RF_x_um=initial[0]*1e6, D4sigma_RF_y_um=initial[1]*1e6,
                   D4sigma_100um_x_um=final[0]*1e6, D4sigma_100um_y_um=final[1]*1e6,
                   delta_D4sigma_100um_x_percent=delta[0], delta_D4sigma_100um_y_percent=delta[1],
                   centroid_walkoff_100um_x_um=(z1['centroid_m'][0]-z0['centroid_m'][0])*1e6,
                   centroid_walkoff_100um_y_um=(z1['centroid_m'][1]-z0['centroid_m'][1])*1e6,
                   RF_power_transmission=r['RF_transmitted_power_fraction'])
        rows.append(row)
        for point in r['propagation']:
            propagation.append(dict(wavelength_nm=w, GH_order=order, z_um=point['z_m']*1e6,
                                    Dx_um=point['D4sigma_m'][0]*1e6, Dy_um=point['D4sigma_m'][1]*1e6,
                                    centroid_x_um=point['centroid_m'][0]*1e6, centroid_y_um=point['centroid_m'][1]*1e6,
                                    edge8_fraction=point['edge8_fraction'], relative_power=point['relative_power']))
        pairs = [(5, 7), (7, 11), (11, 15)]+([(15, 21)] if w == 200 else [])
        for lo, hi in pairs:
            b, c = by[w, lo], by[w, hi]
            sensitivity.append(dict(wavelength_nm=w, comparison=f'GH{lo}_to_GH{hi}',
                                    NA95_relative_change=c['air']['NA95']/b['air']['NA95']-1,
                                    center_x_change_deg=c['air']['center_x_deg']-b['air']['center_x_deg']))
        small, wide = old[w, 5, 2], by[w, 5]
        sensitivity.append(dict(wavelength_nm=w, comparison='RF_window_1.6_to_3.2mm_GH5',
                                NA95_relative_change=wide['air']['NA95']/small['air']['NA95']-1,
                                center_x_change_deg=wide['air']['center_x_deg']-small['air']['center_x_deg']))
        windows.append(dict(wavelength_nm=w, quadrature_order=5,
                            NA95_1p6mm=small['air']['NA95'], NA95_3p2mm=wide['air']['NA95'],
                            D4sigma_x_1p6mm_um=small['propagation'][0]['D4sigma_m'][0]*1e6,
                            D4sigma_x_3p2mm_um=wide['propagation'][0]['D4sigma_m'][0]*1e6,
                            D4sigma_y_1p6mm_um=small['propagation'][0]['D4sigma_m'][1]*1e6,
                            D4sigma_y_3p2mm_um=wide['propagation'][0]['D4sigma_m'][1]*1e6,
                            estimated_small_over_wide_power=4*small['glass']['power_arbitrary']/wide['glass']['power_arbitrary']))
        # This is beam-window sensitivity, not power lost by the receiving NA.
    write_csv(DEST/'main_metrics.csv', rows)
    write_csv(DEST/'sensitivity.csv', sensitivity)
    write_csv(DEST/'beam_propagation.csv', propagation)
    write_csv(DEST/'window_sensitivity.csv', windows)
    all_power = max(abs(p['relative_power']-1) for r in records for p in r['propagation'])
    max_negative = max(p['negative_flux_fraction'] for r in records for p in r['propagation'])
    report = dict(completed=True, results=rows, sensitivities=sensitivity, window_sensitivity=windows, input_sha_verified=True,
                  source_metadata_reconstruction=metadata_closure,
                  returned_arrays=arrays, mapping_control=json.loads((DATA/'mapping_controls.json').read_text()),
                  GPU_controls=json.loads((DATA/'controls.json').read_text()),
                  propagation_power_closure_max=all_power, negative_local_flux_fraction_max=max_negative,
                  native_POP_convergence_pass=False, complete_offaxis_POP_source_pass=False,
                  receiver_or_ROI_filter_applied=False, old_fullband_and_web_changed=False,
                  physical_apparatus_collimation_certified=False,
                  native400_second_moment_sampling_sensitivity=json.loads((OLD/'readback_01/verification.json').read_text())['native400_1024_to2048_relative_change'])
    (DEST/'verification.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    plt.rcParams.update({'font.family':'serif', 'font.serif':['Times New Roman'], 'mathtext.fontset':'stix',
                         'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False, 'svg.fonttype':'none'})
    colors = ['#2166ac', '#1b7837', '#b2182b']
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.1))
    for color, row in zip(colors, rows):
        w, order = row['wavelength_nm'], row['GH_order']
        with np.load(DATA/f'angles_w{w}_GH{order}_pad2.npz') as f:
            theta = (f['theta_edges_rad'][:-1]+f['theta_edges_rad'][1:])*500
            cdf = np.cumsum(f['air_power'])/np.sum(f['air_power'])
        selected = (theta > .04)&(theta < 30.)
        axes[0, 0].semilogx(theta[selected], cdf[selected], color=color, label=f'{w} nm')
        orders = [o for o in (5, 7, 11, 15, 21) if (w, o) in by]
        axes[0, 1].plot(orders, [by[w, o]['air']['NA95']*1000 for o in orders], '-o', ms=4, color=color, label=f'{w} nm')
        axes[1, 1].plot(w, row['air_center_x_deg'], 'o', ms=6, color=color)
        axes[1, 1].plot(w, row['glass_center_x_deg'], 's', mfc='white', ms=5, color=color)
    axes[0, 0].axhline(.95, color='.4', ls=':', lw=.8)
    axes[0, 0].set(xlabel='Cone half-angle about own power centroid (mrad)', ylabel='Encircled angular power', ylim=(0, 1.02))
    axes[0, 0].legend(frameon=False, loc='lower right')
    axes[0, 1].set(xlabel='Gauss-Hermite quadrature order', ylabel=r'$10^3 NA_{95}$', xticks=[5, 7, 11, 15, 21])
    axes[0, 1].legend(frameon=False, loc='best')
    tick = np.arange(3)
    axes[1, 0].bar(tick-.17, [r['delta_D4sigma_100um_x_percent'] for r in rows], width=.32, color='#526879', label='x')
    axes[1, 0].bar(tick+.17, [r['delta_D4sigma_100um_y_percent'] for r in rows], width=.32, color='#c3ac85', label='y')
    axes[1, 0].set(xticks=tick, xticklabels=['200', '400', '600'], xlabel='Vacuum wavelength (nm)',
                   ylabel=r'Change in $D_{4\sigma}$ across 100 $\mu$m (%)')
    axes[1, 0].axhline(0, lw=.6, color='.5')
    axes[1, 0].legend(frameon=False)
    axes[1, 1].axhline(.1, color='.4', ls=':', lw=.8)
    axes[1, 1].set(xlabel='Vacuum wavelength (nm)', ylabel='Power-centroid angle to RF normal (deg)', xticks=[200, 400, 600])
    axes[1, 1].plot([], [], 'o', color='.25', label='Air, cavity side')
    axes[1, 1].plot([], [], 's', mfc='white', color='.25', label='Glass, incident side')
    axes[1, 1].legend(frameon=False, loc='upper left', fontsize=8)
    for letter, axis in zip('abcd', axes.flat):
        axis.text(-.15, 1.03, '('+letter+')', transform=axis.transAxes, fontweight='bold', fontsize=12)
        axis.grid(alpha=.15, lw=.5, axis='y')
    fig.tight_layout(pad=2.)
    fig.subplots_adjust(bottom=.145)
    fig.text(.5, .025, 'Corrected native OAP fields; 3.2 mm RF window; nominal incoherent finite-source transport.\n'
             'GH21 at 200 nm, GH15 at 400/600 nm; no receiving-NA or ROI filtering. Engineering diagnostic, not apparatus validation.',
             ha='center', fontsize=8)
    for ext in ('png', 'svg'):
        fig.savefig(DEST/('incident_collimation.'+ext), dpi=350, bbox_inches='tight')
    plt.close(fig)
    for name in ('readback.py',):
        shutil.copy2(HERE/name, OUT/'source_snapshot'/name)
    manifest = {str(p.relative_to(OUT)):sha(p) for p in DEST.iterdir() if p.is_file()}
    (DEST/'artifact_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps(dict(results=rows, sensitivity=sensitivity, window_sensitivity=windows, propagation_power_closure_max=all_power), indent=2))


if __name__ == '__main__':
    import argparse
    import re
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', default='readback_01')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_]+', args.record):
        raise ValueError('A single explicit output-directory name is required')
    DEST = OUT/args.record
    main()
