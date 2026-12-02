import json,csv
from pathlib import Path
import numpy as np
from scipy.signal import hilbert
from scipy.optimize import brentq
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';base=B/'wedge/full13_scan';cases=['wedge','parallel_aligned'];scans={c:np.load(B/c/'full13_scan/eq_band/scan_13_2_mirror_path0_path1.npy',mmap_mode='r') for c in cases};x=np.load(base/'eq_band/opd_mm.npy')/2;src=json.loads((R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/eq99x_source_budget.json').read_text());N0=src['full_band_upstream_nominal_photons_per_s']*.01;qe=.8;readvar=9+.02*.01;peaks=[]
for kind in (3,4):
 a=abs(hilbert(np.array(scans['wedge'][kind,0])));idx=np.flatnonzero(abs(x)<1)[np.argmax(a[abs(x)<1])];peaks.append(x[idx])
sel=np.zeros(len(x),bool)
for peak in peaks:
 i=np.argmin(abs(x-peak));sel[i-125:i+125]=True
T=x[sel];rows=[];peakmax=0;case_peak={}
for case in cases:
 scan=scans[case];case_peak[case]=max(float(np.max(scan[t,j])) for t in range(3) for j in range(5));peakmax=max(peakmax,case_peak[case])
 for j in range(5):
  p0=np.asarray(scan[3,j,sel]);p1=np.asarray(scan[4,j,sel]);tt=(T-T.mean())/.01;M=np.column_stack([np.ones(len(T)),tt,p0,p1]);I=np.asarray(scan[0,j,sel]);res=I-p0-p1;A=M[:,:2];res-=A@np.linalg.lstsq(A,res,rcond=None)[0]
  def stat(k):
   Q=qe*N0*k;var=(Q*I+readvar)/Q**2;cov=np.linalg.inv((M/np.sqrt(var[:,None])).T@(M/np.sqrt(var[:,None])));bias=cov@M.T@(res/var);return cov,bias
  for idx,label in [(2,'cavity'),(3,'first')]:
   k=np.exp(brentq(lambda log:1/np.sqrt(stat(np.exp(log))[0][idx,idx])-5,-35.,5.));cov,bias=stat(k);rows.append(dict(case=case,roi=j,core=[0,1,2,4,3][j],path=label,required_T=k,template_bias=bias[idx],SNR_at_T_1e6=1/np.sqrt(stat(1e-6)[0][idx,idx])))
upper=50000/(qe*N0*peakmax);d={'peak_positions_mm':[float(x) for x in peaks],'same_mirror_points':500,'per_point_s':.01,'assumed_common_T_for_50000e_upper':upper,'per_case_lower_T':{c:max(r['required_T'] for r in rows if r['case']==c) for c in cases},'per_case_50000e_upper_T':{c:50000/(qe*N0*case_peak[c]) for c in cases},'spectral_noise_limitation':'linearized complex ratio noise fails near weak or noise-dominated standard denominators; conditional diagnostic, not validated nonlinear detection','note':'both cases use same positions and source, maximum across all sample/two-path/standard scans; assumed 50ke linear readout, not measured'};(B/'common_workpoint_summary.json').write_text(json.dumps(d,indent=2));
with (B/'common_workpoints.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
for c in cases:
 z=np.load(B/c/'full13_scan/eq_band_dc/truth_noise_thresholds_diagnostic.npz');q=z['required_throughput_SNR5'][0];d[c+'_spectral_points_SNR5']=(q<=upper).sum(axis=1).tolist();d[c+'_spectral_points_at_own_cap']=(q<=d['per_case_50000e_upper_T'][c]).sum(axis=1).tolist();d[c+'_min_T_per_roi']=q.min(axis=1).tolist()
(B/'common_workpoint_summary.json').write_text(json.dumps(d,indent=2));print(json.dumps(d,indent=2))
