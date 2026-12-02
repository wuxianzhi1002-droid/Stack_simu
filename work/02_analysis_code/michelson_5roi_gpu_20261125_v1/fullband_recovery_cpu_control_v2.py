"""93-node fixed-layout FTS recovery, GPU optical arrays, with holdouts and grid audit."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
cp=np; cp.asnumpy=np.asarray
class _Pool:
 def free_all_blocks(self):pass
cp.get_default_memory_pool=lambda:_Pool()
cufinufft=None
from scipy.interpolate import CubicSpline
from spectrum_core_v2 import SpectralModel
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';p=argparse.ArgumentParser();p.add_argument('--nodes',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--boundary',choices=('hard','guard'),required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1048576),b''):h.update(b)
 return h.hexdigest()
cfg=json.loads((B/'code/config.json').read_text());holds=[201.113];meta=[D/f'field_{w:.6f}.json' for w in (199.,200.,201.113,204.,209.)];assert len(meta)==5
waves=[float(x.stem.split('_')[1]) for x in meta];lookup={w:a.nodes/('wave_'+('%09.3f'%w).replace('.','p')) for w in waves};verified={}
for w,q in lookup.items():
 rep=json.loads((q/'report.json').read_text());assert rep['modes_polarizations']==50 and rep['node_sha256']==sha(q/'node.npz');verified[str(w)]=rep['node_sha256']
knots=[w for w in waves if w not in holds];assert all(h in waves for h in holds);model=SpectralModel(knots,[lookup[w]/'node.npz' for w in knots],xp=cp,nufft=cufinufft);checks=[]
for w in holds:
 pred=model.evaluate([w]);z=np.load(lookup[w]/'node.npz');v=cp.exp(1j*cp.arange(13)*float(z['phi']));actual={'sample_arm_a':cp.einsum('i,rij,j->r',v,cp.asarray(z['gram_a']),v.conj()).real,'sample_arm_b':cp.einsum('i,srij,j->sr',v,cp.asarray(z['gram_b']),v.conj()).real,'sample_cross_slow':cp.einsum('i,srij,j->sr',v,cp.asarray(z['gram_cross_slow']),v.conj()),'reference_arm_a':cp.asarray(z['reference_arm_a']),'reference_arm_b':cp.asarray(z['reference_arm_b']),'reference_cross_slow':cp.asarray(z['reference_cross_slow'])}; metrics={}
 for k,x in actual.items():
  den=cp.maximum(abs(actual['sample_arm_a' if k.startswith('sample') else 'reference_arm_a']),1e-300);e=abs(pred[k][0]-x)/den;metrics[k]=cp.asnumpy(cp.max(e,axis=0) if e.ndim==2 else e).tolist()
 ratio_actual=actual['sample_arm_a']/cp.maximum(actual['reference_arm_a'],1e-300);ratio_pred=pred['sample_arm_a'][0]/cp.maximum(pred['reference_arm_a'][0],1e-300);ratio_error=cp.asnumpy(abs(ratio_pred-ratio_actual)).tolist(); checks.append({'wavelength_nm':w,'per_channel_max_abs_over_corresponding_arm_a':metrics,'arm_a_sample_reference_ratio_absolute_error':ratio_error,'legacy_ratio_gate_2e-5_pass':max(ratio_error)<2e-5})
with np.load(D/'instrument.npz') as z:src_axis=z['internal_nm'];src_weight=z['electron_weight']
band=(200.,209.) if a.boundary=='hard' else (float(src_axis[0]),209.);reportband=(200.,204.);N=200000;step=80e-9;opd=np.arange(-100000,100001)*step;nidx=cp.asarray(np.arange(-100000,100001));W=cp.asarray(CubicSpline(model.slow,np.eye(33),axis=0)(opd));checksidx=np.array([0,15731,44983,87655,100000,111327,165119,199999,200000]);out={};metrics={};t=time.time()
for mult in (2,4):
 n=N*mult;ds=1/(n*step);sigma=np.arange(n)*ds;w=np.zeros(n);w[1:]=1e9/sigma[1:];idx=np.flatnonzero((w>=band[0])&(w<=band[1]));assert np.min(w[idx])>=src_axis[0] and np.max(w[idx])<=src_axis[-1];sm=cp.empty((33,5,len(idx)),cp.complex128);rr=cp.empty_like(sm);sa=cp.empty((5,len(idx)),cp.float64);ra=cp.empty_like(sa);sb=cp.empty((33,5,len(idx)),cp.float64);rb=cp.empty_like(sb)
 for j in range(0,len(idx),32):
  ix=idx[j:j+32];z=model.evaluate(w[ix]);sl=slice(j,j+len(ix));sm[:,:,sl]=z['sample_cross_slow'].transpose(1,2,0);rr[:,:,sl]=z['reference_cross_slow'].transpose(1,2,0);sa[:,sl]=z['sample_arm_a'].T;ra[:,sl]=z['reference_arm_a'].T;sb[:,:,sl]=z['sample_arm_b'].transpose(1,2,0);rb[:,:,sl]=z['reference_arm_b'].transpose(1,2,0)
 weight=cp.asarray((1e9/sigma[idx]**2)*np.interp(w[idx],src_axis,src_weight)/np.max(src_weight));sm*=weight;rr*=weight;sa*=weight;ra*=weight;sb*=weight;rb*=weight;mn=min(float(cp.min(x)) for x in (sa,ra,sb,rb));mx=max(float(cp.max(x)) for x in (sa,ra,sb,rb));metrics[f'negative_power_min_over_peak_{mult}x']=mn/max(mx,1e-300)
 if mn < -mx*1e-8:raise ValueError('negative interpolated arm power: '+str(mn/mx))
 for typ,cs,A,Bp in (('sample',sm,sa,sb),('reference',rr,ra,rb)):
  dc=cp.sum(A,axis=-1)[:,None]*ds+cp.einsum('ts,sr->rt',W,cp.sum(Bp,axis=-1)*ds);ac=cp.zeros((5,len(opd)),cp.float64)
  for j in range(33):
   arr=cp.zeros((5,n),cp.complex128);arr[:,idx]=cs[j];values=cp.fft.fft(arr,axis=1)[:,cp.mod(nidx,n)]*ds;ac+=2*cp.real(values)*W[:,j][None,:]
  imin=float(cp.min(dc+ac));ipeak=max(float(cp.max(dc+ac)),1e-300);metrics[f'{typ}_{mult}x_interferogram_min_over_peak']=imin/ipeak
  if imin < -ipeak*1e-8:raise ValueError('negative interferogram: '+str(imin/ipeak))
  direct=[]
  for q in checksidx:
   xc=cp.einsum('s,srf->rf',W[q],cs);direct.append(2*cp.real(cp.sum(xc*cp.exp(-2j*cp.pi*cp.asarray(sigma[idx])*opd[q])[None,:],axis=1))*ds)
  direct=cp.stack(direct,axis=1);metrics[f'{typ}_{mult}x_direct_error_over_ac_peak']=cp.asnumpy(cp.max(abs(ac[:,checksidx]-direct),axis=1)/cp.maximum(cp.max(abs(ac),axis=1),1e-300)).tolist();out[f'{typ}_dc_{mult}x']=dc;out[f'{typ}_ac_{mult}x']=ac;out[f'{typ}_spectrum_{mult}x']=cp.fft.rfft(ac[:,:-1],axis=1)
 del sm,rr,sa,ra,sb,rb;cp.get_default_memory_pool().free_all_blocks()
freq=np.fft.rfftfreq(N,step);valid=cp.asarray((freq>=1e9/reportband[1])&(freq<=1e9/reportband[0]));rs=[out[f'reference_spectrum_{m}x'] for m in (2,4)];ss=[out[f'sample_spectrum_{m}x'] for m in (2,4)];mask=valid[None,:]&(cp.abs(rs[0])>cp.max(abs(rs[0]),axis=1)[:,None]*1e-3)&(cp.abs(rs[1])>cp.max(abs(rs[1]),axis=1)[:,None]*1e-3)
for mult,S,Rf in zip((2,4),ss,rs):
 # PEC supplies the phase reference: signed real cross-projection, plus magnitude ratio for diagnosis.
 out[f'ratio_phase_calibrated_{mult}x']=cp.where(mask,cp.real(S*Rf.conj())/cp.maximum(abs(Rf)**2,1e-300),cp.nan);out[f'ratio_magnitude_{mult}x']=cp.where(mask,abs(S)/cp.maximum(abs(Rf),1e-300),cp.nan)
for typ in ('sample','reference'):
 u=out[f'{typ}_ac_2x'];v=out[f'{typ}_ac_4x'];metrics[typ+'_interferogram_grid_error_over_peak']=cp.asnumpy(cp.max(abs(u-v),axis=1)/cp.maximum(cp.max(abs(v),axis=1),1e-300)).tolist();u=abs(out[f'{typ}_spectrum_2x']);v=abs(out[f'{typ}_spectrum_4x']);metrics[typ+'_spectrum_grid_error_over_report_peak']=cp.asnumpy(cp.max(abs(u[:,valid]-v[:,valid]),axis=1)/cp.maximum(cp.max(v[:,valid],axis=1),1e-300)).tolist()
metrics['ratio_phase_grid_max_abs']=cp.asnumpy(cp.nanmax(abs(out['ratio_phase_calibrated_2x']-out['ratio_phase_calibrated_4x']),axis=1)).tolist();metrics['reference_mask_count']=cp.asnumpy(mask.sum(axis=1)).tolist();O.mkdir(parents=True);np.savez_compressed(O/'data.npz',opd_m=opd,rfft_frequency_m_inv=freq,reference_mask=cp.asnumpy(mask),**{k:cp.asnumpy(v) for k,v in out.items()});rep={'scope':'Nominal fixed engineering model with 13-path rephased Gram and incoherent GH5; source/QE nominal; no ghosts or upstream qualification. Applies no historical Gaussian ILS. Inspect all holdout and grid errors before claiming accuracy.','boundary':a.boundary,'integration_support_nm':band,'report_band_nm':reportband,'nodes_sha256':verified,'instrument_sha256':sha(D/'instrument.npz'),'holdouts':checks,'integration_metrics':metrics,'elapsed_s':time.time()-t,'backend':'NumPy float64/complex128; LOCAL SMALL BAND CONTROL ONLY','phase':'Real sample FFT projected onto conjugate independent PEC FFT, divided by PEC power; mask below 1e-3 of per-channel reference peak.'};(O/'report.json').write_text(json.dumps(rep,indent=2));print(json.dumps({k:v for k,v in rep.items() if k not in ('nodes_sha256','holdouts')},indent=2))
