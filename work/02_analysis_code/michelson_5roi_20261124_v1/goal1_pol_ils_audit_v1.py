"""Separate-polarization finite-scan line widths using saved full-wave anchors."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_pol_ils_audit_01'
if O.exists():raise FileExistsError(O)
cases=[(200,'fiber_200_folded_mode00_16mm_01'),(400,'fiber_400_folded_02'),(600,'fiber_600_folded_mode22_16mm_01'),(600,'fiber_600_folded_mode00_16mm_01')];rows=[]
for wl,name in cases:
 with np.load(R/name/'fiber_data.npz') as z:
  opd=z['opd_m'].copy();slow=z['slow_opd_m'].copy();cross=[z['cross_slow_pol0'].copy(),z['cross_slow_pol1'].copy()]
 for pol in (0,1):
  C=CubicSpline(slow,cross[pol],axis=0)(opd);x=2*np.real(C*np.exp(-2j*np.pi*opd[:,None]/(wl*1e-9)));span=.12;lo=1e9/(wl+span);hi=1e9/(wl-span);m=1601;freq=np.linspace(lo,hi,m,endpoint=False);wave=1e9/freq;Y=abs(ZoomFFT(len(opd),[lo,hi],m=m,fs=1/80e-9)(x,axis=0));idx=np.argsort(wave);wave=wave[idx];Y=Y[idx];out=[]
  for ch in range(5):
   i=int(np.argmax(Y[:,ch]));half=Y[i,ch]/2;l=i;r=i
   while l>0 and Y[l,ch]>half:l-=1
   while r+1<len(wave) and Y[r,ch]>half:r+=1
   if l==0 or r==len(wave)-1:raise ValueError('insufficient span')
   def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
   out.append(cut(r-1,r)-cut(l,l+1))
  rows.append({'wavelength_nm':wl,'source':name,'polarization':pol,'fwhm_nm':out})
O.mkdir();r={'scope':'Separate polarizations of previously saved real-frontend single-mode full-relay scans, not the full source ensemble or calibrated physical apparatus.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
