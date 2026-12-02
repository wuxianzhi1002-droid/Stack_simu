import json,csv,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4';rows=[];summary=[]
for label,sc,sp in [('without_204','eq_band_diagnostic_v4','eq_band_dc_corrected_v4'),('with_204','eq_band_refined_v4','eq_band_dc_refined_v4')]:
 D=B/sp;z=np.load(D/'truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];q=z['required_throughput_SNR5'][0];F=np.load(D/'fft_complex_full.npy',mmap_mode='r');freq=np.fft.fftshift(np.fft.fftfreq(F.shape[-1],.00008));ind=np.flatnonzero((freq>=1/.0006)&(freq<=1/.0002));cap=json.loads((D/'truth_noise_diagnostics.json').read_text())['hypothetical_common_throughput_for_50000e_max'];rr=list(csv.DictReader((B/sc/'matched_snr_preliminary.csv').open()));lower=max(float(x['required_relative_source_throughput']) for x in rr);summary.append({'case':label,'lower_stage1':lower,'upper_50000e':cap,'points_snr5_by_roi':(q<=cap).sum(axis=1).tolist(),'min_T_by_roi':q.min(axis=1).tolist()})
 for j in [1,2]:
  vec=abs(np.asarray(F[2,j,ind]));band=(w>=200)&(w<=210);ii=np.flatnonzero(band)[np.argmin(vec[band])];rows.append(dict(case=label,roi=j,wavelength_nm=w[ii],standard_fft_magnitude=vec[ii],sample_fft_magnitude=abs(F[0,j,ind[ii]]),required_T=q[j,ii]))
(B/'comparison_204_summary.json').write_text(json.dumps(summary,indent=2));
with (B/'comparison_204_uv_nulls.csv').open('w',newline='',encoding='utf8') as f:
 d=csv.DictWriter(f,fieldnames=rows[0]);d.writeheader();d.writerows(rows)
print(json.dumps(summary,indent=2));print(rows)
