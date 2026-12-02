import numpy as np,csv,json
from pathlib import Path
R=Path(__file__).resolve().parents[3];D=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4/eq_band_dc_refined_v4';z=np.load(D/'truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];req=z['required_throughput_SNR5'];tr=z['truth_r'];rec=z['recovered_r'];F=np.load(D/'fft_complex_full.npy',mmap_mode='r');n=F.shape[-1];freq=np.fft.fftshift(np.fft.fftfreq(n,.00008));sel=(freq>=1/.0006)&(freq<=1/.0002);std=abs(F[2,:,sel]).T;cap=json.loads((D/'truth_noise_diagnostics.json').read_text())['hypothetical_common_throughput_for_50000e_max'];rows=[]
for j in range(5):
 for lo in range(200,600,5):
  mask=(w>=lo)&(w<lo+5)&(abs(tr[0,j])>=.05);T=req[0,j,mask];A=abs(rec[0,j,mask])-abs(tr[0,j,mask]);P=np.angle(rec[0,j,mask]*np.conj(tr[0,j,mask]));S=std[j,mask];rows.append(dict(roi=j,core=[0,1,2,4,3][j],low_nm=lo,high_nm=lo+5,points=len(T),snr5_fraction_at_50000e_cap=np.mean(T<=cap),median_required_T=np.median(T),p95_required_T=np.quantile(T,.95),std_complex_fft_median=np.median(S),std_complex_fft_min=np.min(S),amp_error_rms=np.sqrt(np.mean(A*A)),phase_error_rms_rad=np.sqrt(np.mean(P*P))))
with (D/'spectral_availability_5nm.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
for j in range(5):
 a=[r for r in rows if r['roi']==j];ok=[r['low_nm'] for r in a if r['snr5_fraction_at_50000e_cap']>=.95];print('ROI',j,'95% available 5nm bins:',ok,'200-205 std',a[0]['std_complex_fft_median'],'400-405 std',a[40]['std_complex_fft_median'])
