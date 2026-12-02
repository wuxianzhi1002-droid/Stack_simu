import numpy as np,csv
from pathlib import Path
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4';O=B/'eq_band_dc_corrected_v4';scan=np.load(B/'eq_band_diagnostic_v4/scan_13_2_mirror_path0_path1.npy',mmap_mode='r');opd=np.load(B/'eq_band_diagnostic_v4/opd_mm.npy');n=len(opd);V=np.polynomial.legendre.legvander(np.linspace(-1,1,n),4);coef=np.load(O/'dc_legendre_coeff.npy');F=np.load(O/'fft_complex_full.npy',mmap_mode='r');freq=np.fft.fftshift(np.fft.fftfreq(n,.00008));sel=np.flatnonzero((freq>=1/.0006)&(freq<=1/.0002));z=np.load(O/'truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];t=z['truth_r'];r=z['recovered_r'];rows=[]
for j in [1,2]:
 std=abs(np.asarray(F[2,j,sel]));delta=abs(abs(r[0,j])-abs(t[0,j]));targets=[('min_standard',np.argmin(std)),('max_amplitude_error',np.argmax(delta))]
 for label,k in targets:
  ind=sel[k];phase=np.exp(2j*np.pi*freq[ind]*opd);v=np.array([np.dot(np.asarray(scan[i,j])-V@coef[i,j],phase) for i in [0,2]]);a=F[0,j,ind];b=F[2,j,ind];rat=-v[0]/v[1];rows.append(dict(roi=j,core=[0,1,2,4,3][j],point=label,wavelength_nm=w[k],frequency_per_mm=freq[ind],sample_direct_real=v[0].real,sample_direct_imag=v[0].imag,sample_fft_real=a.real,sample_fft_imag=a.imag,standard_direct_real=v[1].real,standard_direct_imag=v[1].imag,standard_fft_real=b.real,standard_fft_imag=b.imag,direct_sample_fft_abs_error=abs(v[0]-a),direct_standard_fft_abs_error=abs(v[1]-b),direct_ratio_abs=abs(rat),truth_ratio_abs=abs(t[0,j,k]),amp_abs_error=abs(abs(rat)-abs(t[0,j,k]))))
with (O/'same_window_weakpoints_direct_v2.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
for x in rows:print(x)
