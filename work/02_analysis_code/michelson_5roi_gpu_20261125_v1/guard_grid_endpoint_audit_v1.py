"""Audit 2x/4x grid error by band location and full 200001-point FFT endpoint."""
import json,hashlib,csv
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';SRC=R/'recovery_guard';O=R/'guard_grid_endpoint_audit_01'
if O.exists():raise FileExistsError(O)
z=np.load(SRC/'data.npz');freq=z['rfft_frequency_m_inv'];wl=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);mask=z['reference_mask'];a=z['ratio_phase_calibrated_2x'];b=z['ratio_phase_calibrated_4x'];op=z['opd_m'];assert len(op)==200001;step=float(np.median(np.diff(op)));odd_f=np.fft.rfftfreq(len(op),step);S=np.fft.rfft(z['sample_ac_4x'],axis=1);Rr=np.fft.rfft(z['reference_ac_4x'],axis=1);oddmask=np.abs(Rr)>np.max(np.abs(Rr),axis=1)[:,None]*1e-3;ratio=np.divide(np.real(S*Rr.conj()),abs(Rr)**2,out=np.full_like(abs(Rr),np.nan),where=oddmask);rows=[]
for i in range(5):
 d=abs(a[i]-b[i]);valid=mask[i]&np.isfinite(d);j=np.nanargmax(np.where(valid,d,np.nan));r={'channel':i,'grid_max_abs':float(d[j]),'grid_max_wavelength_nm':float(wl[j]),'distance_from_200_600_edge_nm':float(min(wl[j]-200,600-wl[j])),'regions':{}}
 for margin in (0.,.15,.5,2.):
  m=valid&(wl>=200+margin)&(wl<=600-margin);r['regions'][str(margin)]={'count':int(m.sum()),'max_abs':float(np.max(d[m])),'rms':float(np.sqrt(np.mean(d[m]**2)))}
 # Compare real PEC-projected ratio on the 200000-point FFT grid after interpolating the 200001-point ratio, not its rapidly rotating complex components.
 validodd=np.isfinite(ratio[i]);interp=np.interp(freq,odd_f[validodd],ratio[i,validodd],left=np.nan,right=np.nan);both=mask[i]&np.isfinite(interp)&np.isfinite(b[i]);e=abs(interp-b[i]);j2=np.nanargmax(np.where(both,e,np.nan));r['endpoint']={'max_abs':float(e[j2]),'max_wavelength_nm':float(wl[j2]),'rms':float(np.sqrt(np.mean(e[both]**2))),'comparison':'200001 all OPD points vs 200000 half-open; real phase-projected ratio linearly interpolated between odd FFT frequencies; interpolation adds numerical error'};rows.append(r)
O.mkdir();report={'scope':'Saved guard spectrum only; 2x/4x spectral grid difference and independent all-200001-sample rFFT comparison. This checks numerical procedures, not physical resolution or wavelength interpolation accuracy.','fft_endpoint':'production used 200000 half-open OPD samples [-8mm,8mm); audit uses all 200001 including +8mm, with its own frequency grid.','rows':rows,'input_sha256':hashlib.sha256((SRC/'data.npz').read_bytes()).hexdigest()};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
