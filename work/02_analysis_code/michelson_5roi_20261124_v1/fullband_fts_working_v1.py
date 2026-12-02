"""Working fullband FTS from COMPLETE per-node GH5 aggregates, not measured hardware.
No old Gaussian ILS. Central film and cavity phase separated before interpolation.
"""
import argparse,json,sys,hashlib
from pathlib import Path
import numpy as np,finufft
from scipy.interpolate import CubicSpline
from fts_scan_synthesis_v1 import synthesize,recover,reference_ratio
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import center_carrier
p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--node-prefix',default='aggregate_node_');a=p.parse_args();O=R/a.run
if O.exists():raise FileExistsError(O)
config=json.loads((B/'code/config.json').read_text());plan=json.loads((B/'code/initial_plan.json').read_text()); knots=np.unique(np.r_[np.arange(*plan['support_nm'],plan['response_step_nm']),plan['support_nm'][1],plan['anchors_nm']]);holds=np.array(config['native_holdout_nm'],float);waves=np.unique(np.r_[knots,holds])
def name(w):return a.node_prefix+('%09.3f'%w).replace('.','p')
missing=[str(w) for w in waves if not (R/name(w)/'report.json').exists()]
if missing:raise FileNotFoundError('Incomplete aggregate nodes ('+str(len(missing))+'): '+', '.join(missing[:12]))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
nodes={};reports={}
for w in waves:
 folder=R/name(w);report=json.loads((folder/'report.json').read_text());f=folder/'node.npz'
 if report['wavelength_nm']!=w or sha(f)!=report['nodes_sha256'] or report['modes']!=50:raise ValueError('invalid aggregate '+str(folder))
 with np.load(f) as z:nodes[w]={k:z[k].copy() for k in z.files}
 reports[w]=report
meta=json.loads((D/f'field_{knots[0]:.6f}.json').read_text());planes=meta['planes'];eq=build_equations(np,finufft,False);params={'gap_um':config['case']['gap_um'],'theta_deg':.1,**dict(zip(['hsq_nm','pss_nm','soc_nm','tio2_nm'],config['case']['film_nm']))};fac=eq.central_factors(knots,params);slow=nodes[knots[0]]['slow_opd_m'];
if any(not np.array_equal(nodes[w]['slow_opd_m'],slow) for w in waves):raise ValueError('nonuniform slow nodes')
N=200001;step=80e-9;nu=np.fft.rfftfreq(N,step);usable=np.flatnonzero((nu>=1e9/600)&(nu<=1e9/200));wl=1e9/nu[usable];dnu=nu[1]-nu[0]
with np.load(D/'instrument.npz') as z:sourcewl=z['internal_nm'].copy();sourceweight=z['electron_weight'].copy()
weights=np.interp(wl,sourcewl,sourceweight)*(1e9/nu[usable]**2)*dnu
if np.any(weights<0) or not np.isfinite(weights).all():raise ValueError('invalid nominal source/QE weighting')
weights/=weights.sum();crossS=np.zeros((len(slow),len(nu),5),complex);crossR=np.zeros_like(crossS);dcS=np.zeros((len(slow),5));dcR=np.zeros_like(dcS)
carrier=center_carrier(wl,planes,np);phi=4*np.pi*config['case']['gap_um']*1000*np.sqrt(1-np.sum(carrier*carrier,axis=1))/wl;v=np.exp(1j*phi[:,None]*np.arange(13));densefac=eq.central_factors(wl,params)
GA=np.stack([nodes[w]['gram_a'] for w in knots]);Afit=CubicSpline(knots,GA/fac[:,None],axis=0);RAfit=CubicSpline(knots,np.stack([nodes[w]['reference_arm_a'] for w in knots]),axis=0)
hold_records=[]
for si in range(len(slow)):
 GB=np.stack([nodes[w]['gram_b'][si] for w in knots]);GC=np.stack([nodes[w]['gram_cross_slow'][si] for w in knots]);BF=CubicSpline(knots,GB/fac[:,None],axis=0);CF=CubicSpline(knots,GC/fac[:,None],axis=0);RF=CubicSpline(knots,np.stack([nodes[w]['reference_arm_b'][si] for w in knots]),axis=0);RCF=CubicSpline(knots,np.stack([nodes[w]['reference_cross_slow'][si] for w in knots]),axis=0)
 for start in range(0,len(wl),256):
  sl=slice(start,min(len(wl),start+256));w=wl[sl];vv=v[sl];factor=densefac[sl,None];ap=np.einsum('ni,nrij,nj->nr',vv,Afit(w)*factor,vv.conj()).real;bp=np.einsum('ni,nrij,nj->nr',vv,BF(w)*factor,vv.conj()).real;cc=np.einsum('ni,nrij,nj->nr',vv,CF(w)*factor,vv.conj());rr=RAfit(w)+RF(w);rc=RCF(w);weight=weights[sl,None]
  if np.min(ap)<-1e-10*np.max(abs(ap)) or np.min(bp)<-1e-10*np.max(abs(bp)) or np.min(rr)<-1e-10*np.max(abs(rr)):raise ValueError('negative interpolated raw power')
  dcS[si]+=np.sum((ap+bp)*weight,axis=0);dcR[si]+=np.sum(rr*weight,axis=0);crossS[si,usable[sl]]=cc*weight;crossR[si,usable[sl]]=rc*weight
 print('slow spectral interpolation',si+1,'/',len(slow),flush=True)
 for w in holds:
  ff=eq.central_factors(np.array([w]),params)[0];cc0=center_carrier(np.array([w]),planes,np)[0];ph=4*np.pi*params['gap_um']*1000*np.sqrt(1-np.dot(cc0,cc0))/w;vh=np.exp(1j*np.arange(13)*ph);pred=np.einsum('i,rij,j->r',vh,CF(w)*ff,vh.conj());actual=np.einsum('i,rij,j->r',vh,nodes[w]['gram_cross_slow'][si],vh.conj());den=np.maximum(nodes[w]['reference_arm_a'],1e-300);hold_records.append({'wavelength_nm':float(w),'slow_opd_m':float(slow[si]),'max_cross_error_over_reference_arm_a':float(np.max(abs(pred-actual)/den))})
opd,ds,fs,Is=synthesize(crossS,dcS,slow,step,N);_,dr,fr,Ir=synthesize(crossR,dcR,slow,step,N);rs=recover(fs);rr=recover(fr);ratio,valid=reference_ratio(fs,fr);O.mkdir(parents=True,exist_ok=False)
with (O/'spectra_and_interferograms.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,sample_interferogram=Is,reference_interferogram=Ir,sample_dc=ds,reference_dc=dr,frequency_inverse_m=nu,sample_complex_fft=rs,reference_complex_fft=rr,normalized_complex_ratio=ratio,valid=valid,source_weight_per_bin=weights,wavelength_for_weight_nm=wl,cross_sample=crossS[:,usable],cross_reference=crossR[:,usable],slow_opd_m=slow)
report={'scope':'Working GH5 engineering approximation, nominal EQ-99X/QE wavelength weighting from saved un-convolved electron_weight and nominal PEC reference; not absolute SNR or real hardware. No Gaussian ILS; no modeled ghost, actual coating or upstream convergence qualification.','holdout_checks':hold_records,'holdout_max_cross_error_over_reference_arm_a':max(x['max_cross_error_over_reference_arm_a'] for x in hold_records),'reference_check_missing_wavelengths':[float(w) for w in waves if reports[w].get('reference_check_missing_modes')],'weight_normalization':'unit total detector-weighted spectral density, converted from per nm to per inverse metre','spectral_bin_spacing_inverse_m':float(dnu),'N':N,'opd_step_m':step,'data_sha256':sha(O/'spectra_and_interferograms.npz'),'output_phase_note':'Complex sample/reference FFT ratio includes relative optical phase; inspect real/imaginary and calibrate against an independent reference.'}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
