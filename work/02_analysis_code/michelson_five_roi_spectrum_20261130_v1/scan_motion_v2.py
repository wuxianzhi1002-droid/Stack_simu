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

# An achromatic mechanical correction is fitted versus C79 index from physical -4, 0, +4 reference traces.
def refvalues(w,j,z,sh):
 c=d[w,j,z];p=next(p for p in c['paths'] if p['path']=='reference' and p['shift_mm']==sh);return np.r_[p['relay'][-1]['opl_mm'],p['fiber_xy_mm'],(np.array(p['relay'][-1]['direction'])@B)[:2]]
anchors=np.array([200,400,600]);fitn=lambda x:np.stack([np.ones_like(x),(x-1.49)/.07,((x-1.49)/.07)**2],axis=-1)
pm2=[]
for w in anchors:pm2+=json.loads((O/f'reference_pm2_{w}.json').read_text())
pm={(x['wavelength_nm'],x['roi'],x['pupil'],x['shift_mm']):x for x in pm2}
check=[]
for w in anchors:
 for j in range(5):
  for z in range(5):
   v0=refvalues(w,j,z,0);vm=refvalues(w,j,z,-4);vp=refvalues(w,j,z,4);vm[0]+=8;vp[0]-=8;a=(vp-vm)/2;b=(vp+vm)/2-v0
   for sh in (-2.,2.):
    p=pm[w,j,z,sh];true=np.r_[p['relay'][-1]['opl_mm']-2*sh,p['fiber_xy_mm'],(np.array(p['relay'][-1]['direction'])@B)[:2]];pred=v0+a*(sh/4)+b*(sh/4)**2;check.append(abs(true-pred))
check=np.max(check,axis=0);print('pm2 prediction max [opl mm xy mm dir]',check,flush=True)
D0=np.load(O/'physical_spectra.npz');nu=D0['nu_per_mm'];weight=D0['weight'];wav=D0['wavelength_nm'];n=nfun(wav);k=2*np.pi*nu;idx=np.rint(nu*32).astype(int);Nfft=400000;dopd=.00008
ns=it.indices(wav,reference=1.);ns[0]=n;rw=it.rt(wav,ns[1:],[30,10,40,40],polarization='s')[0];rp=(n-1)/(n+1);tout=4*n/(1+n)**2;cp=.5*tout*rp;cb=.5*tout*(4*n/(1+n)**2)*rw;cm=-.5*tout;cr=-.5
V=design(n);normal=np.linalg.pinv(design(nfun(waves)));V3=fitn(n);normal3=np.linalg.pinv(fitn(nfun(anchors)));shifts=np.array([-1,-.5,0,.5,1.]);polyinv=np.linalg.inv(np.vander(shifts,5,increasing=True));scanx=np.load(O/'opd_mm.npy');offset=np.rint(scanx/dopd).astype(int);N=len(scanx);freq=np.fft.fftshift(np.fft.fftfreq(N,dopd));pos=np.where((freq>=1/.0006)&(freq<=1/.0002))[0];baseout=np.load(O/'recovered_spectrum.npz');truth=baseout['truth_effective'];outscan=np.empty((2,5,N));outfft=np.empty((2,5,N),complex);metrics=[]
def ov(a,b):
 ds=a[3:5]-b[3:5];dx=a[1:3]-b[1:3];mid=(a[1:3]+b[1:3])/2
 return np.exp(-np.sum(dx*dx,axis=0)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds,axis=0)/8+1j*k*((a[0]-b[0])+np.sum(a[3:5]*(mid-a[1:3])-b[3:5]*(mid-b[1:3]),axis=0)))
for j in range(5):
 terms=np.zeros((5,3,len(nu)),complex)
 for z,mw in enumerate(modes):
  vv=np.array([datum(v,j,z) for v in waves]);q=(V@(normal@vv.reshape(17,-1))).reshape(len(nu),3,5).transpose(1,2,0);r,p,b=q
  moves=[]
  for w in anchors:
   v0=refvalues(w,j,z,0);vm=refvalues(w,j,z,-4);vp=refvalues(w,j,z,4);vm[0]+=8;vp[0]-=8;moves.append(np.stack(((vp-vm)/2,(vp+vm)/2-v0)))
  motion=(V3@(normal3@np.array(moves).reshape(3,-1))).reshape(len(nu),2,5).transpose(1,2,0)
  for ii,h in enumerate(shifts):
   rsh=r+motion[0]*h+motion[1]*h*h
   terms[ii,0]+=mw*cp*cr*ov(p,rsh);terms[ii,1]+=mw*cb*cr*ov(b,rsh);terms[ii,2]+=mw*cm*cr*ov(p,rsh)
 coeff=np.einsum('ai,ibn->abn',polyinv,terms)
 for typ in range(2):
  interference=np.zeros(N)
  for order in range(5):
   c=coeff[order,0]+coeff[order,1] if typ==0 else coeff[order,2];A=np.zeros(Nfft,complex);A[idx]=c*weight;A[-idx]=np.conj(c*weight);interference+=(scanx/8)**order*np.fft.fft(A).real[offset%Nfft]
  outscan[typ,j]=interference+(D0['dc_sample'][j] if typ==0 else D0['dc_mirror'][j]);outfft[typ,j]=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(outscan[typ,j])))*N
 rec=outfft[0,j,pos]/outfft[1,j,pos];mask=(1e6/freq[pos]>=200.5)&(1e6/freq[pos]<=599.5)&(abs(truth[j])>.05);da=abs(rec)-abs(truth[j]);dp=np.angle(rec*np.conj(truth[j]));metrics.append(dict(roi=j,core=g['physical_core_ids'][j],amplitude_abs_rms=float(np.sqrt(np.mean(da[mask]**2))),amplitude_abs_p95=float(np.quantile(abs(da[mask]),.95)),phase_rms_rad=float(np.sqrt(np.mean(dp[mask]**2))),phase_abs_p95_rad=float(np.quantile(abs(dp[mask]),.95))))
 print('scan correction ROI',j,flush=True)
np.save(O/'intensity_scans_v2.npy',outscan);np.save(O/'complex_fft_full_v2.npy',outfft);np.savez_compressed(O/'recovered_spectrum_v2.npz',frequency_per_mm=freq[pos],wavelength_nm=1e6/freq[pos],truth_effective=truth,recovered=outfft[0,:,pos].T/outfft[1,:,pos].T)
with (O/'recovery_summary_v2.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=metrics[0]);wr.writeheader();wr.writerows(metrics)
(O/'pm2_validation.json').write_text(json.dumps(dict(max_error_opl_nm=check[0]*1e6,max_error_position_um=max(check[1:3])*1000,max_error_direction_rad=max(check[3:5]),description='quadratic interpolation of reference ray positions and carrier-removed OPL, ¡À4mm train ¡À2mm validation'),indent=2));print(metrics,flush=True)
