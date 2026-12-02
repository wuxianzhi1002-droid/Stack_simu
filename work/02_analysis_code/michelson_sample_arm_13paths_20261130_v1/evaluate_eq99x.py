import json,sys,csv,importlib.util
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];ROOTOUT=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';O=ROOTOUT/'eq99x_65536';O.mkdir(exist_ok=True);old=R/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1';B=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('frozen',B);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
cores=[0,1,2,4,3];modes=[1/3,1/6,1/6,1/6,1/6];waist=.035; data={w:json.loads((ROOTOUT/f'ray_{w}.json').read_text()) for w in (200,400,500,600)}; oldrows=list(csv.DictReader((old/'snr_v2/monochromatic_results.csv').open()));
nfun=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def physical(w):
 w=np.asarray(w);n=nfun(w);nn=it.indices(w,reference=1.);nn[0]=n;rw=it.rt(w,nn[1:],[30,10,40,40],polarization='s')[0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.empty((13,len(w)),complex);co[0]=.5*tout*r
 for j in range(1,13):co[j]=.5*tout*(4*n/(1+n)**2)*rw*(-r*rw)**(j-1)
 return co
def raydata(w,j,z):
 x=data[w][j*5+z];ref=x['reference'];p=x['paths'];return np.array([[v['opl']-ref['opl'],*v['xy'],*v['slope']] for v in p]),np.r_[0.,*ref['xy'],*ref['slope']]
def overlap(a,b,k):
 ds=a[3:5]-b[3:5];dx=a[1:3]-b[1:3];mid=(a[1:3]+b[1:3])/2
 return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))
rows=[]; contributions=[]; gram=np.zeros((4,5,13,13),complex); crosses=np.zeros((4,5,13),complex);ablation=[]
for wi,w in enumerate((200,400,500,600)):
 co=physical(np.array([w]))[:,0];k=2*np.pi/(w*1e-6)
 for j in range(5):
  for z,weight in enumerate(modes):
   p,r=raydata(w,j,z)
   for i in range(13):
    crosses[wi,j,i]+=weight*co[i]*(-.5)*overlap(p[i],r,k)
    for v in range(13):gram[wi,j,i,v]+=weight*co[i]*np.conj(co[v])*overlap(p[i],p[v],k)
  P=gram[wi,j].sum().real;C=crosses[wi,j].sum();Pr=.25;assert abs(C)**2 <= P*Pr+1e-10
  rows.append(dict(wavelength_nm=w,roi=j,physical_core=cores[j],Ps=P,Pr=Pr,C_real=C.real,C_imag=C.imag,amplitude=2*abs(C),visibility=2*abs(C)/(P+Pr),sample_interpath_power=(P-np.trace(gram[wi,j]).real)))
  for i in range(13):
   c=crosses[wi,j,i];contributions.append(dict(wavelength_nm=w,roi=j,physical_core=cores[j],order=i,individual_P=gram[wi,j,i,i].real,C_real=c.real,C_imag=c.imag,fringe_amplitude=2*abs(c)))
  oldr=next(a for a in oldrows if a['wavelength_nm']==str(w) and a['roi']==str(j) and a['case']=='sample_sum');C2=crosses[wi,j,:2].sum();P2=gram[wi,j,:2,:2].sum().real;ablation.append(dict(wavelength_nm=w,roi=j,C_abs_difference=abs(C2-complex(float(oldr['C_real']),float(oldr['C_imag']))),Ps_difference=P2-float(oldr['Ps'])))
for name,arr in [('monochromatic_13.csv',rows),('path_contributions.csv',contributions),('two_path_ablation.csv',ablation)]:
 with (O/name).open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=arr[0]);wr.writeheader();wr.writerows(arr)
np.savez_compressed(O/'monochromatic_complex_arrays.npz',gram=gram,crosses=crosses)
print('ablation max C',max(x['C_abs_difference'] for x in ablation),'Ps',max(abs(x['Ps_difference']) for x in ablation),flush=True)
# 500 nm is a held-out independent geometry check, not a fitting node.
def design(n):
 q=(n-1.49)/.07;return np.stack([np.ones_like(q),q,q*q],axis=-1)
def geom(w,roi,z):
 train=np.array([raydata(v,roi,z)[0] for v in (200,400,600)]); trainr=np.array([raydata(v,roi,z)[1] for v in (200,400,600)]);inv=np.linalg.inv(design(nfun(np.array([200.,400.,600.]))));pred=(design(nfun(w))@(inv@train.reshape(3,-1))).reshape(len(w),13,5).transpose(1,2,0);ref=(design(nfun(w))@(inv@trainr)).T;return pred,ref
err=[]
for j in range(5):
 for z in range(5):
  pr,rr=geom(np.array([500.]),j,z);a,b=raydata(500,j,z);err.append(np.max(abs(pr[:,:,0]-a),axis=0))
err=np.max(err,axis=0);print('500 held-out error',err,flush=True)
# Flat photon density in wavelength; 32768 uniform wavenumbers, normalized per total band input.
N=65536;nu=np.linspace(1/.0006,1/.0002,N,endpoint=False);dn=nu[1]-nu[0];w=1e6/nu;k=2*np.pi*nu;source=np.genfromtxt(R/'wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv',delimiter=',',names=True,encoding='utf-8-sig'); radiance=np.interp(w,source['wavelength_nm'],source['approx_spectral_radiance_mW_mm2_sr_nm']); weights=(1/nu**2)*dn*radiance*w;weights/=weights.sum();co=physical(w);allcross=np.zeros((5,13,N),complex);dc=np.zeros(5)
for j in range(5):
 for z,mw in enumerate(modes):
  p,r=geom(w,j,z)
  for i in range(13):allcross[j,i]+=mw*co[i]*(-.5)*overlap(p[i],r,k)
  S=np.sum(abs(co)**2,axis=0)
  for i in range(13):
   for t in range(i):S+=2*np.real(co[i]*np.conj(co[t])*overlap(p[i],p[t],k))
  dc[j]+=mw*np.sum((S+.25)*weights)
 print('13 path band ROI',j,flush=True)
np.savez_compressed(O/'broadband_spectral_terms.npz',nu_per_mm=nu,weight=weights,crosses=allcross,dc=dc)
# Full-band cross terms; use exact same 40nm-step two windows and 10ms/point as first-stage v2.
pad=2**20;delta=np.fft.fftshift(np.fft.fftfreq(pad,dn))/2;carrier=np.exp(-4j*np.pi*nu[0]*delta);out=[];fig,ax=plt.subplots(2,1,figsize=(10,7));t=.01;qe=.8;dark=.02;read=3.;energy=6.62607015e-34*299792458*np.log(3)/(400e-9);Nphot=2e-12*t/energy
for j in range(5):
 c=np.fft.fftshift(np.fft.fft(allcross[j]*weights,n=pad,axis=-1),axes=-1)*carrier[None,:]; mask=abs(delta)<4.;x=delta[mask];c=c[:,mask];peaks=np.array([x[np.argmax(abs(c[i]))] for i in range(13)]);grid=np.arange(np.ceil(x[0]/.00004),np.floor(x[-1]/.00004)+1)*.00004;sel=(abs(grid-peaks[0])<=.005)|(abs(grid-peaks[1])<=.005);grid=grid[sel];H=np.stack([2*np.interp(grid,x,c[i].real) for i in range(13)],axis=1); H-=H.mean(axis=0);H01=H[:,:2];G=H01.T@H01;inv=np.linalg.inv(G);bias=inv@H01.T@H[:,2:].sum(axis=1);predvar=qe*Nphot*dc[j]+dark*t+read**2
 for i in range(13):
  if i<2:
   snr=qe*Nphot/np.sqrt(predvar*inv[i,i]);out.append(dict(roi=j,physical_core=cores[j],order=i,peak_mirror_mm=peaks[i],SNR_2pW_5s=snr,bias_in_fitted_amplitude=bias[i],estimate_type='joint_0_1_fit_13_path_signal',n_points=len(grid),fullband_dc=dc[j],outside_two_window=i>1))
  else:
   # Oracle matched filter assumes all other paths and DC known, and keeps same 500 points. This is an upper bound on independent detectability.
   hi=H[:,i];snr=qe*Nphot*np.sqrt(hi@hi/predvar);out.append(dict(roi=j,physical_core=cores[j],order=i,peak_mirror_mm=peaks[i],SNR_2pW_5s=snr,bias_in_fitted_amplitude=np.nan,estimate_type='oracle_known_other_paths_same_two_windows',n_points=len(grid),fullband_dc=dc[j],outside_two_window=bool(min(abs(peaks[i]-peaks[0]),abs(peaks[i]-peaks[1]))>.005)))
 for i in range(2):
  win=abs(x-peaks[i])<.01;ax[i].plot((x[win]-peaks[i])*1000,2*c[i,win].real,label=f'ROI {j}')
 print('matched ROI',j,'snr',out[-13]['SNR_2pW_5s'],out[-12]['SNR_2pW_5s'],flush=True)
with (O/'broadband_detection_13.csv').open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=out[0]);wr.writeheader();wr.writerows(out)
for a in ax:a.set_xlabel('Mirror offset from path peak (um)');a.set_ylabel('Cross term / total input');a.grid(alpha=.2)
ax[0].set_title('Mouth');ax[1].set_title('First back return');ax[0].legend();fig.tight_layout();fig.savefig(O/'broadband_packets_13.png',dpi=150)
summary=dict(interpolation_holdout_500_max_opl_nm=float(err[0]*1e6),interpolation_holdout_max_xy_um=float(max(err[1:3])*1000),interpolation_holdout_max_slope=float(max(err[3:])),sum_weights=float(weights.sum()),qe=qe,dark_e_s=dark,read_noise_e=read,power_W_per_roi=2e-12,photons_per_point=Nphot,exposure_s_per_point=t,frequency_nodes=N,scan_step_mirror_nm=40,note='EQ-99X digitized radiance photon weighting 200-600nm; SNR under old 2pW setting is historical auxiliary only, no physical power claim. Main results are reanalysed with effective-etendue scale.')
(O/'diagnostics.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2),flush=True)
