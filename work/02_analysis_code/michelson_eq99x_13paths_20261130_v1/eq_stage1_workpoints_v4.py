import json,csv
from pathlib import Path
import numpy as np
from scipy.signal import hilbert
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';D=B/'corrected_v4/eq_band_diagnostic_v4';scan=np.load(D/'scan_13_2_mirror_path0_path1.npy',mmap_mode='r');x=np.load(D/'opd_mm.npy')/2;N0=json.loads((B/'eq99x_source_budget.json').read_text())['full_band_upstream_nominal_photons_per_s']*.01;qe=.8;readvar=9+.02*.01;peaks=[]
for kind in (3,4):
 env=abs(hilbert(np.array(scan[kind,0])));ind=np.flatnonzero(abs(x)<1)[np.argmax(env[abs(x)<1])];peaks.append(x[ind])
sel=np.zeros(len(x),bool)
for peak in peaks:
 c=np.argmin(abs(x-peak));sel[c-125:c+125]=True
T=x[sel];rows=[]
for factor in [6.421598191087552e-7,1e-6,3.516855813399288e-5]:
 for j in range(5):
  tt=(T-T.mean())/.01;p0=np.asarray(scan[3,j,sel]);p1=np.asarray(scan[4,j,sel]);M=np.column_stack([np.ones(len(T)),tt,p0,p1]);I=np.asarray(scan[0,j,sel]);Q=qe*N0*factor;var=(Q*I+readvar)/Q**2;cov=np.linalg.inv((M/np.sqrt(var[:,None])).T@(M/np.sqrt(var[:,None])));res=I-p0-p1;A=M[:,:2];res-=A@np.linalg.lstsq(A,res,rcond=None)[0];bias=cov@M.T@(res/var)
  rows.append(dict(throughput=factor,roi=j,core=[0,1,2,4,3][j],SNR_cavity=1/np.sqrt(cov[2,2]),SNR_first=1/np.sqrt(cov[3,3]),bias_cavity=bias[2],bias_first=bias[3],sample_window_peak_e=Q*max(I)+.02*.01,standard_full_scan_peak_e=Q*np.max(scan[2,j])+.02*.01,sample_full_scan_peak_e=Q*np.max(scan[0,j])+.02*.01))
with (D/'common_source_workpoints.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('rows',len(rows),'worst SNR T=1e-6',min(r['SNR_cavity'] for r in rows if r['throughput']==1e-6),'max detector count at T=1e-6',max(max(r['standard_full_scan_peak_e'],r['sample_full_scan_peak_e']) for r in rows if r['throughput']==1e-6))
