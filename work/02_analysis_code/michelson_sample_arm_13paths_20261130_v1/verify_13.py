import csv,json,sys,importlib.util
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';J=O/'band_65536'; geom=json.loads((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_text());centers=np.array(geom['fiber_centers_mm']);rays=json.loads((O/'ray_200.json').read_text());table=list(csv.DictReader((J/'monochromatic_13.csv').open()));p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
n=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));w=200.;nn=n(w);ns=it.indices([w],reference=float(nn));rw=it.rt([w],ns[1:],[30,10,40,40],polarization='s')[0][0];r=(nn-1)/(nn+1);tout=4*nn/(1+nn)**2;coef=np.r_[.5*tout*r,np.array([.5*tout*4*nn/(1+nn)**2*rw*(-r*rw)**(j-1) for j in range(1,13)])];k=2*np.pi/(w*1e-6);modes=[1/3,1/6,1/6,1/6,1/6]
checks=[]
for grid in (101,151):
 v=np.linspace(-.1,.1,grid);dx=v[1]-v[0];X,Y=np.meshgrid(v,v);mask=X*X+Y*Y<=.1**2
 for j in range(5):
  P=0.;Pr=0.;C=0j
  for z,weight in enumerate(modes):
   item=rays[j*5+z];ref=item['reference'];Xg=X+centers[j,0];Yg=Y+centers[j,1]
   def field(t):
    x,y=t['xy'];sx,sy=t['slope'];dopl=t['opl']-ref['opl'];return np.sqrt(2/np.pi)/.035*np.exp(-((Xg-x)**2+(Yg-y)**2)/.035**2)*np.exp(1j*k*(dopl+sx*(Xg-x)+sy*(Yg-y)))
   er=-.5*field(ref);es=sum(coef[i]*field(item['paths'][i]) for i in range(13));integrate=lambda a:np.sum(a[mask])*dx*dx;P+=weight*integrate(abs(es)**2).real;Pr+=weight*integrate(abs(er)**2).real;C+=weight*integrate(es*np.conj(er))
  old=next(r for r in table if r['wavelength_nm']=='200' and r['roi']==str(j));ca=complex(float(old['C_real']),float(old['C_imag']));checks.append(dict(grid=grid,roi=j,Ps_disk=P,Pr_disk=Pr,C_real=C.real,C_imag=C.imag,C_abs_difference=abs(C-ca),Ps_abs_difference=abs(P-float(old['Ps']))))
with (O/'finite_core_13_control.csv').open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=checks[0]);wr.writeheader();wr.writerows(checks)
print('core max errors',max(v['C_abs_difference'] for v in checks if v['grid']==151),max(v['Ps_abs_difference'] for v in checks if v['grid']==151),flush=True)
q=np.load(J/'broadband_spectral_terms.npz');nu=q['nu_per_mm'];weight=q['weight'];allc=q['crosses'];dc=q['dc'];dn=nu[1]-nu[0];pad=2**20;delta=np.fft.fftshift(np.fft.fftfreq(pad,dn))/2;carrier=np.exp(-4j*np.pi*nu[0]*delta);mask=abs(delta)<=4;x=delta[mask];cs=[]
for j in range(5):
 c=np.fft.fftshift(np.fft.fft(allc[j]*weight,n=pad,axis=-1),axes=-1)*carrier[None,:];cs.append(c[:,mask])
cs=np.array(cs);peaks=np.array([x[np.argmax(abs(cs[0,i]))] for i in range(2)]);grid=np.arange(np.ceil(x[0]/.00004),np.floor(x[-1]/.00004)+1)*.00004;sel=(abs(grid-peaks[0])<=.005)|(abs(grid-peaks[1])<=.005);grid=grid[sel];energy=6.62607015e-34*299792458*np.log(3)/(400e-9);photons=2e-12*.01/energy;res=[];oracle=[]
for j in range(5):
 H=np.stack([2*np.interp(grid,x,cs[j,i].real) for i in range(13)],axis=1);H-=H.mean(axis=0);A=H[:,:2];inv=np.linalg.inv(A.T@A);bias=inv@A.T@H[:,2:].sum(axis=1);var=.8*photons*dc[j]+.02*.01+9
 for i in range(2):res.append(dict(roi=j,core=[0,1,2,4,3][j],order=i,common_peaks_mm=peaks[i],samples=len(grid),snr=.8*photons/np.sqrt(var*inv[i,i]),fractional_bias=bias[i],dc=dc[j]))
 for i in range(2,13):
  peak=x[np.argmax(abs(cs[j,i]))];z=np.arange(np.ceil((peak-.005)/.00004),np.floor((peak+.005)/.00004)+1)*.00004;h=2*np.interp(z,x,cs[j,i].real);h-=h.mean();snr=.8*photons*np.sqrt(h@h/var);oracle.append(dict(roi=j,core=[0,1,2,4,3][j],order=i,peak_mm=peak,points=len(z),exposure_s=.01*len(z),oracle_snr=snr,note='single local window, all other path templates known and subtracted'))
for name,items in [('common_scan_5cores.csv',res),('higher_path_oracle_local.csv',oracle)]:
 with (O/name).open('w',newline='',encoding='utf8') as f:wr=csv.DictWriter(f,fieldnames=items[0]);wr.writeheader();wr.writerows(items)
# Store real complete 13-path intensity at physical 40 nm mirror positions, common x.
fullgrid=np.arange(-100000,100001)*.00004;full=np.empty((5,len(fullgrid)))
for j in range(5):full[j]=dc[j]+sum(2*np.interp(fullgrid,x,cs[j,i].real) for i in range(13))
np.savez_compressed(O/'fullband_13path_interferogram.npz',mirror_mm=fullgrid,intensity_per_roi=full,dc=dc)
fig,ax=plt.subplots(2,1,figsize=(12,7))
for j in range(5):
 ax[0].plot(fullgrid[::20],full[j,::20]+j*.02,label=f'ROI {j}')
 for ip in (0,1):
  ss=abs(fullgrid-peaks[ip])<.003
  ax[1].plot((fullgrid[ss]-peaks[ip])*1000,full[j,ss]+j*.02,label=f'ROI {j}, path {ip}')
ax[0].set_xlabel('Mirror position (mm)');ax[0].set_ylabel('Full-band intensity, offsets');ax[1].set_xlabel('Offset from path peak (um)');ax[1].set_ylabel('Intensity, offsets');ax[0].legend(fontsize=7);fig.tight_layout();fig.savefig(O/'fullband_13path_interferograms.png',dpi=160)
print('common min SNR',min(q['snr'] for q in res),'max bias',max(abs(q['fractional_bias']) for q in res),'higher max oracle',max(q['oracle_snr'] for q in oracle),flush=True)
