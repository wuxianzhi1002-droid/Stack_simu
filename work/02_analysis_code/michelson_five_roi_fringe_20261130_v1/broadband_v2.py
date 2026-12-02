import json, sys, csv
from pathlib import Path
import numpy as np
from numpy.polynomial import Chebyshev
from scipy.interpolate import CubicSpline
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3]; O=ROOT/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1'; out=O/'broadband_v2'; out.mkdir(exist_ok=True)
base=ROOT/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1'; g=json.loads((base/'geometry.json').read_text()); B=np.array(json.loads((ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json').read_text())['fold_frame_basis']);
paths=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py'; import importlib.util
spec=importlib.util.spec_from_file_location('frozen',paths); it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
cases=json.loads((base/'ray_traces.json').read_text())+json.loads((O/'independent_500nm_ray_traces.json').read_text())
for f in O.glob('broadband_ray_*.json'):cases+=json.loads(f.read_text())
d={(c['wavelength_nm'],c['roi'],c['pupil']):c for c in cases}; modes=[1/3,1/6,1/6,1/6,1/6]; waves=np.arange(200,601,25); waist=.035
nfun=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def design(x):
 x=(x-1.49)/.07
 return np.stack([np.ones_like(x),x,x*x,x*x*x],axis=-1)
def fit_eval(x,y,xnew):
 return design(xnew) @ np.linalg.lstsq(design(x),y,rcond=None)[0]
def datum(w,j,z):
 ps={p['path']:p for p in d[w,j,z]['paths'] if p['path']!='reference' or p['shift_mm']==0}; ref=ps['reference']['relay'][-1]['opl_mm']; vals=[]
 for name in ('reference','prompt','cavity'):
  p=ps[name]; xy=np.array(p['fiber_xy_mm']); v=np.array(p['relay'][-1]['direction'])@B; vals.append(np.r_[p['relay'][-1]['opl_mm']-ref,xy,v[:2]])
 return np.array(vals)
# Check fit trained only on even 50nm nodes vs all odd 25nm nodes.
errs=[]
for j in range(5):
 for z in range(5):
  values=np.array([datum(w,j,z) for w in waves]); pred=fit_eval(nfun(waves[::2]),values[::2].reshape(9,-1),nfun(waves[1::2])).reshape(8,3,5); errs.append(np.max(abs(pred-values[1::2]),axis=(0,1)))
errs=np.max(errs,axis=0); print('holdout errors [OPL mm, x,y mm, sx,sy]',errs,flush=True)
# Constant spectral photon density per nm over 200-600 nm, normalized to one total photon. Each wavelength's paths interfere, wavelengths sum incoherently.
def calc(N):
 nu=np.linspace(1/.0006,1/.0002,N,endpoint=False); dnu=nu[1]-nu[0]; lam=1/nu; w=lam*1e6; n=nfun(w); weight=(1/nu**2)*dnu/(.0006-.0002); k=2*np.pi*nu
 ns=it.indices(w,reference=1.);ns[0]=n; rw=it.rt(w,ns[1:],[30,10,40,40],polarization='s')[0]; rp=(n-1)/(n+1); tout=4*n/(1+n)**2
 cp=.5*tout*rp; cb=.5*tout*(4*n/(n+1)**2)*rw; cr=-.5
 # Power in sample direct terms; analytic full-plane overlap, separately check finite core approximation.
 allC=np.zeros((5,2,N),complex); allS=np.zeros((5,N));
 def overlap(a,b):
  ds=a[3:5]-b[3:5]; dx=a[1:3]-b[1:3]; mid=(a[1:3]+b[1:3])/2
  return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))
 for j in range(5):
  for z,mw in enumerate(modes):
   vals=np.array([datum(v,j,z) for v in waves]); q=fit_eval(nfun(waves),vals.reshape(17,-1),n).reshape(N,3,5).transpose(1,2,0); r,p,b=q
   allC[j,0]+=mw*cp*cr*overlap(p,r); allC[j,1]+=mw*cb*cr*overlap(b,r)
   allS[j]+=mw*(abs(cp)**2+abs(cb)**2+2*np.real(cp*np.conj(cb)*overlap(p,b)))
 # Zero padded FFT, dx step controlled by padding, full-band DC normalized per incident photon.
 pad=2**19; delta=np.fft.fftshift(np.fft.fftfreq(pad,dnu))/2; cross=np.fft.fftshift(np.fft.fft(allC*weight,n=pad,axis=-1),axes=-1)*np.exp(-4j*np.pi*nu[0]*delta)[None,None,:]
 dc=np.sum(allS*weight,axis=1)+.25*np.sum(weight); return delta,cross,dc,float(np.sum(weight))
def metrics(delta,cross,dc):
 idx=np.where(abs(delta)<.8)[0]; x=delta[idx]; c=cross[:,:,idx]; ans=[]
 for j in range(5):
  peaks=[x[np.argmax(abs(c[j,i]))] for i in (0,1)]; select=np.zeros(len(x),bool)
  for peak in peaks:select |= abs(x-peak)<=.005 # two windows ±5 micrometres
  # Downsample to ~0.04 um mirror step, adequate for 200 nm carrier (0.1 um per fringe).
  grid=np.arange(np.ceil(x[0]/.00004),np.floor(x[-1]/.00004)+1)*.00004; selected=np.zeros(len(grid),bool)
  for peak in peaks:selected |= abs(grid-peak)<=.005
  grid=grid[selected]; H=np.array([2*np.interp(grid,x,c[j,0].real),2*np.interp(grid,x,c[j,1].real)]).T; H-=H.mean(axis=0); gram=H.T@H; inv=np.linalg.inv(gram); bg=.02*.01+9.; qe=.8
  for i,name in enumerate(('prompt','back')):
   G=1/inv[i,i]; a=25*qe*dc[j]; N=(a+np.sqrt(a*a+100*qe**2*G*bg))/(2*qe**2*G); ans.append(dict(roi=j,core=g['physical_core_ids'][j],path=name,peak_mirror_mm=peaks[i],peak_abs_C=abs(c[j,i]).max(),samples=len(grid),per_sample_t_s=.01,total_exposure_s=.01*len(grid),fullband_dc_fraction=dc[j],incident_photons_per_sample_snr5=N,inc_roi_power_W=N*6.62607015e-34*299792458*(1/.0004*1000)/.01))
 return ans
# Power above assumes mean photon energy for uniform photon density lambda = hc*ln(600/200)/(400nm); correct below.
D,C,dc,norm=calc(16384); R=metrics(D,C,dc); D2,C2,dc2,norm2=calc(32768); R2=metrics(D2,C2,dc2)
for r in R2:r['inc_roi_power_W']=r['incident_photons_per_sample_snr5']*6.62607015e-34*299792458*np.log(600/200)/(400e-9)/.01
with (out/'matched_filter.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=R2[0]);wr.writeheader();wr.writerows(R2)
np.savez_compressed(out/'broadband_arrays.npz',mirror_mm=D2,cross=C2,dc=dc2)
fig,ax=plt.subplots(2,1,figsize=(10,7)); roi=2
for i,label in enumerate(['cavity mouth','back first return']):
 for j in range(5):
  mask=abs(D2-R2[2*j+i]['peak_mirror_mm'])<.01
  ax[i].plot((D2[mask]-R2[2*j+i]['peak_mirror_mm'])*1000,2*np.real(C2[j,i,mask]),label=f'ROI {j}')
 ax[i].set_title(label+'; each curve centered at its own peak');ax[i].set_xlabel('Mirror offset from peak (um)');ax[i].set_ylabel('Cross term / total input');ax[i].grid(alpha=.25)
ax[0].legend(fontsize=7);fig.tight_layout();fig.savefig(out/'broadband_packets.png',dpi=160)
comp=[]
for a,b in zip(R,R2): comp.append({'roi':a['roi'],'path':a['path'],'peak_relative_difference':abs(a['peak_abs_C']/b['peak_abs_C']-1),'peak_shift_um':(a['peak_mirror_mm']-b['peak_mirror_mm'])*1000,'N_relative_difference':abs(a['incident_photons_per_sample_snr5']/b['incident_photons_per_sample_snr5']-1)})
summary={'source':'flat photons per nm from 200 to 600 nm, normalized integral one, explicit proxy','index_fit_order':3,'holdout_50nm_train_25nm_test_max_opl_nm':errs[0]*1e6,'max_position_um':max(errs[1:3])*1000,'max_direction_rad':max(errs[3:5]),'freq_samples':[16384,32768],'frequency_integration_weights':[norm,norm2],'comparison':comp,'full_plane_gaussian_instead_of_disk':'35 um waist, 100 um radius; approximate, check against numerical single wavelength','detector':'QE 0.8 dark 0.02 e/s read 3 e RMS, background 0','fit':'two real path templates plus DC constant, joint linear least squares, shot variance approximated from full-band DC, each t=0.01 s','rng':'none'}
(out/'verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8'); print(json.dumps(summary,indent=2),flush=True)
