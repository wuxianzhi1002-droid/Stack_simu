from pathlib import Path
import numpy as np,csv,json
R=Path(__file__).resolve().parents[4];D=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1';O=D/'noise';a=np.load(D/'recovered_spectrum_v2.npz');F=np.load(D/'complex_fft_full_v2.npy');y=np.load(D/'intensity_scans_v2.npy');x=np.load(D/'opd_mm.npy');freq=np.fft.fftshift(np.fft.fftfreq(len(x),x[1]-x[0]));ix=np.flatnonzero((freq>=1/.0006)&(freq<=1/.0002));lam=a['wavelength_nm'];truth=a['truth_effective'];z=abs(F[:,:,ix]);N=len(x);alpha=.8*1e-12*.01/(6.62607015e-34*299792458/(400e-9))/np.log(3);read=9+.02*.01;A=np.sum(y[0],axis=1)[:,None]/(2*alpha*z[0]**2)+np.sum(y[1],axis=1)[:,None]/(2*alpha*z[1]**2);B=N*read/(2*alpha**2)*(1/z[0]**2+1/z[1]**2);req=(25*A+np.sqrt(625*A*A+100*B))/2
rows=[]
for region,m0 in [('full',np.ones(len(lam),bool)),('edge',(lam<200.5)|(lam>599.5)),('interior',(lam>=200.5)&(lam<=599.5))]:
 for roi in range(5):
  m=m0&(abs(truth[roi])>.05);v=req[roi,m];lm=lam[m];i=np.argmax(v)
  for p in (2.,200.,30000.):
   den=alpha*p*z[1,roi]/np.sqrt((alpha*p*np.sum(y[1,roi])+N*read)/2)
   rows.append(dict(region=region,roi=roi,bins=int(m.sum()),power_pW=p,ratio_coverage=float(np.mean(v<=p)),den_coverage=float(np.mean(den[m]>=5)),required_worst_pW=float(v[i]),worst_wavelength_nm=float(lm[i])))
with (O/'full_band_coverage.csv').open('w',newline='',encoding='utf8') as fp:
 w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(json.dumps(rows,indent=2))
