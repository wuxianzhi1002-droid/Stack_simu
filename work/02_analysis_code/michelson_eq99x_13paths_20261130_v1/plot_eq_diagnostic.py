from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v2/frame_v3/eq_band_diagnostic_v1';a=np.load(O/'truth_noise_thresholds_diagnostic.npz');w=a['wavelength_nm'];truth=a['truth_r'][0];r=a['recovered_r'][0];T=a['required_throughput_SNR5'][0];fig,ax=plt.subplots(3,1,figsize=(11,10),sharex=True)
for j in range(5):
 ax[0].plot(w,abs(r[j]),lw=.5,label=f'ROI {j}');ax[1].plot(w,np.angle(r[j]*np.conj(truth[j])),lw=.5);ax[2].semilogy(w,T[j],lw=.5)
ax[0].set_ylabel('Recovered effective amplitude');ax[1].set_ylabel('Wrapped phase error (rad)');ax[2].set_ylabel('Relative throughput for SNR=5');ax[2].set_xlabel('Wavelength (nm)');ax[0].legend(ncol=5);ax[2].axhline(1,color='k',ls='--',lw=.7);ax[2].set_ylim(1e-5,1e4)
for a in ax:a.set_xlim(200,600);a.grid(alpha=.2)
fig.suptitle('DIAGNOSTIC ONLY: unverified wavelength interpolation');fig.tight_layout();fig.savefig(O/'recovery_and_noise_diagnostic.png',dpi=150)
