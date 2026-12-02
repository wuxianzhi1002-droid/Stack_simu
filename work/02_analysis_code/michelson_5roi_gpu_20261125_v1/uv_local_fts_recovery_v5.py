"""Local UV physical node interpolation and 2x/4x sigma-grid FTS comparison."""
import json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from spectrum_core_v2 import SpectralModel
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1';O=R/'uv_local_fts_recovery_05';BASE=R/'aggregate_cpu_fullband_01';knots=[199.,200.,204.,209.]; band=(199.85402712798847,209.)
if O.exists():raise FileExistsError(O)
def folder(w):return BASE/('wave_'+('%09.3f'%w).replace('.','p'))
model=SpectralModel(knots,[folder(x)/'node.npz' for x in knots]);N=200000;opd=np.arange(-100000,100001)*80e-9;W=CubicSpline(model.slow,np.eye(33),axis=0)(opd);nidx=np.arange(-100000,100001);checks=np.array([0,15731,44983,87655,100000,111327,165119,199999,200000]);out={};errs={};t=time.time()
for mult in (2,4):
 n=N*mult;ds=1/(n*80e-9);sigma=np.arange(n)*ds;w=np.zeros(n);w[1:]=1e9/sigma[1:];idx=np.flatnonzero((w>=band[0])&(w<=band[1]));sm=np.empty((33,5,len(idx)),complex);rr=np.empty_like(sm);sa=np.empty((5,len(idx)));ra=np.empty_like(sa);sb=np.empty((33,5,len(idx)));rb=np.empty_like(sb)
 for a in range(0,len(idx),16):
  ix=idx[a:a+16];z=model.evaluate(w[ix]);sm[:,:,a:a+len(ix)]=z['sample_cross_slow'].transpose(1,2,0);rr[:,:,a:a+len(ix)]=z['reference_cross_slow'].transpose(1,2,0);sa[:,a:a+len(ix)]=z['sample_arm_a'].T;ra[:,a:a+len(ix)]=z['reference_arm_a'].T;sb[:,:,a:a+len(ix)]=z['sample_arm_b'].transpose(1,2,0);rb[:,:,a:a+len(ix)]=z['reference_arm_b'].transpose(1,2,0)
 with np.load(ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/instrument.npz') as inst: axis=inst['internal_nm']; nominal=inst['electron_weight'];
 if np.min(w[idx])<axis[0] or np.max(w[idx])>axis[-1]:raise ValueError('instrument weight out of supported wavelength range')
 weight=(1e9/sigma[idx]**2)*np.interp(w[idx],axis,nominal)/np.max(nominal);sm*=weight;rr*=weight;sa*=weight;ra*=weight;sb*=weight;rb*=weight;minpow=min(float(np.min(x)) for x in (sa,ra,sb,rb));peak=max(float(np.max(x)) for x in (sa,ra,sb,rb));
 if minpow<-peak*1e-8:raise ValueError('interpolated negative arm power '+str(minpow/peak))
 # FFT integrates the actual wavelength-dependent complex cross term, then
 # interpolates only its measured slow dependence on OPD, not the carrier.
 output={}
 for typ,cs,A,B in (('sample',sm,sa,sb),('reference',rr,ra,rb)):
  dcA=np.sum(A,axis=-1)*ds;dcB=np.sum(B,axis=-1)*ds;dc=dcA[:,None]+np.einsum('ts,sr->rt',W,dcB);ac=np.zeros((5,len(opd)))
  for j in range(33):
   arr=np.zeros((5,n),complex);arr[:,idx]=cs[j];values=np.fft.fft(arr,axis=1)[:,np.mod(nidx,n)]*ds;ac+=2*np.real(values)*W[:,j][None,:]
  I=dc+ac; signal=I[:,:-1]-dc[:,:-1];spec=np.fft.rfft(signal,axis=1);output[typ]={'dc':dc,'ac':ac,'I':I,'spectrum':spec}
  direct=[]
  for q in checks:
   xc=np.einsum('s,srf->rf',W[q],cs);direct.append(2*np.real(np.sum(xc*np.exp(-2j*np.pi*sigma[idx]*opd[q])[None,:],axis=1))*ds)
  direct=np.array(direct).T;den=np.maximum(np.max(abs(ac),axis=1),1e-300);errs[f'{typ}_{mult}x_direct_max_abs_over_ac_peak']=(np.max(abs(ac[:,checks]-direct),axis=1)/den).tolist()
 for typ in output:
  for k,a in output[typ].items():out[f'{typ}_{k}_{mult}x']=a
 out[f'freq_samples_{mult}x']=sigma[idx];errs[f'sigma_step_{mult}x']=ds;errs[f'bin_count_{mult}x']=len(idx)
# RFFT magnitudes have identical grids after cropping; report guarded ratio.
freq=np.fft.rfftfreq(N,80e-9);valid=(freq>=1e9/204.)&(freq<=1e9/200.);out['opd_m']=opd;out['rfft_frequency_m_inv']=freq;out['reference_mask']=np.zeros((5,len(freq)),bool)
for typ in ('sample','reference'):
 a=out[f'{typ}_ac_2x'];b=out[f'{typ}_ac_4x'];errs[f'{typ}_ac_grid_difference_absolute']=np.max(abs(a-b),axis=1).tolist();errs[f'{typ}_ac_grid_difference_normalized']=(np.max(abs(a-b),axis=1)/np.maximum(np.max(abs(b),axis=1),1e-300)).tolist();a=abs(out[f'{typ}_spectrum_2x']);b=abs(out[f'{typ}_spectrum_4x']);errs[f'{typ}_spectrum_grid_difference_normalized']=(np.max(abs(a-b),axis=1)/np.maximum(np.max(b,axis=1),1e-300)).tolist()
r1=abs(out['reference_spectrum_2x']);r2=abs(out['reference_spectrum_4x']);mask=valid[None,:]&(r2>np.max(r2,axis=1)[:,None]*1e-3)&(r1>np.max(r1,axis=1)[:,None]*1e-3);out['reference_mask']=mask;s1=abs(out['sample_spectrum_2x']);s2=abs(out['sample_spectrum_4x']);ratio1=np.divide(s1,r1,out=np.full_like(s1,np.nan),where=mask);ratio2=np.divide(s2,r2,out=np.full_like(s2,np.nan),where=mask);out['ratio_2x']=ratio1;out['ratio_4x']=ratio2;errs['requested_report_band_nm']=[200.,204.];
for typ in ('sample','reference'):
 a=abs(out[f'{typ}_spectrum_2x']);b=abs(out[f'{typ}_spectrum_4x']);errs[f'{typ}_target_band_spectrum_grid_difference_normalized']=(np.max(abs(a[:,valid]-b[:,valid]),axis=1)/np.maximum(np.max(b[:,valid],axis=1),1e-300)).tolist()
errs['ratio_max_abs_per_channel']=[float(np.nanmax(abs(ratio1[i]-ratio2[i]))) for i in range(5)];errs['mask_counts']=mask.sum(axis=1).tolist();O.mkdir();np.savez_compressed(O/'data.npz',**out);report={'scope':'Actual 199,200,204,209nm frozen-GH5 node based local 200–209nm FTS engineering control; independent 2x and 4x spectral integration grids, same ±8mm OPD and same physics, frozen nominal instrument electron_weight interpolated only inside its support and normalized to its maximum; 200–204nm reported; no source or absolute power calibration, no global fullband validation.','knots_nm':knots,'band_nm':band,'instrument_sha256':hashlib.sha256((ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/instrument.npz').read_bytes()).hexdigest(),'inputs_sha256':{str(x):hashlib.sha256((folder(x)/'node.npz').read_bytes()).hexdigest() for x in knots},'integration_checks':errs,'seconds':time.time()-t,'note':'Sample/reference FFT amplitudes and masked ratio are preliminary; no measured QE, detector, ghost or fullband interpolation validation.'};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
