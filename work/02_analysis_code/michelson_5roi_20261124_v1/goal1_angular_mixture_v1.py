"""Stress incoherent angular mixture: equal central-core arm-A contributions."""
import json
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_angular_mixture_01'
if O.exists():raise FileExistsError(O)
cases=[(200,'goal1_line_200_01','goal1_angle_0055_200_01'),(400,'goal1_line_00400p000_01','goal1_angle_0055_400_01'),(600,'goal1_line_00600p000_01','goal1_angle_0055_600_01')];rows=[]
for wl,a,b in cases:
 ra=json.loads((R/a/'report.json').read_text());rb=json.loads((R/b/'report.json').read_text());scale=ra['rows'][0]['arm_a_at_p0_1W']/rb['rows'][0]['arm_a_at_p0_1W'];
 with np.load(R/a/'data.npz') as z:opd=z['opd_m'].copy();fa=z['fringe'].astype(float);ia=z['interferogram'].astype(float)
 with np.load(R/b/'data.npz') as z:fb=z['fringe'].astype(float);ib=z['interferogram'].astype(float)
 x=(fa+scale*fb)/(1+scale);I=(ia+scale*ib)/(1+scale);span=.13;fmin=1e9/(wl+span);fmax=1e9/(wl-span);m=1601;f=np.linspace(fmin,fmax,m,endpoint=False);Y=abs(ZoomFFT(len(opd),[fmin,fmax],m=m,fs=1/80e-9)(x,axis=0));w=1e9/f;ix=np.argsort(w);w=w[ix];Y=Y[ix];channels=[]
 for ch in range(5):
  i=int(np.argmax(Y[:,ch]));half=Y[i,ch]/2;l=i;r=i
  while l>0 and Y[l,ch]>half:l-=1
  while r+1<len(w) and Y[r,ch]>half:r+=1
  if l==0 or r==len(w)-1:raise ValueError('range too narrow')
  def cut(i,j):return float(w[i]+(half-Y[i,ch])*(w[j]-w[i])/(Y[j,ch]-Y[i,ch]))
  channels.append({'channel':ch,'fwhm_nm':cut(r-1,r)-cut(l,l+1),'peak_nm':float(w[i]),'relative_shift_nm':float(w[i]-wl)})
 rows.append({'wavelength_nm':wl,'source_runs':[a,b],'ratio_of_edge_to_center_input_power':scale,'channels':channels})
O.mkdir();r={'scope':'Two independent incoherent controlled P0 angular modes (2.5mrad and 5.5mrad x); at each wavelength the input power ratio is chosen ONCE to equalize arm-A flux in the central fiber, then used identically for all five fibers. The ratio varies across independent stress experiments, not a broadband source model or re-alignment. No actual source weighting, ghost or hardware qualification.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
