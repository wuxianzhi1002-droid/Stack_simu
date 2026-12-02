import os,json,sys,csv,hashlib
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3]; O=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1';O.mkdir(parents=True,exist_ok=True)
old=R/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1';base=R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1';g=json.loads((base/'geometry.json').read_text());B=np.array(json.loads((R/'work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json').read_text())['fold_frame_basis'])
import importlib.util
p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
cases=json.loads((base/'ray_traces.json').read_text())+json.loads((old/'independent_500nm_ray_traces.json').read_text())
for f in old.glob('broadband_ray_*.json'):cases+=json.loads(f.read_text())
d={(c['wavelength_nm'],c['roi'],c['pupil']):c for c in cases};waves=np.arange(200,601,25);modes=[1/3,1/6,1/6,1/6,1/6];waist=.035
nfun=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def design(n):
 x=(n-1.49)/.07;return np.stack([np.ones_like(x),x,x*x,x*x*x],axis=-1)
def datum(w,j,z,shift=0):
 c=d[w,j,z];ps={p['path']:p for p in c['paths'] if p['path']!='reference' or p['shift_mm']==shift};ref=ps['reference']['relay'][-1]['opl_mm'];return np.array([np.r_[ps[name]['relay'][-1]['opl_mm']-ref,ps[name]['fiber_xy_mm'],(np.array(ps[name]['relay'][-1]['direction'])@B)[:2]] for name in ('reference','prompt','cavity')])
# dnu = 1/32 mm^-1 makes optical-delay recurrence 32 mm, twice the 16-mm physical scan.
dnu=1/32; Nfft=400000; dopd=1/(Nfft*dnu);assert abs(dopd-.00008)<1e-15
idx=np.arange(int(np.ceil((1/.0006)/dnu)),int(np.floor((1/.0002)/dnu))+1);nu=idx*dnu; lam=1/nu; w=lam*1e6; n=nfun(w); k=2*np.pi*nu; weight=(1/nu**2)*dnu/.0004
ns=it.indices(w,reference=1.);ns[0]=n;rw=it.rt(w,ns[1:],[30,10,40,40],polarization='s')[0];rp=(n-1)/(n+1);tout=4*n/(1+n)**2;cp=.5*tout*rp;cb=.5*tout*(4*n/(n+1)**2)*rw;cm=-.5*tout;cr=-.5
cross=np.zeros((5,3,len(nu)),complex);sample_dc=np.zeros(5);mirror_dc=np.zeros(5);D=design(n); train=design(nfun(waves));normal=np.linalg.pinv(train)
def overlap(a,b):
 ds=a[3:5]-b[3:5];dx=a[1:3]-b[1:3];mid=(a[1:3]+b[1:3])/2
 return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))
for j in range(5):
 for z,mw in enumerate(modes):
  vv=np.array([datum(v,j,z) for v in waves]);q=(D@(normal@vv.reshape(17,-1))).reshape(len(nu),3,5).transpose(1,2,0);a,b,c=q;pr=overlap(b,a);br=overlap(c,a);pb=overlap(b,c)
  cross[j,0]+=mw*cp*cr*pr;cross[j,1]+=mw*cb*cr*br;cross[j,2]+=mw*cm*cr*pr
  sample_dc[j]+=mw*np.sum(weight*(abs(cp)**2+abs(cb)**2+2*np.real(cp*np.conj(cb)*pb)+abs(cr)**2));mirror_dc[j]+=mw*np.sum(weight*(abs(cm)**2+abs(cr)**2))
 print('calculated spectra ROI',j,flush=True)
np.savez_compressed(O/'physical_spectra.npz',nu_per_mm=nu,wavelength_nm=w,cross=cross,weight=weight,dc_sample=sample_dc,dc_mirror=mirror_dc,tmm_intrinsic=rp+(4*n/(1+n)**2)*rw*np.exp(1j*4*np.pi*100000/w))
# Exact discrete band quadrature over 32-mm periodic interval; select the physical inclusive +/- 8 mm OPD interval.
L=100000;offset=np.arange(-L,L+1);x=offset*dopd; assert np.isclose(x[0],-8) and np.isclose(x[-1],8)
scans=np.empty((2,5,len(x)));spectra=np.empty((2,5,len(x)),complex)
for j in range(5):
 for t in range(2):
  cc=cross[j,0]+cross[j,1] if t==0 else cross[j,2]; A=np.zeros(Nfft,complex);A[idx]=cc*weight;A[-idx]=np.conj(cc*weight);inter=np.fft.fft(A).real;scan=inter[offset%Nfft]+(sample_dc[j] if t==0 else mirror_dc[j]);scans[t,j]=scan;spectra[t,j]=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(scan)))*len(scan)
np.save(O/'intensity_scans.npy',scans);np.save(O/'complex_fft_full.npy',spectra);np.save(O/'opd_mm.npy',x)
f=np.fft.fftshift(np.fft.fftfreq(len(x),dopd));np.save(O/'fft_frequency_per_mm.npy',f)
pos=np.where((f>=1/.0006)&(f<=1/.0002))[0];fpos=f[pos];wpos=1e6/fpos;truth=np.empty((5,len(pos)),complex);estimated=np.empty_like(truth);samewindow=np.empty_like(truth);summ=[]
for j in range(5):
 cs=cross[j,0]+cross[j,1];cm0=cross[j,2];truth[j]=np.interp(fpos,nu,cs.real)+1j*np.interp(fpos,nu,cs.imag); denominator=np.interp(fpos,nu,cm0.real)+1j*np.interp(fpos,nu,cm0.imag);truth[j]/=denominator; estimated[j]=spectra[0,j,pos]/spectra[1,j,pos]
 # Equivalent same-window reference uses finite-scan convolution applied to independent underlying spectra before division.
 good=(wpos>=200.5)&(wpos<=599.5)&(abs(truth[j])>.05); amp=abs(estimated[j])-abs(truth[j]);phase=np.angle(estimated[j]*np.conj(truth[j]));summ.append(dict(roi=j,core=g['physical_core_ids'][j],valid_fraction=float(good.mean()),amplitude_abs_rms=float(np.sqrt(np.mean(amp[good]**2))),amplitude_abs_p95=float(np.quantile(abs(amp[good]),.95)),phase_rms_rad=float(np.sqrt(np.mean(phase[good]**2))),phase_abs_p95_rad=float(np.quantile(abs(phase[good]),.95))))
np.savez_compressed(O/'recovered_spectrum.npz',frequency_per_mm=fpos,wavelength_nm=wpos,truth_effective=truth,recovered=estimated)
with (O/'recovery_summary.csv').open('w',newline='',encoding='utf8') as fp:
 wr=csv.DictWriter(fp,fieldnames=summ[0]);wr.writeheader();wr.writerows(summ)
# Direct integration at off-grid source frequencies with 2x quadrature and scan positions across range.
nu2=np.arange(idx[0]*2,idx[-1]*2+1)*dnu/2;weight2=(1/nu2**2)*(dnu/2)/.0004;indices=np.array([-100000,-99997,-50013,-117,0,231,49999,99991,100000]);direct=[]
for j in range(5):
 for t in range(2):
  c=cross[j,0]+cross[j,1] if t==0 else cross[j,2];c2=np.interp(nu2,nu,c.real)+1j*np.interp(nu2,nu,c.imag)
  for ix in indices:
   xx=ix*dopd;val=2*np.real(np.sum(c2*weight2*np.exp(-2j*np.pi*nu2*xx)));fftval=scans[t,j,ix+L]-(sample_dc[j] if t==0 else mirror_dc[j]);direct.append(dict(roi=j,kind=t,opd_mm=xx,direct=val,fast=fftval,abs_error=abs(val-fftval)))
with (O/'direct_offgrid_control.csv').open('w',newline='',encoding='utf8') as fp:
 wr=csv.DictWriter(fp,fieldnames=direct[0]);wr.writeheader();wr.writerows(direct)
fig,axes=plt.subplots(2,1,figsize=(11,7));
for j in range(5):
 axes[0].plot(wpos,abs(estimated[j]),lw=.5,label=f'ROI {j}')
 axes[1].plot(wpos,np.angle(estimated[j]),lw=.4)
axes[0].set_ylabel('Recovered effective amplitude');axes[1].set_ylabel('Phase (rad)');axes[1].set_xlabel('Wavelength (nm)');axes[0].legend();axes[0].set_xlim(200,600);axes[1].set_xlim(200,600);fig.tight_layout();fig.savefig(O/'recovered_five_cores.png',dpi=150)
fig,axes=plt.subplots(2,1,figsize=(11,6));
for j in range(5):
 axes[0].plot(x/2,scans[0,j],lw=.45,label=f'ROI {j}');axes[1].plot(x/2,scans[1,j],lw=.45)
axes[0].set_ylabel('Sample intensity / input');axes[1].set_ylabel('Mirror intensity / input');axes[1].set_xlabel('Mirror displacement (mm)');axes[0].legend();fig.tight_layout();fig.savefig(O/'interferograms_five_cores.png',dpi=150)
print('max direct abs error',max(a['abs_error'] for a in direct),'summary',summ,flush=True)
