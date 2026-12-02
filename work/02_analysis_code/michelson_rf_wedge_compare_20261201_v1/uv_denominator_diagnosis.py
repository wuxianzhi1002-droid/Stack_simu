import json,csv
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';fig,ax=plt.subplots(2,2,figsize=(12,7),sharex=True);rows=[]
for i,c in enumerate(['wedge','parallel_aligned']):
 D=B/c/'full13_scan';z=np.load(D/'eq_band/spectral_integrands.npz');wave=1e6/z['nu'];cross=z['cross_paths_zeroshift'][:,:,0];n=np.sqrt(1+sum(b*(wave/1000)**2/((wave/1000)**2-d) for b,d in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));r=(n-1)/(n+1);ref=abs(cross/r[:,None]);F=np.load(D/'eq_band_dc/fft_complex_full.npy',mmap_mode='r');freq=np.fft.fftshift(np.fft.fftfreq(F.shape[-1],.00008));mask=(freq>=1/.0006)&(freq<=1/.0002);wf=1e6/freq[mask];fv=abs(F[2,:,mask]).T
 for j in [1,2]:
  a=(wave>=200)&(wave<=215);b=(wf>=200)&(wf<=215);ka=np.flatnonzero(a)[np.argmin(ref[a,j])];kb=np.flatnonzero(b)[np.argmin(fv[j,b])];rows.append(dict(case=c,roi=j,zero_shift_overlap_min_nm=wave[ka],zero_shift_overlap_min=ref[ka,j],finite_window_fft_min_nm=wf[kb],finite_window_fft_min=fv[j,kb],qualification='206-207nm source response interpolated'));ax[i,0].plot(wave[a],ref[a,j]/max(ref[a,j]),label=f'ROI {j}');ax[i,1].plot(wf[b],fv[j,b]/max(fv[j,b]),label=f'ROI {j}')
 ax[i,0].set_title(c+' zero-shift standard overlap');ax[i,1].set_title(c+' finite-window FFT standard');ax[i,0].set_ylabel('normalized magnitude');ax[i,0].legend()
for a in ax[-1]:a.set_xlabel('Wavelength (nm)')
fig.tight_layout();fig.savefig(B/'uv_overlap_vs_window_comparison.png',dpi=160)
with (B/'uv_overlap_vs_window_comparison.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(rows)
