import json,csv
from pathlib import Path
import numpy as np
from scipy.signal import hilbert
from scipy.optimize import brentq
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';import os;P=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1'/os.environ['RF_CASE']/'full13_scan/eq_band';scan=np.load(P/'scan_13_2_mirror_path0_path1.npy',mmap_mode='r');x=np.load(P/'opd_mm.npy')/2;source=json.loads((B/'eq99x_source_budget.json').read_text());photons=source['full_band_upstream_nominal_photons_per_s']*.01;qe=.8;noise=9+.02*.01;peaks=[]
for kind in (3,4):
 envelope=abs(hilbert(np.array(scan[kind,0])));sel=abs(x)<1.;ind=np.flatnonzero(sel)[np.argmax(envelope[sel])];peaks.append(float(x[ind]))
select=np.zeros(len(x),bool)
for peak in peaks:
 center=int(np.argmin(abs(x-peak)));select[center-125:center+125]=True
T=x[select];rows=[];inputSNR=[]
for j in range(5):
 path0=np.array(scan[3,j,select]);path1=np.array(scan[4,j,select]);tt=(T-T.mean())/.01;A=np.column_stack([np.ones(len(T)),tt,path0,path1]);I=np.array(scan[0,j,select]);residual=I-(path0+path1);D=np.column_stack([np.ones(len(T)),tt]);residual=residual-D@np.linalg.lstsq(D,residual,rcond=None)[0]
 def stats(through):
  N=photons*through;var=(qe*N*I+noise)/(qe*N)**2;WA=A/np.sqrt(var[:,None]);cov=np.linalg.inv(WA.T@WA);bias=cov@A.T@(residual/var);return cov,bias,N
 for z,label in [(2,'cavity_mouth'),(3,'back_first')]:
  def eq(logt):
   v,_,_=stats(np.exp(logt));return 1/np.sqrt(v[z,z])-5
  lo,hi=-35.,5.;root=np.exp(brentq(eq,lo,hi));v,b,N=stats(root);at1,b1,N1=stats(1.);rows.append(dict(roi=j,core=[0,1,2,4,3][j],path=label,required_relative_source_throughput=root,nominal_input_photons_per_point=N1,point_electrons_at_nominal=float(qe*N1*np.max(I)),point_electrons_at_threshold=float(qe*N*np.max(I)),snr_at_nominal_unbounded=1/np.sqrt(at1[z,z]),template_bias=b[z],common_peak_mirror_mm=peaks[z-2],samples=len(T),total_exposure_s=len(T)*.01))
with (P/'matched_snr_preliminary.csv').open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
print('peaks',peaks,'samples',len(T),'worst throughput',max(r['required_relative_source_throughput'] for r in rows),'nominal max electrons',max(r['point_electrons_at_nominal'] for r in rows),flush=True)
