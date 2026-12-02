from pathlib import Path
import json, csv
import numpy as np
from scipy.signal import resample
from scipy.ndimage import map_coordinates
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[4]
D=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1'
O=D/'noise'; O.mkdir(exist_ok=True)
x=np.load(D/'opd_mm.npy'); y=np.load(D/'intensity_scans_v2.npy'); F=np.load(D/'complex_fft_full_v2.npy')
a=np.load(D/'recovered_spectrum_v2.npz'); freq=a['frequency_per_mm']; lam=a['wavelength_nm']; truth=a['truth_effective']; ix=np.flatnonzero((np.fft.fftshift(np.fft.fftfreq(len(x),x[1]-x[0]))>=1/.0006)&(np.fft.fftshift(np.fft.fftfreq(len(x),x[1]-x[0]))<=1/.0002))
assert len(ix)==len(freq) and y.shape==(2,5,len(x))
N=len(x); alpha=.8*1e-12*.01/(6.62607015e-34*299792458/(400e-9))/np.log(3); read=9+.02*.01
# Per real or imaginary DFT component: sum of independent count variances / 2.
# Sum of fringe-dependent terms at twice the FFT frequency is negligible; checked explicitly below.
z=F[:,:,ix]; absz=np.abs(z); valid=(lam[None,:]>=200.5)&(lam[None,:]<=599.5)&(np.abs(truth)>.05)
A= (np.sum(y[0],axis=1)[:,None]/(2*alpha*absz[0]**2)+np.sum(y[1],axis=1)[:,None]/(2*alpha*absz[1]**2))
B= N*read/(2*alpha**2)*(1/absz[0]**2+1/absz[1]**2)
preq=(25*A+np.sqrt(625*A*A+100*B))/2
powers=[2.,200.]; summaries=[]
with (O/'per_resolution_element.csv').open('w',newline='',encoding='utf-8') as fp:
 w=csv.writer(fp);w.writerow(['roi','wavelength_nm','frequency_per_mm','valid_truth_amp_gt_0p05','sample_amplitude','standard_amplitude','required_pW_for_ratio_snr5','ratio_snr_2pW','standard_snr_2pW','ratio_snr_200pW','standard_snr_200pW','phase_valid_2pW','phase_valid_200pW','sigma_phase_rad_2pW_high_snr_only','sigma_phase_rad_200pW_high_snr_only'])
 for j in range(5):
  for k in range(len(freq)):
   vals=[]
   for p in powers:
    vals += [1/np.sqrt(A[j,k]/p+B[j,k]/p**2), alpha*p*absz[1,j,k]/np.sqrt((alpha*p*np.sum(y[1,j])+N*read)/2)]
   w.writerow([j,lam[k],freq[k],int(valid[j,k]),absz[0,j,k],absz[1,j,k],preq[j,k],*vals,int(valid[j,k] and vals[0]>=5 and vals[1]>=5),int(valid[j,k] and vals[2]>=5 and vals[3]>=5),(1/vals[0] if valid[j,k] and vals[0]>=5 and vals[1]>=5 else ''),(1/vals[2] if valid[j,k] and vals[2]>=5 and vals[3]>=5 else '')])
for p in powers:
 snr=1/np.sqrt(A/p+B/p**2)
 den=alpha*p*absz[1]/np.sqrt((alpha*p*np.sum(y[1],axis=1)[:,None]+N*read)/2)
 for j in range(5):
  m=valid[j]; req=preq[j,m]; s=snr[j,m]; d=den[j,m]
  summaries.append(dict(power_pW=p,roi=j,valid_bins=int(m.sum()),coverage_ratio_snr5=float(np.mean(s>=5)),coverage_den_snr5=float(np.mean(d>=5)),coverage_both_snr5=float(np.mean((s>=5)&(d>=5))),median_ratio_snr=float(np.median(s)),median_sigma_phase_rad_approx=float(np.median(1/s)),required_pW_95pct=float(np.quantile(req,.95)),required_pW_worst=float(np.max(req)),repeat_95pct=int(np.ceil((np.quantile(req,.95)/p)**0)) if False else int(np.ceil(np.quantile((5/s)**2,.95))),repeat_worst=int(np.ceil(np.max((5/s)**2)))))
bands=[]
for p in powers:
 snr=1/np.sqrt(A/p+B/p**2)
 den=alpha*p*absz[1]/np.sqrt((alpha*p*np.sum(y[1],axis=1)[:,None]+N*read)/2)
 for j in range(5):
  for lo,hi in [(200,300),(300,400),(400,500),(500,600)]:
   m=valid[j] & (lam>=lo) & (lam<hi)
   bands.append(dict(power_pW=p,roi=j,band_nm=f'{lo}-{hi}',valid_bins=int(m.sum()),coverage_ratio_snr5=float(np.mean(snr[j,m]>=5)),coverage_den_snr5=float(np.mean(den[j,m]>=5))))
with (O/'band_coverage.csv').open('w',newline='',encoding='utf8') as fp:
 w=csv.DictWriter(fp,fieldnames=bands[0]);w.writeheader();w.writerows(bands)
with (O/'summary.csv').open('w',newline='',encoding='utf8') as fp:
 w=csv.DictWriter(fp,fieldnames=summaries[0]);w.writeheader();w.writerows(summaries)
# Fixed OPD-scale error: common fractional error both acquisitions. Jitter: independent per point and acquisition, 2 nm RMS OPD.
rng=np.random.default_rng(20261130); cases={}; base=z[0]/z[1]
jitter=rng.normal(0,2e-6,(2,N)) # shared by all ROIs for each acquisition
for name in ['scale_10ppm','jitter_2nm_rms']:
 out=np.empty((2,5,len(freq)),complex)
 for t in range(2):
  for j in range(5):
   delta=x*1e-5 if name=='scale_10ppm' else jitter[t]
   up=resample(y[t,j],8*N)
   coords=(8*(np.arange(N)+delta/(x[1]-x[0])))%(8*N)
   yy=map_coordinates(up,[coords],order=3,mode='grid-wrap')
   out[t,j]=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(yy)))[ix]*N
 ratio=out[0]/out[1]; err=ratio-base
 cases[name]=[dict(case=name,roi=j,amplitude_rms=float(np.sqrt(np.mean((np.abs(ratio[j,valid[j]])-np.abs(base[j,valid[j]]))**2))),phase_rms_rad=float(np.sqrt(np.mean(np.angle(ratio[j,valid[j]]*np.conj(base[j,valid[j]]))**2))),complex_rms=float(np.sqrt(np.mean(np.abs(err[j,valid[j]])**2)))) for j in range(5)]
with (O/'opd_examples.csv').open('w',newline='',encoding='utf8') as fp:
 w=csv.DictWriter(fp,fieldnames=cases['scale_10ppm'][0]);w.writeheader()
 for rows in cases.values():w.writerows(rows)
# Independent Poisson photoelectrons, dark current and Gaussian read noise per sample.
# Stored positive-frequency complex FFTs use the same normalization as the noiseless input.
noisy={}
for p in [2.,200.,30000.]:
 spectra=np.empty((2,5,len(freq)),complex)
 for t in range(2):
  for j in range(5):
   mu=np.maximum(0,alpha*p*y[t,j]+.02*.01)
   counts=rng.poisson(mu)+rng.normal(0,3,N)
   spectra[t,j]=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(counts)))[ix]*N/(alpha*p)
 ratio=spectra[0]/spectra[1]
 snr=1/np.sqrt(A/p+B/p**2)
 den=alpha*p*absz[1]/np.sqrt((alpha*p*np.sum(y[1],axis=1)[:,None]+N*read)/2)
 mask=valid & (snr>=5) & (den>=5)
 noisy[f'sample_fft_{int(p)}pW']=spectra[0]; noisy[f'standard_fft_{int(p)}pW']=spectra[1]
 noisy[f'ratio_{int(p)}pW']=ratio; noisy[f'phase_valid_{int(p)}pW']=mask
 noisy[f'amplitude_residual_{int(p)}pW']=np.abs(ratio)-np.abs(base)
 noisy[f'phase_residual_{int(p)}pW']=np.angle(ratio*np.conj(base))
np.savez_compressed(O/'noisy_complex_spectra.npz',wavelength_nm=lam,frequency_per_mm=freq,**noisy)
# Exact cosine/sine variance anisotropy of photon noise from the twice-frequency DFT.
variance=y[0,0]*alpha*2+read
vf=np.fft.fftshift(np.fft.fft(np.fft.ifftshift(variance)))
fgrid=np.fft.fftshift(np.fft.fftfreq(N,x[1]-x[0])); k2=(np.rint(2*freq/(fgrid[1]-fgrid[0])).astype(int)+N//2)%N
anis=float(np.max(np.abs(vf[k2]))/np.sum(variance))
fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True)
for j in range(5):
 m=valid[j];ax[0].semilogy(lam[m],(1/np.sqrt(A[j,m]/2+B[j,m]/4)),lw=.5,label=f'ROI {j}');ax[1].semilogy(lam[m],preq[j,m],lw=.5)
ax[0].axhline(5,color='k',ls='--');ax[0].set_ylabel('Ratio SNR at 2 pW');ax[0].legend(ncol=5);ax[1].set_ylabel('Power for ratio SNR 5 (pW)');ax[1].set_xlabel('Wavelength (nm)');ax[1].set_xlim(200,600);fig.tight_layout();fig.savefig(O/'noise_spectrum.png',dpi=160)
(O/'checks.json').write_text(json.dumps(dict(N=N,scan_seconds=N*.01,two_scans_seconds=2*N*.01,alpha_electrons_per_pW_step=alpha,variance_anisotropy_max_fraction=anis,seed=20261130,summary=summaries,opd_examples=cases),indent=2),encoding='utf8')
print(json.dumps(json.loads((O/'checks.json').read_text(encoding='utf8')),indent=2))
