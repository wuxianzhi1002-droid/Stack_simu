"""Plot persisted outputs, without running optical simulations."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'work/04_results_and_datasets/multi_roi_known_film_inverse_20261009_run01'

def main():
    summary = json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    obs = np.load(OUT/'observations.npz')
    wave = obs['wavelength_nm']
    joint = np.load(OUT/'joint_spectra.npz')
    fixed = np.load(OUT/'fixed_coarse_L_spectra.npz')
    # Export the full rival residuals from persisted candidate-specific caches.
    from run import Window, WINDOWS, joined
    windows = [Window(*r) for r in WINDOWS]
    for i, rival in enumerate(summary['competing_basin_spatial_checks']):
        predicted = joined(windows, rival['parameters'], spatial=True, label='cached_rival_export')
        np.savez_compressed(OUT/f'rival_{i}_spectra.npz', wavelength_nm=wave,
                            parameters=rival['parameters'], observed=obs['spectra'],
                            predicted=predicted, residual=predicted-obs['spectra'])
    fig, axes = plt.subplots(3, 3, figsize=(13, 9))
    for j, (lo, hi) in enumerate([(200,202),(400,402),(598,600)]):
        mask = (wave >= lo-1e-6) & (wave <= hi+1e-6)
        for i, name in enumerate(obs['roi_ids']):
            axes[0,j].plot(wave[mask], obs['spectra'][i,mask], label=name)
            axes[1,j].plot(wave[mask], joint['residual'][i,mask])
            axes[2,j].plot(wave[mask], fixed['residual'][i,mask])
        axes[0,j].set_title(f'{lo}-{hi} nm')
        axes[2,j].set_xlabel('Wavelength (nm)')
    axes[0,0].legend(ncol=3, fontsize=8)
    for i,label in enumerate(['Observed R','Joint fit residual R','Fixed L residual R']):
        axes[i,0].set_ylabel(label)
        for ax in axes[i]: ax.grid(alpha=.25)
    fig.suptitle('Known films, five ROIs: spatial forward and strict instrument response')
    fig.tight_layout()
    fig.savefig(OUT/'spectra_and_residuals.png', dpi=180)
    plt.close(fig)
    profile = np.load(OUT/'global_profile.npz')
    fig, ax = plt.subplots(figsize=(10,4))
    ax.semilogy(profile['L_um'], np.sqrt(profile['proxy_MSE']), label='Zero-slope proxy scan')
    ax.axvline(summary['truth_parameters'][0], color='k', ls='--', label='Truth (post-fit display only)')
    for rival in summary['competing_basin_spatial_checks']:
        ax.plot(rival['parameters'][0], rival['RMSE'], 'rx')
    ax.set(xlabel='Central gap (um)', ylabel='Spectral RMSE R', title='Finite approximate search; red crosses: spatial rival evaluations')
    ax.legend(); ax.grid(alpha=.25); fig.tight_layout()
    fig.savefig(OUT/'search_profile.png', dpi=180)
    plt.close(fig)

if __name__ == '__main__': main()
