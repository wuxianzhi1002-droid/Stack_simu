"""Single wavelength instrument line for fixed P0 controlled beam and five fibers."""
import argparse,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);p.add_argument('--grid',type=int,default=1024);p.add_argument('--qx',type=float,default=.0055);p.add_argument('--qy',type=float,default=.0002);a=p.parse_args();O=R/a.run
if O.exists():raise FileExistsError(O)
u=(a.wavelength/1000.)**2;meta={'wavelength_nm':a.wavelength,'medium_index':float(np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320)))))};relay=FastRelay(meta,R/a.jones_run/'transfer.npz',N=a.grid,side=.016);N=a.grid;dx=.016/N;x=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(x,x);k=2*np.pi/(a.wavelength*1e-9);q=np.array([a.qx,a.qy]);qz=np.sqrt(1-np.sum(q*q));sigma=.00075;shape=np.exp(-(X*X+Y*Y)/(4*sigma*sigma))*np.exp(1j*k*(q[0]*X+q[1]*Y));shape/=np.sqrt(np.sum(abs(shape)**2)*dx**2/(2*376.730313668));slow=np.linspace(-.008,.008,5);check=np.array([-.006,-.002,.002,.006]);train=[];checks=[];t0=time.perf_counter()
for pol in (0,1):
 e=np.zeros((2,N,N),complex);e[pol]=shape;fa,fb=relay.spectral(e);aa=relay.apply(fa);pa=relay.powers(aa);p=[];c=[];pc=[];cc=[]
 for s in slow:
  bb=relay.apply(fb*np.exp(1j*k*relay.qz*s));p.append(relay.powers(bb));c.append(relay.crosses(aa,bb)*np.exp(1j*k*s))
 for s in check:
  bb=relay.apply(fb*np.exp(1j*k*relay.qz*s));pc.append(relay.powers(bb));cc.append(relay.crosses(aa,bb)*np.exp(1j*k*s))
 train.append((pa,np.array(p),np.array(c)));checks.append((np.array(pc),np.array(cc)))
pa=.5*(train[0][0]+train[1][0]);pb=.5*(train[0][1]+train[1][1]);cross=.5*(train[0][2]+train[1][2]);pcheck=.5*(checks[0][0]+checks[1][0]);ccheck=.5*(checks[0][1]+checks[1][1]);phase=lambda s:np.exp(1j*k*(1-qz)*s);fit=CubicSpline(slow,cross/phase(slow)[:,None],axis=0);pf=CubicSpline(slow,pb,axis=0);err=float(np.max(abs(fit(check)*phase(check)[:,None]-ccheck)/pa));perr=float(np.max(abs(pf(check)-pcheck)/pa));opd=np.arange(-100000,100001)*80e-9;C=fit(opd)*phase(opd)[:,None];PB=pf(opd);dc=pa+PB;fringe=2*np.real(C*np.exp(-1j*k*opd[:,None]));interferogram=dc+fringe;mod=2*abs(C)/np.maximum(dc,1e-300)
L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);Y=abs(rfft(fringe,n=L,axis=0));wave=1e9/freq[1:];Y=Y[1:];order=np.argsort(wave);wave=wave[order];Y=Y[order];rows=[]
for ch in range(5):
 ids=np.flatnonzero(abs(wave-a.wavelength)<.12);i=ids[np.argmax(Y[ids,ch])];half=Y[i,ch]/2;l=i;r=i
 while l>0 and Y[l,ch]>half:l-=1
 while r+1<len(wave) and Y[r,ch]>half:r+=1
 def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
 width=cut(r-1,r)-cut(l,l+1);rows.append({'channel':ch,'peak_nm':float(wave[i]),'center_shift_nm':float(wave[i]-a.wavelength),'fwhm_nm':width,'min_visibility':float(np.min(mod[:,ch])),'zpd_visibility':float(mod[len(opd)//2,ch]),'arm_a_at_p0_1W':float(pa[ch]),'arm_b_zpd_at_p0_1W':float(pb[2,ch])})
O.mkdir();sel=abs(wave-a.wavelength)<.15
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=interferogram.astype('float32'),dc=dc.astype('float32'),fringe=fringe.astype('float32'),visibility=mod.astype('float32'),wavelength_nm=wave[sel],spectrum=Y[sel],slow_opd_m=slow,arm_a=pa,arm_b_slow=pb,cross_slow=cross,check_opd_m=check,check_arm_b=pcheck,check_cross=ccheck)
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for chunk in iter(lambda:x.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
r={'scope':'Controlled gaussian P0 beam with fixed angular direction in angle_q and intensity sigma .75mm, 1W per polarization at P0 then equal incoherent average. Fixed real-surface vector FTS, compensation, 13mm primary stop and approximate fixed folded relay. Not the actual EQ-99X angular ensemble or real measured efficiency. No ghost or absorptive coatings. 8x FFT padding only interpolates line samples.','wavelength_nm':a.wavelength,'jones_run':a.jones_run,'jones_sha256':sha(R/a.jones_run/'transfer.npz'),'step_opd_nm':80,'max_abs_opd_mm':8,'angle_q':q.tolist(),'cross_check_max_abs_over_arm_a':err,'power_check_max_abs_over_arm_a':perr,'local_gate_0p001_pass':bool(max(err,perr)<.001),'rows':rows,'data_sha256':sha(O/'data.npz'),'seconds':time.perf_counter()-t0};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
