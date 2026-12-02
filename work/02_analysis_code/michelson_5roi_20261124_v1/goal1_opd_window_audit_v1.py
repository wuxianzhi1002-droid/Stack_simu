"""Recompute FWHM from physical truncation of stored scans, not FFT padding."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_opd_window_audit_01'
if O.exists():raise FileExistsError(O)
names=['goal1_line_00600p000_01','goal1_angle_0055_600_01'];rows=[]
for name in names:
 rep=json.loads((R/name/'report.json').read_text());wl=rep['wavelength_nm']
 with np.load(R/name/'data.npz') as z:opd=z['opd_m'].copy();fringe=z['fringe'].astype(float)
 for limit in (.004,.006,.008):
  ind=abs(opd)<=limit+1e-14;x=fringe[ind];span=.15;fm=1e9/(wl+span);fx=1e9/(wl-span);m=2001;freq=np.linspace(fm,fx,m,endpoint=False);Y=abs(ZoomFFT(len(x),[fm,fx],m=m,fs=1/80e-9)(x,axis=0));wave=1e9/freq;ii=np.argsort(wave);wave=wave[ii];Y=Y[ii];width=[]
  for ch in range(5):
   i=int(np.argmax(Y[:,ch]));half=Y[i,ch]/2;l=i;r=i
   while l>0 and Y[l,ch]>half:l-=1
   while r+1<len(wave) and Y[r,ch]>half:r+=1
   if l==0 or r==len(wave)-1:raise ValueError('frequency range too narrow')
   def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
   width.append(cut(r-1,r)-cut(l,l+1))
  rows.append({'input':name,'max_abs_opd_mm':limit*1000,'number_of_samples':int(ind.sum()),'fwhm_nm':width})
O.mkdir();r={'scope':'600nm controlled beam and pupil-edge beam, original finite scans physically truncated at 4/6/8mm; finite-scan chirp-z evaluated at dense frequencies. No claim for arbitrary field or spectral ensemble.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
