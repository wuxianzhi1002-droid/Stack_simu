import json
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';cap=json.loads((B/'common_workpoint_summary.json').read_text())['assumed_common_T_for_50000e_upper'];source=json.loads((R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/eq99x_source_budget.json').read_text());N=source['full_band_upstream_nominal_photons_per_s']*.01*cap;qe=.8;rng=np.random.default_rng(20261201);out={};fig,ax=plt.subplots(2,1,figsize=(12,7),sharex=True)
for j,c in enumerate(['wedge','parallel_aligned']):
 D=B/c/'full13_scan';scan=np.load(D/'eq_band/scan_13_2_mirror_path0_path1.npy',mmap_mode='r');n=scan.shape[-1];x=np.linspace(-1,1,n);V=np.polynomial.legendre.legvander(x,4);pinv=np.linalg.pinv(V);freq=np.fft.fftshift(np.fft.fftfreq(n,.00008));sel=(freq>=1/.0006)&(freq<=1/.0002);w=1e6/freq[sel];noise=np.empty((2,5,len(w)),complex)
 for k,t in enumerate([0,2]):
  for i in range(5):
   mu=qe*N*np.asarray(scan[t,i])+.02*.01;assert mu.min()>=0;y=rng.poisson(mu)+rng.normal(0,3,n);y=y-V@(pinv@y);F=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(y)))*n;noise[k,i]=F[sel]
 ratio=-noise[0]/noise[1];out[c+'_noisy_r']=ratio;out[c+'_wavelength_nm']=w;z=np.load(D/'eq_band_dc/truth_noise_thresholds_diagnostic.npz');mask=(w>=400)&(w<=405);ax[j].plot(w[mask],abs(ratio[0,mask]),lw=.45,label='noisy');ax[j].plot(w[mask],abs(z['recovered_r'][0,0,mask]),lw=.8,label='noiseless');ax[j].set_title(c+' ROI0, one realization');ax[j].set_ylabel('|r|');ax[j].legend()
out['common_T']=np.array(cap);out['random_seed']=np.array(20261201);np.savez_compressed(B/'common_T_noise_realization.npz',**out);ax[-1].set_xlabel('Wavelength (nm)');fig.tight_layout();fig.savefig(B/'common_T_noise_realization.png',dpi=150);print('saved common T noisy independent sample and standard scans',cap)
