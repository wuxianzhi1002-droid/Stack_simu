import json,csv
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';D=O/'corrected_v4';K=D/'line_controls_halfopen_v4';K.mkdir(exist_ok=True);shift=np.arange(-100000,100000)*.00004;opd=2*shift;dx=.00008;pad=2**21;freq=np.fft.fftshift(np.fft.fftfreq(pad,dx));positive=freq>0;freq=freq[positive];waves=[200,400,499,600];results=[];pairs=[];fig,axs=plt.subplots(2,2,figsize=(10,7))
def transform(v):
 inp=np.zeros(pad);n=len(v);first=(pad-n)//2;inp[first:first+n]=v;F=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(inp)))*pad;return F[positive]
def width(x,y):
 p=np.argmax(y);h=y[p]/2;il=np.flatnonzero(y[:p]<h);ir=np.flatnonzero(y[p+1:]<h)
 if not len(il) or not len(ir):return float('nan')
 i=il[-1];j=p+1+ir[0];return float(np.interp(h,[y[i],y[i+1]],[x[i],x[i+1]])-np.interp(h,[y[j],y[j-1]],[x[j],x[j-1]]))
for wi,w in enumerate(waves):
 Q=np.load(D/f'gh5_refscan_{w}.npz');z=Q['shifts_mm']/4;C=Q['cross_slow'][:,:,0];nodes=[w,w+.06] if w!=600 else [599.94,600.];k=2*np.pi/(w*1e-6);axis=1e6/freq;sel=abs(axis-w)<.25;localx=axis[sel];order=np.argsort(localx);localx=localx[order]
 for j in range(5):
  coef=np.polynomial.polynomial.polyfit(z,C[:,j],4);env=np.polynomial.polynomial.polyval(shift/4,coef);sig=2*np.real(env*np.exp(-1j*4*np.pi*shift/(w*1e-6)));F=transform(sig);amp=abs(F[sel][order]);power=amp**2;fw=abs(width(localx,amp));fp=abs(width(localx,power));results.append(dict(wavelength_nm=w,roi=j,core=[0,1,2,4,3][j],amplitude_fwhm_nm=fw,power_fwhm_nm=fp,window='rectangular, 200000 points, half-open, -8 to 7.99992 mm OPD',phase='actual slow envelope at given anchor'))
  # Equal lines and equal zero-delay phase as an explicitly controlled line-pair case.
  sig2=np.zeros_like(sig)
  for line in nodes:sig2+=2*np.real(abs(env)*np.exp(1j*np.angle(env)-1j*4*np.pi*shift/(line*1e-6)))
  F2=transform(sig2);a2=abs(F2[sel][order]);peak,_=find_peaks(a2,prominence=np.max(a2)*.08);near=[i for i in peak if abs(localx[i]-np.mean(nodes))<.06];best=sorted(near,key=lambda i:a2[i],reverse=True)[:2];best=sorted(best)
  if len(best)==2:
   left,right=best;valley=np.min(a2[left:right+1])/min(a2[left],a2[right]);spacing=localx[right]-localx[left];positions=[float(localx[left]),float(localx[right])]
  else:valley=float('nan');spacing=float('nan');positions=[]
  pairs.append(dict(wavelength_pair_nm=str(nodes),roi=j,core=[0,1,2,4,3][j],peak_wavelengths_nm=str(positions),peak_separation_nm=spacing,valley_to_smaller_peak=valley,phase_assumption='equal phase at zero delay; same measured slow envelope',separable=bool(len(best)==2 and valley<.8)))
  if j==0:
   axs.flat[wi].plot(localx,a2/a2.max(),label='two lines');axs.flat[wi].set_title(f'{nodes[0]:g} / {nodes[1]:g} nm');axs.flat[wi].grid(alpha=.2);axs.flat[wi].set_xlabel('Wavelength (nm)');axs.flat[wi].set_ylabel('Normalized amplitude')
 print('line controls',w,flush=True)
for name,rows in [('line_fwhm.csv',results),('line_pairs.csv',pairs)]:
 with (K/name).open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
fig.tight_layout();fig.savefig(K/'double_lines.png',dpi=160);print('max amplitude FWHM',max(r['amplitude_fwhm_nm'] for r in results),'pairs all',all(r['separable'] for r in pairs),flush=True)
