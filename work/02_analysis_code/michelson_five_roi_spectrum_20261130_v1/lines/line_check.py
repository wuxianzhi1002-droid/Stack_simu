import csv,json,sys
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.signal import find_peaks
from scipy.optimize import brentq
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt

R=Path(__file__).resolve().parents[4]
O=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/lines';O.mkdir(parents=True,exist_ok=True)
# Reuse only the input definitions from the existing model; the sample stack is not used.
source=(Path(__file__).parent.parent/'scan_motion_v2.py').read_text(encoding='utf8').split('# An achromatic mechanical correction')[0]
source='\n'.join(line for line in source.splitlines() if not line.startswith('p=R/'))
own_file=__file__
__file__=str(Path(own_file).parent.parent/'scan_motion_v2.py')
exec(compile(source,__file__,'exec'))
__file__=own_file
# exec changes R and O to the parent model paths: restore the output directory.
R=Path(__file__).resolve().parents[4];O=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1/lines'
anchors=np.array([200,400,600]); sh=np.array([-1,-.5,0,.5,1.]); pi=np.linalg.inv(np.vander(sh,5,increasing=True))
fitn=lambda n:np.stack([np.ones_like(n),(n-1.49)/.07,((n-1.49)/.07)**2],axis=-1)
train=np.linalg.pinv(design(nfun(waves))); motionfit=np.linalg.pinv(fitn(nfun(anchors)))
def refvalues(w,j,z,s):
 c=d[w,j,z];p=next(p for p in c['paths'] if p['path']=='reference' and p['shift_mm']==s)
 return np.r_[p['relay'][-1]['opl_mm'],p['fiber_xy_mm'],(np.array(p['relay'][-1]['direction'])@B)[:2]]
def coeff(w,j):
 n=nfun(np.array([w]));k=2*np.pi*1e6/w;out=np.zeros(5,complex)
 for z,m in enumerate(modes):
  vv=np.array([datum(v,j,z) for v in waves]);q=(design(n)@(train@vv.reshape(17,-1))).reshape(3,5);r,p=q[:2]
  moves=[]
  for v in anchors:
   a=refvalues(v,j,z,0);b=refvalues(v,j,z,-4);c=refvalues(v,j,z,4);b[0]+=8;c[0]-=8;moves.append(np.stack(((c-b)/2,(c+b)/2-a)))
  motion=(fitn(n)@(motionfit@np.array(moves).reshape(3,-1))).reshape(2,5)
  cs=[]
  for h in sh:
   b=r+motion[0]*h+motion[1]*h*h;ds=p[3:5]-b[3:5];dx=p[1:3]-b[1:3];mid=(p[1:3]+b[1:3])/2
   cs.append(np.exp(-np.sum(dx*dx)/(2*waist**2)-k*k*waist**2*np.sum(ds*ds)/8+1j*k*((p[0]-b[0])+np.sum(p[3:5]*(mid-p[1:3])-b[3:5]*(mid-b[1:3])))))
  out+=m*(pi@cs)
 return out
# Quadrature evaluates the DTFT over normalized x in [-1,1]. The inclusive discrete sum
# differs from the corresponding continuous integral only at order 1/N; tested below.
t,wt=leggauss(256);x=8*t; basis=np.array([t**i for i in range(5)])
u=np.linspace(-.30,.30,2401);M=np.exp(2j*np.pi*np.outer(u,x))@(basis*wt).T/2

def response(c):return M@c

def widths(c,w):
 a=np.abs(response(c));ip=np.argmax(a);peak=a[ip];result=[]
 for power in (1,2):
  v=(a/peak)**power;li=np.where(v[:ip]<.5)[0][-1];ri=ip+1+np.where(v[ip+1:]<.5)[0][0]
  left=np.interp(.5,v[li:li+2],u[li:li+2]);right=np.interp(.5,v[ri-1:ri+1][::-1],u[ri-1:ri+1][::-1]);f=1e6/w
  result.append((1e6/(f+left)-1e6/(f+right),left,right))
 return result,ip

def double(c1,c2,w1,w2):
 # equal incident intensities and zero relative incident cross-spectrum phase;
 # retain the physical complex instrument coefficients and their phases.
 v1=1e6/w1;v2=1e6/w2;center=(v1+v2)/2
 def ev(delta,c):
  return np.exp(2j*np.pi*np.outer(delta,x))@((c@basis)*wt)/2
 q=np.linspace(v2-.13,v1+.13,1601);a=abs(ev(q-v1,c1)+ev(q-v2,c2));peaks,_=find_peaks(a)
 # choose one peak in each half around mean frequency.
 L=peaks[q[peaks]<center];H=peaks[q[peaks]>center]
 if len(L)==0 or len(H)==0:return np.nan,np.nan,np.nan,q,a,False,np.nan
 l=L[np.argmax(a[L])];h=H[np.argmax(a[H])];val=np.min(a[l:h+1])
 # Native FFT bins, retaining only the measurement band; no zero-padding.
 df=1/(200001*.00008);qn=np.arange(int(np.ceil(max(v2-.13,1e6/600)/df)),int(np.floor(min(v1+.13,1e6/200)/df))+1)*df
 an=abs(ev(qn-v1,c1)+ev(qn-v2,c2));pn,_=find_peaks(an);ln=pn[qn[pn]<center];hn=pn[qn[pn]>center]
 # Endpoint values can be legitimate peaks of the band-limited observed spectrum.
 if len(an)>1 and an[0]>an[1]:ln=np.r_[0,ln]
 if len(an)>1 and an[-1]>an[-2]:hn=np.r_[hn,len(an)-1]
 ok=False;rn=np.nan
 if len(ln) and len(hn):
  il=ln[np.argmax(an[ln])];ih=hn[np.argmax(an[hn])]
  if ih-il>=2:
   rn=float(np.min(an[il+1:ih])/min(an[il],an[ih]));ok=rn<1
 return 1e6/q[h],1e6/q[l],val/min(a[l],a[h]),q,a,ok,rn

rows=[];cs={}
for w in np.linspace(200,600,401):
 for j in range(5):
  c=coeff(w,j);cs[w,j]=c;ww,ip=widths(c,w);rows.append(dict(wavelength_nm=w,roi=j,core=g['physical_core_ids'][j],amplitude_fwhm_nm=ww[0][0],intensity_fwhm_nm=ww[1][0],peak_shift_per_mm=u[ip],left_offset_per_mm=ww[0][1],right_offset_per_mm=ww[0][2]))
def write(name,rr):
 with (O/name).open('w',newline='',encoding='utf8') as f:
  out=csv.DictWriter(f,fieldnames=rr[0].keys());out.writeheader();out.writerows(rr)
write('single_line.csv',rows)
# 101 pairs: both wavelengths remain within [200,600] nm, including 599.94/600.
pairs=[];red=None
for w1 in np.linspace(200,599.94,101):
 w2=w1+.06
 for j in range(5):
  c1=coeff(w1,j);c2=coeff(w2,j);p1,p2,ratio,q,a,native,nratio=double(c1,c2,w1,w2)
  pairs.append(dict(line1_nm=w1,line2_nm=w2,roi=j,core=g['physical_core_ids'][j],peak_short_nm=p1,peak_long_nm=p2,valley_to_lower_peak=ratio,resolved_two_peaks=bool(np.isfinite(ratio) and ratio<1),native_grid_resolved=native,native_grid_valley_ratio=nratio))
  if abs(w2-600)<1e-8 and j==0:red=(q,a,c1,c2)
write('double_line.csv',pairs)
q,a,c1,c2=red
red_single=[abs(response(cs[600.,j])) for j in range(5)];red_single=[v/max(v) for v in red_single]
write('red_curves.csv',[dict(wavelength_nm=float(1e6/(1e6/600+v)),**{f'roi{j}_single_magnitude_normalized':float(red_single[j][ii]) for j in range(5)}) for ii,v in enumerate(u)])
write('red_doublet_curve.csv',[dict(wavelength_nm=float(1e6/v),magnitude_normalized=float(b/max(a))) for v,b in zip(q,a)])
# Compare quadrature with the exact 200001-point DTFT for a red line at nine offsets.
c=cs[600.,0];xd=np.arange(-100000,100001)*.00008;td=xd/8
checks=[]
for v in [-.3,-.125,-.0625,-.03125,0,.03125,.0625,.125,.3]:
 direct=np.mean(np.polynomial.polynomial.polyval(td,c)*np.exp(2j*np.pi*v*xd));quad=np.sum(wt*np.polynomial.polynomial.polyval(t,c)*np.exp(2j*np.pi*v*x))/2
 checks.append(dict(offset_per_mm=v,absolute_error=float(abs(direct-quad)),error_normalized_to_peak=float(abs(direct-quad)/max(abs(response(c))))))
write('discrete_dtft_check.csv',checks)
fig,ax=plt.subplots(1,2,figsize=(12,4.4));f=1e6/600.;z=1e6/(f+u)
for j in range(5):
 a=abs(response(cs[600.,j]));ax[0].plot(z-600,a/a.max(),label=f"ROI {j} / core {g['physical_core_ids'][j]}")
ax[0].axhline(.5,color='k',lw=.6);ax[0].axvline(0,color='k',lw=.5);ax[0].set(xlabel='Wavelength offset from 600 nm (nm)',ylabel='Normalized complex-spectrum magnitude',title='Single line: full response shown');ax[0].legend(fontsize=8)
q,a,c1,c2=red;ax[1].plot(1e6/q,a/a.max());ax[1].axvline(599.94,color='k',ls=':');ax[1].axvline(600,color='k',ls=':');ax[1].set(xlabel='Wavelength (nm)',ylabel='Normalized magnitude',title='Equal-input pair, ROI 0; phase = 0')
for aa in ax:aa.grid(alpha=.2)
fig.tight_layout();fig.savefig(O/'red_line_and_doublet.png',dpi=170)
print('single amplitude max',max((r['amplitude_fwhm_nm'],r['wavelength_nm'],r['roi']) for r in rows))
print('single intensity max',max((r['intensity_fwhm_nm'],r['wavelength_nm'],r['roi']) for r in rows))
print('double max valley',max((r['valley_to_lower_peak'],r['line1_nm'],r['roi']) for r in pairs if np.isfinite(r['valley_to_lower_peak'])), 'missing',sum(not r['resolved_two_peaks'] for r in pairs))
print('native unresolved',sum(not r['native_grid_resolved'] for r in pairs))
print('dtft error',max(r['error_normalized_to_peak'] for r in checks))
