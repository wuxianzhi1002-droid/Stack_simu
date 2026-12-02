"""Hash-checked incoherent GH5 node aggregation; does not interpolate spectrum."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle'
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--run',required=True);a=p.parse_args();O=R/a.run
if O.exists():raise FileExistsError(O)
meta=json.loads((D/f'field_{a.wavelength:.6f}.json').read_text(encoding='utf8'));cfg=json.loads((B/'code/config.json').read_text(encoding='utf8'));tag=('%09.3f'%a.wavelength).replace('.','p');phi0=4*np.pi*cfg['case']['gap_um']*1000*np.sqrt(1-np.dot(meta['carrier'],meta['carrier']))/a.wavelength
GA=GB=GC=RA=RB=RC=None;direct_a=np.zeros(5);direct_b=np.zeros((9,5));direct_c=np.zeros((9,5),complex);rows=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def add(x,y):return y.copy() if x is None else x+y
for point in meta['source_tables']['5']:
 mode=point['id']; name='batch_gram_'+tag+'_'+mode
 if a.wavelength==400 and mode=='2_2':name='pilot_400_mode22_01'
 if a.wavelength==200 and mode=='0_0':name='pilot_200_mode00_refined_01'
 refined='refined_'+tag+'_'+mode
 if (R/refined/'report.json').exists():name=refined
 path=R/name
 if not (path/'report.json').exists():raise FileNotFoundError('incomplete node: '+str(path))
 rep=json.loads((path/'report.json').read_text(encoding='utf8'))
 if rep['wavelength_nm']!=a.wavelength or rep['mode']!=mode:raise ValueError('mode mismatch')
 for pol in range(2):
  f=path/f'pol{pol}.npz';rec=json.loads((path/f'pol{pol}.json').read_text(encoding='utf8'))
  if sha(f)!=rec['checkpoint_sha256']:raise ValueError('checkpoint hash mismatch')
  if max(rec['slow_cross_check_errors']+rec.get('reference_slow_cross_check_errors',[]))>1e-3:raise ValueError('unrefined slow interpolation fails: '+name)
  with np.load(f) as z:
   g,h,c=z['gram_a'],z['gram_b'],z['gram_cross_slow'];oldslow=z['slow_opd_m'];slow=np.linspace(-.008,.008,9);h=CubicSpline(oldslow,h,axis=0)(slow);c=CubicSpline(oldslow,c,axis=0)(slow);phi=float(z['phi']);phase=np.exp(1j*np.arange(13)*(phi-phi0));rotate=phase[:,None]*phase.conj()[None,:];w=float(rec['source_weight_including_polarization']);v=np.exp(1j*np.arange(13)*phi)
   GA=add(GA,w*g*rotate);GB=add(GB,w*h*rotate);GC=add(GC,w*c*rotate);RA=add(RA,w*z['reference_arm_a']);RB=add(RB,w*CubicSpline(oldslow,z['reference_arm_b'],axis=0)(slow));RC=add(RC,w*CubicSpline(oldslow,z['reference_cross_slow'],axis=0)(slow));direct_a+=w*np.einsum('i,rij,j->r',v,g,v.conj()).real;direct_b+=w*np.einsum('i,srij,j->sr',v,h,v.conj()).real;direct_c+=w*np.einsum('i,srij,j->sr',v,c,v.conj())
  rows.append({'mode':mode,'polarization':pol,'weight':w,'path':name,'sha256':sha(f),'sample_slow_errors':rec['slow_cross_check_errors'],'reference_slow_errors':rec.get('reference_slow_cross_check_errors'),'p0_edge_fraction':rec['p0_edge_E2_fraction'],'rank':rec['rank']})
v0=np.exp(1j*np.arange(13)*phi0);a2=np.einsum('i,rij,j->r',v0,GA,v0.conj()).real;b2=np.einsum('i,srij,j->sr',v0,GB,v0.conj()).real;c2=np.einsum('i,srij,j->sr',v0,GC,v0.conj());err=max(float(np.max(abs(a2-direct_a))),float(np.max(abs(b2-direct_b))),float(np.max(abs(c2-direct_c))))/max(float(np.max(abs(direct_a))),1e-300)
if err>1e-10:raise ValueError('mode phase/Gram closure failed: '+str(err))
O.mkdir(parents=True,exist_ok=False)
with (O/'node.npz').open('xb') as f:np.savez_compressed(f,gram_a=GA,gram_b=GB,gram_cross_slow=GC,phi=phi0,slow_opd_m=slow,reference_arm_a=RA,reference_arm_b=RB,reference_cross_slow=RC)
report={'wavelength_nm':a.wavelength,'scope':'Incoherent weighted GH5 and two-polarization Gram sum at one saved wavelength only; inherited upstream unqualified, nominal PEC reference and incomplete optical physics. Not spectral interpolation or fullband validation.','reference_check_missing_modes':[x['mode'] for x in rows if x['reference_slow_errors'] is None],'modes':len(rows),'weight_sum':sum(x['weight'] for x in rows),'rephasing_closure_max_abs_over_max_arm_a':err,'nodes_sha256':sha(O/'node.npz'),'inputs':rows}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in report.items() if k!='inputs'},indent=2))
