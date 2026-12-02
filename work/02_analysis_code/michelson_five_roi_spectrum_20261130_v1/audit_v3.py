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
def overlap(a,b):
 ds=a[3:5]-b[3:5];dx=a[1:3]-b[1:3];mid=(a[1:3]+b[1:3])/2
 return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))

# Independent evaluation of the continuous engineering model at requested frequencies.
def evaluate(freq,j):
 global nu,w,n,k
 nu=np.asarray(freq);w=1e6/nu;n=nfun(w);k=2*np.pi*nu
 ns=it.indices(w,reference=1.);ns[0]=n
 rw=it.rt(w,ns[1:],[30,10,40,40],polarization='s')[0]
 rp=(n-1)/(n+1);tout=4*n/(1+n)**2
 cp=.5*tout*rp;cb=.5*tout*(4*n/(1+n)**2)*rw;cm=-.5*tout;cr=-.5
 D=design(n);normal=np.linalg.pinv(design(nfun(waves)))
 a1=np.zeros(len(nu),complex);a2=np.zeros_like(a1);a3=np.zeros_like(a1)
 for z,mw in enumerate(modes):
  vv=np.array([datum(v,j,z) for v in waves]);q=(D@(normal@vv.reshape(17,-1))).reshape(len(nu),3,5).transpose(1,2,0)
  ref,prompt,back=q
  a1+=mw*cp*cr*overlap(prompt,ref);a2+=mw*cb*cr*overlap(back,ref);a3+=mw*cm*cr*overlap(prompt,ref)
 return a1+a2,a3

original=np.load(O/'recovered_spectrum_v2.npz');freq=original['frequency_per_mm'];wl=1e6/freq
est=-original['recovered'] # r_cal = -1, so physical effective reflectance = - C_sample / C_mirror
truth=np.empty_like(est); rows=[]; direct=[]
# Half-grid frequencies are evaluated independently: no interpolation of the precomputed spectrum.
raw=np.load(O/'physical_spectra.npz');lo=round(raw['nu_per_mm'][0]*64);hi=round(raw['nu_per_mm'][-1]*64);fine=np.arange(lo,hi+1)/64
scan=np.load(O/'intensity_scans.npy',mmap_mode='r');x=np.load(O/'opd_mm.npy',mmap_mode='r');dc=[raw['dc_sample'],raw['dc_mirror']]
for j in range(5):
 sample,mirror=evaluate(freq,j);truth[j]=-sample/mirror
 for name,mask in [('full',np.ones(len(freq),bool)),('edges',(wl<200.5)|(wl>599.5)),('main',(wl>=200.5)&(wl<=599.5)&(abs(truth[j])>.05))]:
  da=abs(est[j])-abs(truth[j]);dp=np.angle(est[j]*np.conj(truth[j]));rows.append(dict(roi=j,core=g['physical_core_ids'][j],domain=name,count=int(mask.sum()),amp_rms=float(np.sqrt(np.mean(da[mask]**2))),amp_p95=float(np.quantile(abs(da[mask]),.95)),amp_max=float(np.max(abs(da[mask]))),phase_rms_rad=float(np.sqrt(np.mean(dp[mask]**2))),phase_p95_rad=float(np.quantile(abs(dp[mask]),.95)),phase_max_rad=float(np.max(abs(dp[mask])))))
 sample2,mirror2=evaluate(fine,j);weight2=(1/fine**2)/64/.0004
 for t,c in enumerate((sample2,mirror2)):
  for ix in (0,13,49987,99883,100000,100231,149999,199991,200000):
   val=2*np.real(np.sum(c*weight2*np.exp(-2j*np.pi*fine*x[ix])))
   oldval=scan[t,j,ix]-dc[t][j]
   direct.append(dict(roi=j,kind=('sample' if t==0 else 'mirror'),opd_mm=float(x[ix]),direct=float(val),fft=float(oldval),abs_error=float(abs(val-oldval))))
 print('independent ROI',j,flush=True)
np.savez_compressed(O/'audit_physical_reflectance.npz',frequency_per_mm=freq,wavelength_nm=wl,truth_effective=truth,recovered=est)
for fn,values in [('audit_error_domains.csv',rows),('audit_independent_quadrature.csv',direct)]:
 with (O/fn).open('w',newline='',encoding='utf8') as fp:
  writer=csv.DictWriter(fp,fieldnames=values[0]);writer.writeheader();writer.writerows(values)
fig,ax=plt.subplots(3,1,figsize=(11,9),sharex=True)
for j in range(5):
 ax[0].plot(wl,abs(truth[j]),lw=.7,label=f'ROI {j}, core {g["physical_core_ids"][j]}')
 ax[1].plot(wl,abs(est[j])-abs(truth[j]),lw=.5)
 ax[2].plot(wl,np.angle(est[j]*np.conj(truth[j])),lw=.5)
ax[0].set_ylabel('Effective reflectance amplitude');ax[1].set_ylabel('Amplitude error');ax[2].set_ylabel('Phase error (rad)');ax[2].set_xlabel('Wavelength (nm)');ax[0].legend(ncol=3);ax[2].set_xlim(200,600);fig.tight_layout();fig.savefig(O/'audit_recovery_fullband.png',dpi=180)
fig,ax=plt.subplots(2,1,figsize=(11,6),sharex=True)
for j in range(5):
 ax[0].plot(wl,abs(truth[j]),lw=.9,label=f'ROI {j} truth');ax[0].plot(wl,abs(est[j]),lw=.6,ls='--')
 ax[1].plot(wl,np.unwrap(np.angle(truth[j])),lw=.9);ax[1].plot(wl,np.unwrap(np.angle(est[j])),lw=.6,ls='--')
ax[0].set_ylabel('Amplitude');ax[1].set_ylabel('Unwrapped phase (rad)');ax[1].set_xlabel('Wavelength (nm)');ax[1].set_xlim(395,405);ax[0].legend(ncol=5);fig.tight_layout();fig.savefig(O/'audit_recovery_local.png',dpi=180)
print('max direct error',max(r['abs_error'] for r in direct),flush=True)
