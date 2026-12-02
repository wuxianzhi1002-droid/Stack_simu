import csv,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';q=np.load(O/'band_65536/broadband_spectral_terms.npz');nu=q['nu_per_mm'];weights=q['weight'];cross=q['crosses'];dc=q['dc'];dn=nu[1]-nu[0];pad=2**20;x=np.fft.fftshift(np.fft.fftfreq(pad,dn))/2;mask=abs(x)<4;x=x[mask];carrier=np.exp(-4j*np.pi*nu[0]*x);temp=[]
for j in range(5):
 c=np.fft.fftshift(np.fft.fft(cross[j]*weights,n=pad,axis=-1),axes=-1)[:,mask]*carrier[None,:];temp.append(c)
c=np.array(temp);peaks=np.array([x[np.argmax(abs(c[0,i]))] for i in range(3)]);axis=np.arange(-100000,100001)*.00004;energy=6.62607015e-34*299792458*np.log(3)/(400e-9);N=2e-12*.01/energy;res=[]
for j in range(5):
 for group,kk in [('two_window',[0,1]),('three_window',[0,1,2])]:
  sel=np.zeros(len(axis),bool)
  for z in kk:sel |= abs(axis-peaks[z])<=.005
  t=axis[sel];H=np.stack([2*np.interp(t,x,c[j,i].real) for i in range(13)],axis=1);A=np.column_stack((np.ones(len(t)),H[:,kk]));var=.8*N*(dc[j]+np.sum(H,axis=1))+.02*.01+9.;cov=np.linalg.inv(A.T@(A/var[:,None]));bias=cov@A.T@((H[:,[i for i in range(13) if i not in kk]].sum(axis=1))/var)
  for column,path in enumerate(kk,1):
   res.append(dict(roi=j,core=[0,1,2,4,3][j],windows=group,order=path,n_points=len(t),total_exposure_s=len(t)*.01,snr=.8*N/np.sqrt(cov[column,column]),fractional_bias=bias[column],variance_model='per-position poisson plus dark and read'))
with (O/'common_scan_gls.csv').open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=res[0]);wr.writeheader();wr.writerows(res)
print('two worst',min(r['snr'] for r in res if r['windows']=='two_window'),'three order2 worst',min(r['snr'] for r in res if r['windows']=='three_window' and r['order']==2),'max abs bias',max(abs(r['fractional_bias']) for r in res),flush=True)
