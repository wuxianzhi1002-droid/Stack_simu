import json,sys,importlib.util,csv
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';S=O/'spectrum_v1';S.mkdir(exist_ok=True);base=R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1';old=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1';B=np.array(json.loads((R/'work/04_results_and_datasets/michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json').read_text())['fold_frame_basis']); data={w:json.loads((O/f'ray_{w}.json').read_text()) for w in (200,400,600)};oldcases=json.loads((base/'ray_traces.json').read_text());d={(x['wavelength_nm'],x['roi'],x['pupil']):x for x in oldcases};g=json.loads((base/'geometry.json').read_text());modes=[1/3,1/6,1/6,1/6,1/6];waist=.035
p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('frozen',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
nfun=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def design(n):
 x=(n-1.49)/.07;return np.stack([np.ones_like(x),x,x*x],axis=-1)
anc=np.array([200.,400.,600.]);inv=np.linalg.inv(design(nfun(anc)))
def rays(w,j,z):
 c=data[w][j*5+z];r=c['reference'];p=c['paths'];return np.array([[v['opl']-r['opl'],*v['xy'],*v['slope']] for v in p]),np.r_[0.,*r['xy'],*r['slope']]
def refval(w,j,z,sh):
 c=d[w,j,z];p=next(p for p in c['paths'] if p['path']=='reference' and p['shift_mm']==sh);return np.r_[p['relay'][-1]['opl_mm'],p['fiber_xy_mm'],(np.array(p['relay'][-1]['direction'])@B)[:2]]
def rayfit(w,j,z):
 data0=[rays(v,j,z) for v in anc];p=(design(nfun(w))@(inv@np.array([a[0] for a in data0]).reshape(3,-1))).reshape(len(w),13,5).transpose(1,2,0);r=(design(nfun(w))@(inv@np.array([a[1] for a in data0]))).T; moves=[]
 for v in anc:
  m=refval(v,j,z,-4);o=refval(v,j,z,0);p4=refval(v,j,z,4);m[0]+=8;p4[0]-=8;moves.append(np.stack(((p4-m)/2,(p4+m)/2-o)))
 shift=(design(nfun(w))@(inv@np.array(moves).reshape(3,-1))).reshape(len(w),2,5).transpose(1,2,0);return p,r,shift
def physics(w):
 n=nfun(w);ns=it.indices(w,reference=1.);ns[0]=n;rw=it.rt(w,ns[1:],[30,10,40,40],polarization='s')[0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.empty((13,len(w)),complex);co[0]=.5*tout*r
 for j in range(1,13):co[j]=.5*tout*4*n/(1+n)**2*rw*(-r*rw)**(j-1)
 return co,-.5*tout,r+4*n/(1+n)**2*rw*np.exp(1j*4*np.pi*100000/w)
def overlap(a,b,k):
 ds=a[3:5]-b[3:5];dx=a[1:3]-b[1:3];mid=(a[1:3]+b[1:3])/2
 return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))
# Every 32 mm in OPD, twice physical scan; fixed 80 nm OPD step.
dnu=1/32;Nfft=400000;dopd=.00008;idx=np.arange(int(np.ceil((1/.0006)/dnu)),int(np.floor((1/.0002)/dnu))+1);nu=idx*dnu;w=1e6/nu;k=2*np.pi*nu;weight=dnu/nu**2/.0004;co,mirror,intrinsic=physics(w);u=np.array([-1,-.5,0,.5,1.]);polyinverse=np.linalg.inv(np.vander(u,5,increasing=True));offset=np.arange(-100000,100001);x=offset*dopd;nscan=len(x);f=np.fft.fftshift(np.fft.fftfreq(nscan,dopd));positive=np.where((f>=1/.0006)&(f<=1/.0002))[0];freq=f[positive];wout=1e6/freq;co2,mir2,intrinsic2=physics(wout);dc=np.load(O/'band_65536/broadband_spectral_terms.npz')['dc'];scans=np.empty((3,5,nscan));fft=np.empty((3,5,nscan),complex);truth=np.empty((2,5,len(freq)),complex);raw=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/pm2_validation.json';check=json.loads(raw.read_text());print('motion validation',check,flush=True)
for j in range(5):
 dest=S/f'roi{j}_slow.npz'
 if dest.exists():
  dat=np.load(dest);slow=dat['slow'];truth[:,j]=dat['truth']
 else:
  slow=np.zeros((5,3,len(nu)),complex);target=np.zeros((3,len(freq)),complex)
  for z,mw in enumerate(modes):
   P,ref,shift=rayfit(w,j,z);P2,ref2,_=rayfit(wout,j,z)
   for i in range(13):
    if i<2:target[0]+=mw*co2[i]*(-.5)*overlap(P2[i],ref2,2*np.pi*freq)
    target[1]+=mw*co2[i]*(-.5)*overlap(P2[i],ref2,2*np.pi*freq)
   target[2]+=mw*mir2*(-.5)*overlap(P2[0],ref2,2*np.pi*freq)
   for h,uu in enumerate(u):
    rs=ref+shift[0]*uu+shift[1]*uu*uu
    for i in range(13):
     c=mw*co[i]*(-.5)*overlap(P[i],rs,k)
     slow[h,1]+=c
     if i<2:slow[h,0]+=c
    slow[h,2]+=mw*mirror*(-.5)*overlap(P[0],rs,k)
  truth[:,j]=-target[:2]/target[2];np.savez_compressed(dest,slow=slow,truth=truth[:,j]);print('stored slow ROI',j,flush=True)
 coeff=np.einsum('hi,iqn->hqn',polyinverse,slow)
 for typ in range(3):
  signal=np.zeros(nscan)
  for order in range(5):
   A=np.zeros(Nfft,complex);A[idx]=coeff[order,typ]*weight;A[-idx]=np.conj(A[idx]);signal+=(x/8)**order*np.fft.fft(A).real[offset%Nfft]
  bg=dc[j] if typ in (0,1) else np.sum(weight*(.25+abs(mirror)**2));scans[typ,j]=signal+bg;fft[typ,j]=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(scans[typ,j])))*nscan
 print('scan done ROI',j,flush=True)
np.save(S/'scans_13_two_mirror.npy',scans);np.save(S/'full_complex_fft.npy',fft);np.save(S/'opd_mm.npy',x);np.save(S/'frequency_per_mm.npy',f);rec=-fft[:2,:,positive].transpose(1,2,0)/fft[2,:,positive].T[None,:,:] if False else np.stack([-fft[t,:,positive].T/fft[2,:,positive].T for t in range(2)])
np.savez_compressed(S/'recovery.npz',frequency_per_mm=freq,wavelength_nm=wout,truth_r=truth,recovered_r=rec,intrinsic_tmm=intrinsic2)
print('complete shape',rec.shape,flush=True)
