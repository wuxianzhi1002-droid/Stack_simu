"""Human-readable compressed CSV exports from saved stage-2 NPZ arrays."""
from pathlib import Path
import gzip,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';O=R/'csv_exports_01'
if O.exists():raise FileExistsError(O)
raw=np.load(R/'raw_spectrum_fullband_01/data.npz');z=np.load(R/'recovery_guard/data.npz');O.mkdir();w=raw['wavelength_nm'];arr=np.column_stack([w,raw['source_qe_nominal_normalized'],raw['sample_arm_a'],raw['reference_arm_a'],raw['sample_over_pec_arm_a']]);head=['wavelength_nm','nominal_source_qe_normalized']+[f'sample_arm_a_roi{i}' for i in range(5)]+[f'pec_arm_a_roi{i}' for i in range(5)]+[f'raw_arm_a_ratio_roi{i}' for i in range(5)]
with gzip.open(O/'raw_arm_a.csv.gz','wt',encoding='utf8',newline='') as f:np.savetxt(f,arr,delimiter=',',header=','.join(head),comments='',fmt='%.12g')
freq=z['rfft_frequency_m_inv'];lam=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);sel=(lam>=200)&(lam<=600);order=np.argsort(lam[sel]);arr=np.column_stack([lam[sel][order],abs(z['sample_spectrum_4x'][:,sel][:,order]).T,abs(z['reference_spectrum_4x'][:,sel][:,order]).T,z['ratio_phase_calibrated_4x'][:,sel][:,order].T,z['reference_mask'][:,sel][:,order].T]);head=['wavelength_nm']+[f'sample_fft_amplitude_roi{i}' for i in range(5)]+[f'pec_fft_amplitude_roi{i}' for i in range(5)]+[f'phase_projected_ratio_roi{i}' for i in range(5)]+[f'reference_valid_roi{i}' for i in range(5)]
with gzip.open(O/'guard_fft.csv.gz','wt',encoding='utf8',newline='') as f:np.savetxt(f,arr,delimiter=',',header=','.join(head),comments='',fmt='%.12g')
arr=np.column_stack([z['opd_m'],z['sample_dc_4x'].T,z['sample_ac_4x'].T,z['reference_dc_4x'].T,z['reference_ac_4x'].T]);head=['opd_m']+sum(([f'{q}_roi{i}' for i in range(5)] for q in ('sample_dc','sample_ac','pec_dc','pec_ac')),[])
with gzip.open(O/'guard_interferograms.csv.gz','wt',encoding='utf8',newline='') as f:np.savetxt(f,arr,delimiter=',',header=','.join(head),comments='',fmt='%.12g')
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
r={'scope':'Lossless-format-intent 12 significant digits; raw sample/PEC are arm A, while FFT uses PEC phase-projected reference. Units normalized/engineering; no absolute power. NaNs are masked references. Source NPZ retains full float64 precision.','input_sha256':{'raw':sha(R/'raw_spectrum_fullband_01/data.npz'),'recovery':sha(R/'recovery_guard/data.npz')},'files':{p.name:sha(p) for p in O.iterdir() if p.is_file()}};(O/'report.json').write_text(json.dumps(r,indent=2))
