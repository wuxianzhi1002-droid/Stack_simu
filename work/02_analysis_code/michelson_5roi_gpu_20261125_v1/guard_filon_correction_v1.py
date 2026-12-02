"""Linear-Filon frequency quadrature on saved FFT sums plus clipped true boundary strips."""
import json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import quad_vec
from spectrum_core_v2 import SpectralModel,ROOT,D,B
R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';F=R/'postproduction_final_01';NODES=R/'collected_production_01/nodes';O=R/'guard_filon_correction_01'
if O.exists():raise FileExistsError(O)
cfg=json.loads((B/'code/config.json').read_text());waves=sorted(float(x.stem.split('_')[1]) for x in D.glob('field_*.json'));knots=[w for w in waves if w not in cfg['native_holdout_nm']];model=SpectralModel(knots,[NODES/('wave_'+('%09.3f'%w).replace('.','p'))/'node.npz' for w in knots]);inst=np.load(D/'instrument.npz');axis=inst['internal_nm'];src=inst['electron_weight'];lo=1e9/axis[-1];hi=1e9/axis[0];N=200000;step=80e-9;opd=np.arange(-100000,100001)*step;W=CubicSpline(model.slow,np.eye(33),axis=0)(opd);q,ww=np.polynomial.legendre.leggauss(8);out={'opd_m':opd};meta={};start=time.time()
def gl(a,b):return (a+b)/2+(b-a)/2*q,(b-a)/2*ww
def evaluate(sig):
 wave=1e9/np.asarray(sig);assert np.min(wave)>=axis[0]-1e-10 and np.max(wave)<=axis[-1]+1e-10;v=model.evaluate(wave);weight=(1e9/np.asarray(sig)**2)*np.interp(wave,axis,src)/np.max(src);return {k:x*weight.reshape((-1,)+(1,)*(x.ndim-1)) for k,x in v.items()}
def add_group(ac,dc,kind,sigs,weights,vals,shape=None):
 for j,(sig,wt) in enumerate(zip(sigs,weights)):
  scale=wt if shape is None else wt*shape[j];cross=W@vals[kind+'_cross_slow'][j];slowdc=W@vals[kind+'_arm_b'][j];phase=np.exp(-2j*np.pi*sig*opd);ac+=2*scale*np.real(cross*phase[:,None]).T;dc+=scale*(vals[kind+'_arm_a'][j][:,None]+slowdc.T)
# Independent constant/linear analytic integral sanity over finite interval, nine OPDs.
test=[]
for t in (0.,1e-5,1e-3,.008):
 a=1.25;b=2.8;g=.3+.2j;h=.1-.04j;x,wx=gl(a,b);got=np.sum(wx*(g+h*x)*np.exp(-2j*np.pi*x*t));ref=quad_vec(lambda s:(g+h*s)*np.exp(-2j*np.pi*s*t),a,b,epsabs=1e-13,epsrel=1e-13)[0];test.append(float(abs(got-ref)/abs(ref)))
if max(test)>1e-12:raise ValueError('Gauss strip integration failed')
for mult,folder in ((2,'recovery_guard'),(4,'recovery_guard'),(8,'grid_guard_4x8x_01')):
 z=np.load(F/folder/'data.npz');ds=1/(N*mult*step);first=np.ceil(lo/ds)*ds;last=np.floor(hi/ds)*ds;# interior FFT sum is extended with one triangular hat beyond each endpoint
 for kind in ('sample','reference'):
  ac=z[f'{kind}_ac_{mult}x']*np.sinc(opd*ds)[None,:]**2;dc=z[f'{kind}_dc_{mult}x'].copy();ends=evaluate([first,last])
  # Remove virtual outside-support hats, whose endpoint field is fixed.
  for side,ctr,vindex in (('lower',first,0),('upper',last,1)):
   x,weight=gl(ctr-ds,ctr) if side=='lower' else gl(ctr,ctr+ds);shape=(x-(ctr-ds))/ds if side=='lower' else ((ctr+ds)-x)/ds;vals={k:np.repeat(v[vindex:vindex+1],8,axis=0) for k,v in ends.items()};add_group(ac,dc,kind,x,-weight,vals,shape)
  # Add actual clipped boundary strips; no model is evaluated outside support.
  for a,b in ((lo,first),(last,hi)):
   x,weight=gl(a,b);vals=evaluate(x);add_group(ac,dc,kind,x,weight,vals)
  out[f'{kind}_ac_{mult}x']=ac;out[f'{kind}_dc_{mult}x']=dc;out[f'{kind}_spectrum_{mult}x']=np.fft.rfft(ac[:,:-1],axis=1)
 S=out[f'sample_spectrum_{mult}x'];Ref=out[f'reference_spectrum_{mult}x'];freq=z['rfft_frequency_m_inv'];mask=(freq[None,:]>=1e9/600)&(freq[None,:]<=1e9/200)&(abs(Ref)>np.max(abs(Ref),axis=1)[:,None]*1e-3);out[f'mask_{mult}x']=mask;out[f'ratio_{mult}x']=np.divide(np.real(S*Ref.conj()),abs(Ref)**2,out=np.full_like(abs(Ref),np.nan),where=mask);meta[str(mult)]={'ds_m_inv':ds,'lower_remainder':float(first-lo),'upper_remainder':float(hi-last)}
freq=np.fft.rfftfreq(N,step);wave=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);common=out['mask_2x']&out['mask_4x']&out['mask_8x'];comparisons={}
for a,b in ((2,4),(4,8)):
 d=abs(out[f'ratio_{a}x']-out[f'ratio_{b}x']);rows=[]
 for i in range(5):
  m=common[i]&np.isfinite(d[i]);j=np.nanargmax(np.where(m,d[i],np.nan));rows.append({'channel':i,'max_abs':float(d[i,j]),'wavelength_nm':float(wave[j]),'distance_nm':float(min(wave[j]-200,600-wave[j])),'rms':float(np.sqrt(np.mean(d[i,m]**2))),'count':int(m.sum())})
 comparisons[f'{a}x_to_{b}x']=rows
out['common_mask']=common;O.mkdir();np.savez_compressed(O/'data.npz',**out);r={'scope':'Linear-Filon hat transform ds*sinc(OPD*ds)^2, explicit subtraction of fictitious outside-support hat tails, GL8 physical strips inside saved nominal source support; no geometry/source changes. FFT input retains same OPD samples. No claim about spectral-knot interpolation.','bounds_nm':[float(axis[0]),float(axis[-1])],'analytic_linear_control_relative_error':test,'weights':meta,'comparisons':comparisons,'seconds':time.time()-start,'data_sha256':hashlib.sha256((O/'data.npz').read_bytes()).hexdigest()};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
