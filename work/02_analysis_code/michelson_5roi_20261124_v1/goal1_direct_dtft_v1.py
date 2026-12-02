"""Direct finite-scan DTFT via chirp-z versus zero-padded rFFT line widths."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_direct_dtft_01'
if O.exists():raise FileExistsError(O)
inputs=['goal1_line_200_01','goal1_line_00400p000_01','goal1_line_00600p000_01','goal1_angle_0055_600_01'];rows=[]
for name in inputs:
 q=R/name;rep=json.loads((q/'report.json').read_text());w=rep['wavelength_nm']
 with np.load(q/'data.npz') as z:fringe=z['fringe'].astype(float);opd=z['opd_m']
 span=.012 if w==200 else .05 if w==400 else .085;fmin=1e9/(w+span);fmax=1e9/(w-span);m=1601;freq=np.linspace(fmin,fmax,m,endpoint=False);Y=abs(ZoomFFT(len(opd),[fmin,fmax],m=m,fs=1/(opd[1]-opd[0]))(fringe,axis=0));wave=1e9/freq;idx=np.argsort(wave);wave=wave[idx];Y=Y[idx];checks=[]
 for ch in range(5):
  i=int(np.argmax(Y[:,ch]));half=Y[i,ch]/2;l=i;r=i
  while l>0 and Y[l,ch]>half:l-=1
  while r+1<len(wave) and Y[r,ch]>half:r+=1
  if l==0 or r==len(wave)-1:raise ValueError('insufficient DTFT frequency support')
  def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
  width=cut(r-1,r)-cut(l,l+1);checks.append({'channel':ch,'dtft_fwhm_nm':width,'fft_fwhm_nm':rep['rows'][ch]['fwhm_nm'],'difference_nm':width-rep['rows'][ch]['fwhm_nm']})
 rows.append({'input':name,'wavelength_nm':w,'channels':checks});print(name,max(abs(x['difference_nm']) for x in checks),flush=True)
O.mkdir();r={'scope':'Same saved finite OPD scan evaluated by an independent chirp-z frequency sampling method; no new optical model. The observation interval, rather than padding, sets resolution. Float32 saved fringe used.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
