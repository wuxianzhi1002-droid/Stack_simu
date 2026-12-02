"""Saved actual upstream modes: P0 angular support and full-relay monochromatic ILS."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_real_field_anchors_01'
if O.exists():raise FileExistsError(O)
cases=[(200,'p0_200_mode00_16mm_01','fiber_200_folded_mode00_16mm_01'),(400,'p0_400_mode22_16mm_01','fiber_400_folded_02'),(600,'p0_600_mode22_16mm_01','fiber_600_folded_mode22_16mm_01'),(600,'p0_600_mode00_16mm_01','fiber_600_folded_mode00_16mm_01')];rows=[]
for wl,p0name,fname in cases:
 with np.load(R/p0name/'p0_main_field.npz') as z:E=z['fields'][:,:2].copy();x=z['x_m'].copy()
 N=len(x);q=np.fft.fftfreq(N,x[1]-x[0])*wl*1e-9;qx,qy=np.meshgrid(q,q);qr=np.hypot(qx,qy);angular=[]
 for pol in (0,1):
  F=np.fft.fft2(E[pol],axes=(-2,-1));W=np.sum(abs(F)**2,axis=0);inside=qr<=.006;weight=W[inside];r=qr[inside];order=np.argsort(r);cdf=np.cumsum(weight[order]);r99=float(r[order[np.searchsorted(cdf,.999*cdf[-1])]]);angular.append({'incident_E2_fraction_outside_q_0p006':float(np.sum(W[~inside])/np.sum(W)),'accepted_q_99p9_percent':r99,'accepted_mean_qx':float(np.sum(W[inside]*qx[inside])/weight.sum()),'accepted_mean_qy':float(np.sum(W[inside]*qy[inside])/weight.sum())})
 with np.load(R/fname/'fiber_data.npz') as z:opd=z['opd_m'].copy();slow=z['slow_opd_m'].copy();C=.5*(z['cross_slow_pol0']+z['cross_slow_pol1']);PA=.5*(z['arm_a_W_pol0']+z['arm_a_W_pol1']);PB=.5*(z['arm_b_slow_W_pol0']+z['arm_b_slow_W_pol1'])
 C=CubicSpline(slow,C,axis=0)(opd);pb=CubicSpline(slow,PB,axis=0)(opd);mod=2*abs(C)/(PA+pb);fringe=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(wl*1e-9)));L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);wave=1e9/freq[1:];Y=abs(rfft(fringe,n=L,axis=0))[1:];idx=np.argsort(wave);wave=wave[idx];Y=Y[idx];out=[]
 for ch in range(5):
  ids=np.flatnonzero(abs(wave-wl)<.12);i=ids[np.argmax(Y[ids,ch])];half=Y[i,ch]/2;l=i;r=i
  while l>0 and Y[l,ch]>half:l-=1
  while r+1<len(wave) and Y[r,ch]>half:r+=1
  def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
  out.append({'channel':ch,'fwhm_nm':cut(r-1,r)-cut(l,l+1),'center_shift_nm':float(wave[i]-wl),'min_visibility':float(np.min(mod[:,ch])),'zpd_visibility':float(mod[len(opd)//2,ch])})
 rows.append({'wavelength_nm':wl,'p0':p0name,'full_relay':fname,'angular':angular,'channels':out})
O.mkdir();r={'scope':'Four saved actual upstream engineering-source modes, not full source ensemble. Angular weights are transverse E² on P0, filtered by the physical model q<=.006; not fiber-specific exit angular intensity. 400nm full relay uses saved 8mm P0 while angle inspection is 16mm; others 16mm. Full wave remains engineering approximations, no ghost.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
