from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';cases=['wedge','parallel_aligned'];fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True);fig2,bb=plt.subplots(2,2,figsize=(13,7),sharex=True)
for k,c in enumerate(cases):
 D=B/c/'full13_scan';x=np.load(D/'eq_band/opd_mm.npy')/2;s=np.load(D/'eq_band/scan_13_2_mirror_path0_path1.npy',mmap_mode='r');z=np.load(D/'eq_band_dc/truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];r=z['recovered_r'][0];t=z['truth_r'][0]
 for j in range(5):
  ax[k].plot(x[::20],s[0,j,::20]+j*1.5e-5,lw=.5,label=f'ROI {j}');bb[0,k].plot(w[::8],abs(r[j,::8]),lw=.4,label=f'ROI {j}');bb[1,k].plot(w[::8],np.angle(r[j,::8]*np.conj(t[j,::8])),lw=.4)
 ax[k].set_ylabel(c+' intensity');bb[0,k].set_title(c);bb[0,k].set_yscale('symlog',linthresh=.1);bb[0,k].legend(ncol=5,fontsize=7);bb[0,k].set_ylabel('recovered |r| (symlog)');bb[1,k].set_ylabel('phase error (rad)');bb[1,k].set_xlabel('Wavelength (nm)');bb[1,k].set_xlim(200,600)
ax[0].legend(ncol=5);ax[-1].set_xlabel('mirror displacement from 400 nm zero (mm)');fig.tight_layout();fig.savefig(B/'interferograms_compare.png',dpi=160);fig2.tight_layout();fig2.savefig(B/'complex_spectra_compare.png',dpi=160);print('saved figures')
