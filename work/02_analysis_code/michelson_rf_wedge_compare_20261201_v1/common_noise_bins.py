import json,csv
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';cap=json.loads((B/'common_workpoint_summary.json').read_text())['assumed_common_T_for_50000e_upper'];rows=[]
for case in ['wedge','parallel_aligned']:
 z=np.load(B/case/'full13_scan/eq_band_dc/truth_noise_thresholds_diagnostic.npz');w=z['wavelength_nm'];req=z['required_throughput_SNR5'][0];truth=z['truth_r'][0]
 for j in range(5):
  for lo in range(200,600,5):
   m=(w>=lo)&(w<lo+5);q=req[j,m];rows.append(dict(case=case,roi=j,core=[0,1,2,4,3][j],low_nm=lo,high_nm=lo+5,fft_bins=len(q),common_T=cap,bins_above_snr5=int(np.sum(q<=cap)),median_required_T=np.median(q),p95_required_T=np.quantile(q,.95),sample_truth_below_point05=int(np.sum(abs(truth[j,m])<.05))))
with (B/'common_noise_5nm.csv').open('w',newline='',encoding='utf8') as f:
 d=csv.DictWriter(f,fieldnames=rows[0]);d.writeheader();d.writerows(rows)
print('saved',len(rows),'5nm bands; thresholds linearized near small standard')
