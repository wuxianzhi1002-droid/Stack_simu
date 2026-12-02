"""Export dense raw sampled sample/PEC arm quantities, no ILS or FFT convolution."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
cp=np;cp.asnumpy=np.asarray
cufinufft=None
from spectrum_core_v2 import SpectralModel
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';p=argparse.ArgumentParser();p.add_argument('--nodes',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1048576),b''):h.update(b)
 return h.hexdigest()
cfg=json.loads((B/'code/config.json').read_text());fields=[D/f'field_{w:.6f}.json' for w in (199.,200.,201.113,204.,209.)];assert len(fields)==5;waves=[float(f.stem.split('_')[1]) for f in fields];knots=[w for w in waves if w not in cfg['native_holdout_nm']];paths=[];h={}
for w in waves:
 q=a.nodes/('wave_'+('%09.3f'%w).replace('.','p'));rep=json.loads((q/'report.json').read_text());assert rep['modes_polarizations']==50 and rep['node_sha256']==sha(q/'node.npz');h[str(w)]=rep['node_sha256']
 if w in knots:paths.append(q/'node.npz')
model=SpectralModel(knots,paths,xp=cp,nufft=cufinufft);wave=np.linspace(200,204,2001);out={k:np.empty((len(wave),5),dtype=np.complex128 if 'cross' in k else np.float64) for k in ('sample_arm_a','sample_arm_b_zpd','sample_cross_zpd','reference_arm_a','reference_arm_b_zpd','reference_cross_zpd')};t=time.time()
for i in range(0,len(wave),32):
 v=model.evaluate(wave[i:i+32]);n=len(wave[i:i+32]);out['sample_arm_a'][i:i+n]=cp.asnumpy(v['sample_arm_a']);out['sample_arm_b_zpd'][i:i+n]=cp.asnumpy(v['sample_arm_b'][:,16,:]);out['sample_cross_zpd'][i:i+n]=cp.asnumpy(v['sample_cross_slow'][:,16,:]);out['reference_arm_a'][i:i+n]=cp.asnumpy(v['reference_arm_a']);out['reference_arm_b_zpd'][i:i+n]=cp.asnumpy(v['reference_arm_b'][:,16,:]);out['reference_cross_zpd'][i:i+n]=cp.asnumpy(v['reference_cross_slow'][:,16,:])
for key in ('sample_arm_a','sample_arm_b_zpd','reference_arm_a','reference_arm_b_zpd'):
 x=out[key];assert np.all(np.isfinite(x));assert np.min(x)>-1e-8*np.max(abs(x)),('negative arm power',key)
ref=out['reference_arm_a'];mask=ref>np.max(ref,axis=0)[None,:]*1e-6;out['sample_over_pec_arm_a']=np.divide(out['sample_arm_a'],ref,out=np.full_like(ref,np.nan),where=mask);with_weight=np.load(D/'instrument.npz');axis=with_weight['internal_nm'];src=with_weight['electron_weight'];assert wave.min()>=axis[0] and wave.max()<=axis[-1];weight=np.interp(wave,axis,src)/np.max(src);O.mkdir(parents=True);np.savez_compressed(O/'data.npz',wavelength_nm=wave,source_qe_nominal_normalized=weight,reference_mask=mask,**out);report={'scope':'Fixed-layout interpolated engineering raw arm powers and coherent cross at ZPD, before finite-scan FFT and without historical Gaussian ILS; 13 path coherent, GH5 and polarization incoherent. Raw arm A ratio is a diagnostic, not the final PEC-phase-calibrated FFT ratio.','wavelength_step_nm':.002,'wavelength_count':len(wave),'source_qe':'frozen nominal electron_weight, normalized to its maximum; not calibrated absolute power','reference_mask':'each channel reference arm A > 1e-6 its peak','node_sha256':h,'instrument_sha256':sha(D/'instrument.npz'),'seconds':time.time()-t,'data_sha256':sha(O/'data.npz'),'limitations':['frozen upstream OAP and GH5 unresolved','q<=0.006 numerical cutoff','ghost absent','coatings/fiber/detector not measured']};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='node_sha256'},indent=2))
