from pathlib import Path
import numpy as np,json
from scipy.signal import resample
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[4];D=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1';O=D/'noise'
x=np.load(D/'opd_mm.npy');y=np.load(D/'intensity_scans_v2.npy');a=np.load(D/'recovered_spectrum_v2.npz');N=len(x);freq=np.fft.fftshift(np.fft.fftfreq(N,x[1]-x[0]));ix=np.flatnonzero((freq>=1/.0006)&(freq<=1/.0002));rng=np.random.default_rng(20261130);jitter=rng.normal(0,2e-6,(2,N));valid=(a['wavelength_nm']>=200.5)&(a['wavelength_nm']<=599.5)&(abs(a['truth_effective'][0])>.05)
results={}
for name in ('scale','jitter'):
 ratios=[]
 for q in (8,16):
  F=[]
  for t in range(2):
   delta=x*1e-5 if name=='scale' else jitter[t]
   up=resample(y[t,0],q*N);coords=(q*(np.arange(N)+delta/(x[1]-x[0])))%(q*N)
   yy=map_coordinates(up,[coords],order=3,mode='grid-wrap');F.append(np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(yy)))[ix])
  ratios.append(F[0]/F[1])
 diff=ratios[0][valid]-ratios[1][valid]
 results[name]={'complex_rms_difference_8x_vs_16x':float(np.sqrt(np.mean(abs(diff)**2))),'max_complex_abs_difference':float(np.max(abs(diff)))}
(O/'interpolation_check.json').write_text(json.dumps(results,indent=2),encoding='utf8');print(results)
