"""400 nm angular-spectrum scalar bucket-control with corrected scan phase.
Not complete FTS or fiber-channel simulation; no coatings or real two-arm overlap.
"""
import json
from pathlib import Path
import numpy as np,finufft
from scipy.fft import fft,fftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'angle_ils_400_02';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'p0_wave_sparse_pad16_01/p0_main_400.npz') as z:E=z['fields'];x=z['x_m'];dx=x[1]-x[0]
F=np.fft.fft2(E,axes=(-2,-1));freq=np.fft.fftfreq(len(x),dx)*400e-9;qx,qy=np.meshgrid(freq,freq);r2=qx*qx+qy*qy;stop=r2<=.010**2;cos=np.sqrt(1-r2[stop]);W=np.real(F[:,0]*F[:,3].conj()-F[:,1]*F[:,2].conj())[:,stop]
N=200001;ds=80e-9;nu=1/(400e-9);m=np.arange(-(N//2),N//2+1);opd=m*ds
out={};arrays={'opd_m':opd};scans={}
for bins in (4096,16384):
 edges=np.linspace(cos.min(),cos.max(),bins+1); hist=np.array([np.histogram(cos,bins=edges,weights=w)[0] for w in W]);centers=.5*(edges[1:]+edges[:-1]);hist=hist/hist.sum(axis=1)[:,None]
 coeff=np.ascontiguousarray(hist.astype(complex));pts=np.ascontiguousarray(2*np.pi*ds*nu*centers);plan=finufft.Plan(1,(N,),n_trans=2,eps=1e-11,isign=1,dtype='complex128',nthreads=2);plan.setpts(pts);C=plan.execute(coeff)
 scans[bins]=C;arrays[f'cross_{bins}']=C
 L=next_fast_len(8*N);f=np.fft.fftshift(fftfreq(L,ds));spec=np.abs(np.fft.fftshift(fft(C,n=L,axis=-1),axes=-1));near=(f>nu-300)&(f<nu+300);ff=f[near];ss=spec[:,near];results=[]
 for v in ss:
  j=np.argmax(v);level=v[j]/2;lo=j
  while lo>0 and v[lo]>=level:lo-=1
  hi=j
  while hi<len(v)-1 and v[hi]>=level:hi+=1
  fl=np.interp(level,[v[lo],v[lo+1]],[ff[lo],ff[lo+1]]);fr=np.interp(level,[v[hi],v[hi-1]],[ff[hi],ff[hi-1]])
  results.append({'peak_wavelength_nm':float(1e9/ff[j]),'fwhm_nm':float((1/fl-1/fr)*1e9)})
 out[str(bins)]=results
np.savez_compressed(O/'angular_control.npz',**arrays)
report={'scope':'400 nm central source, saved 16x-pad P0 field, pupil NA 0.01, full-plane bucket; ideal matched arms and equal angle independent amplitudes. No actual coating, ghost, finite fiber, wavelength dependence or full system.','phase':'cos(2pi * OPD * cos(theta)/lambda) at fixed output point; OPD=2*mirror displacement','opd_samples':N,'spacing_nm':80,'spectrum_measurement':'FFT magnitude; zero padding interpolates existing transform, does not increase resolution','angular_histogram_bins':out,'max_cross_difference_4096_16384':float(np.max(abs(scans[4096]-scans[16384]))),'p0_spectral_signed_negative_weight_fraction':[float(np.sum(abs(w[w<0]))/np.sum(abs(w))) for w in W]}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
