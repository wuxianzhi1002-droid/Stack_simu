"""Blind observational audit; never reads sample truth, sample Gram or historical fit."""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
root=Path(r"D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu")
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=False)
base=root/"work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1"
f=base/"guard_filon_correction_01/data.npz"; g=base/"postproduction_final_01/recovery_guard/data.npz"
hashfile=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
sha=hashfile(f); expected=json.loads((f.parent/"report.json").read_text())["data_sha256"]
if sha!=expected: raise ValueError("primary hash mismatch")
with np.load(f) as a, np.load(g) as b:
 freq=np.fft.rfftfreq(200000,80e-9); wave=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0)
 y=a['ratio_8x'].copy(); old=b['ratio_phase_calibrated_4x'].copy(); mask=a['mask_8x'] & b['reference_mask'] & np.isfinite(y) & np.isfinite(old)
 S=a['sample_spectrum_8x']; R=a['reference_spectrum_8x']; direct=np.real(S*np.conj(R))/np.where(abs(R)>0,abs(R)**2,1)
 closure=float(np.max(np.abs((direct-y)[a['mask_8x']])))
 fft_err=float(np.max(np.abs(np.fft.rfft(a['reference_ac_8x'][:,:-1],axis=1)-R)))
 stats={}; periods={}; fig,ax=plt.subplots(2,1,figsize=(12,8),constrained_layout=True)
 for i in range(5):
  for label,low,high in [('full',200,600),('trim',220,598)]:
   m=mask[i]&(wave>=low)&(wave<=high); diff=(y-old)[i,m]
   stats[f'{label}_{i}']={'n':int(m.sum()),'rms':float(np.sqrt(np.mean(diff**2))),'max_abs':float(np.max(np.abs(diff)))}
   inds=np.flatnonzero(m); # valid frequency samples must be contiguous for FFT period scan
   if len(inds)<100 or np.any(np.diff(inds)!=1): continue
   v=y[i,inds]; x=np.linspace(-1,1,len(v)); v=(v-np.polyval(np.polyfit(x,v,3),x))*np.hanning(len(v))
   nfft=2**int(np.ceil(np.log2(len(v)*16))); transform=np.abs(np.fft.rfft(v,nfft)); opd=np.fft.rfftfreq(nfft,d=62.5); L=opd*5e5
   selected=np.flatnonzero((L>=95)&(L<=105)); peaks,_=find_peaks(transform[selected]); cand=selected[peaks]; cand=cand[np.argsort(transform[cand])[::-1]][:5]
   periods[f'{label}_{i}']=[{'apparent_gap_um':float(L[j]),'amplitude':float(transform[j])} for j in cand]
  m=mask[i]&(wave>=200)&(wave<=600); ix=np.flatnonzero(m)[::12]; ax[0].plot(wave[ix],y[i,ix],label=f'ROI {i}',lw=.7); ax[1].plot(wave[ix],(y-old)[i,ix],label=f'ROI {i}',lw=.7)
 ax[0].set_ylabel('PEC phase-projected ratio');ax[1].set_ylabel('8x corrected - 4x archive');ax[1].set_xlabel('Wavelength (nm)');ax[0].legend(ncol=5);ax[1].axhline(0,color='k',lw=.5);fig.savefig(out/'observations_and_grid_difference.png',dpi=180);plt.close(fig)
 np.savez_compressed(out/'audit_arrays.npz',frequency_m_inv=freq,wavelength_nm=wave,ratio_8x=y,ratio_4x_archive=old,common_mask=mask)
 result={'input_sha256':{'primary':sha,'primary_report_expected':expected,'archive':hashfile(g)},'rfft_frequency_step_m_inv':62.5,'fft_reference_max_abs_closure':fft_err,'ratio_max_abs_closure':closure,'grid_differences':stats,'period_scan':periods,'period_scan_warning':'Apparent OPD/2 peaks, not seven-parameter recovered gap; no correction for optical geometry or model mismatch.','blind_policy':'No truth/config, sample Gram, source parameters or previous fit read.'}
 (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps(result,ensure_ascii=False,indent=2))
