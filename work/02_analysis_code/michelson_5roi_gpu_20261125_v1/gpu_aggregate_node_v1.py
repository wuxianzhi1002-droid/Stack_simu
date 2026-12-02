"""Double-precision GPU GH5/13-path aggregation on a common 33-point OPD grid."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np,cupy as cp
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';OUT=ROOT/'output';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--run',required=True);a=p.parse_args();tag=('%09.3f'%a.wavelength).replace('.','p');SRC=OUT/'gpu_fullband_01'/('wave_'+tag);O=OUT/a.run
if O.exists():raise FileExistsError(O)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
meta=json.loads((D/f'field_{a.wavelength:.6f}.json').read_text());cfg=json.loads((B/'code/config.json').read_text());phi0=4*np.pi*cfg['case']['gap_um']*1000*np.sqrt(1-np.dot(meta['carrier'],meta['carrier']))/a.wavelength;slow=np.linspace(-.008,.008,33);GA=GB=GC=RA=RB=RC=None;da=cp.zeros(5);db=cp.zeros((33,5));dc=cp.zeros((33,5),dtype=cp.complex128);rows=[]
def add(x,y):return y.copy() if x is None else x+y
def interp(z,old):
 W=cp.asarray(CubicSpline(old,np.eye(len(old)),axis=0)(slow));return cp.tensordot(W,z,axes=(1,0))
for point in meta['source_tables']['5']:
 mode=point['id']; folder=SRC/mode;rep=json.loads((folder/'report.json').read_text());assert rep['mode']==mode and rep['wavelength_nm']==a.wavelength
 for pol in (0,1):
  rec=json.loads((folder/f'pol{pol}.json').read_text());f=folder/f'pol{pol}.npz';assert sha(f)==rec['checkpoint_sha256'];assert min(x['max_error'] for x in rec['attempts'])<1e-3
  with np.load(f) as z:
   old=z['slow_opd_m'];g=cp.asarray(z['gram_a']);h=interp(cp.asarray(z['gram_b']),old);c=interp(cp.asarray(z['gram_cross_slow']),old);phi=float(z['phi']);phase=cp.exp(1j*cp.arange(13)*(phi-phi0));rot=phase[:,None]*phase.conj()[None,:];w=rec['source_weight_including_polarization'];v=cp.exp(1j*cp.arange(13)*phi)
   GA=add(GA,w*g*rot);GB=add(GB,w*h*rot);GC=add(GC,w*c*rot);RA=add(RA,w*cp.asarray(z['reference_arm_a']));RB=add(RB,w*interp(cp.asarray(z['reference_arm_b']),old));RC=add(RC,w*interp(cp.asarray(z['reference_cross_slow']),old));da+=w*cp.einsum('i,rij,j->r',v,g,v.conj()).real;db+=w*cp.einsum('i,srij,j->sr',v,h,v.conj()).real;dc+=w*cp.einsum('i,srij,j->sr',v,c,v.conj())
  rows.append({'mode':mode,'pol':pol,'weight':w,'checkpoint_sha256':sha(f),'max_p0_edge_E2_fraction':rec['p0_edge_E2_fraction'],'scan_nodes':len(old),'scan_error':min(x['max_error'] for x in rec['attempts'])})
v0=cp.exp(1j*cp.arange(13)*phi0);ea=cp.einsum('i,rij,j->r',v0,GA,v0.conj()).real;eb=cp.einsum('i,srij,j->sr',v0,GB,v0.conj()).real;ec=cp.einsum('i,srij,j->sr',v0,GC,v0.conj());err=float(cp.maximum(cp.maximum(cp.max(abs(ea-da)),cp.max(abs(eb-db))),cp.max(abs(ec-dc)))/cp.max(abs(da)))
if err>1e-10:raise ValueError('weighted rephasing closure failed '+str(err))
O.mkdir(parents=True)
with (O/'node.npz').open('xb') as f:np.savez_compressed(f,gram_a=cp.asnumpy(GA),gram_b=cp.asnumpy(GB),gram_cross_slow=cp.asnumpy(GC),phi=phi0,slow_opd_m=slow,reference_arm_a=cp.asnumpy(RA),reference_arm_b=cp.asnumpy(RB),reference_cross_slow=cp.asnumpy(RC))
r={'scope':'GPU per-node GH5 modes summed incoherently after 13-path rephasing; 33 common OPD positions, interpolated from each mode adaptive grid. Does not establish spectral interpolation, ghost bounds, or upstream validity.','wavelength_nm':a.wavelength,'modes_polarizations':len(rows),'weight_sum':sum(x['weight'] for x in rows),'rephase_closure':err,'node_sha256':sha(O/'node.npz'),'inputs':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='inputs'},indent=2))
