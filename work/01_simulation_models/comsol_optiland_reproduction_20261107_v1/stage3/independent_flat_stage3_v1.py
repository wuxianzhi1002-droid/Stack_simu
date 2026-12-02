from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,sys,hashlib
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parent;S=P.parent/'stage2';N=2048;FLAT=1e-12;H=6.62607015e-34;C=299792458.;plan=json.loads((S/'stage2_case_plan_v1.json').read_text())
def render_flat_order(m,flat_W_per_nm=FLAT):
 row=next(x for x in plan if x['order']==m);lo=row['lo_nm'];hi=row['hi_nm'];name='order_044_native_merged_v1.npz' if m==44 else ('order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz');z=np.load(S/name);good=z['valid'].all(axis=0);assert np.array_equal(z['valid'],np.broadcast_to(good,z['valid'].shape));rw=z['ray_weights'][good];interp=PchipInterpolator(z['wavelength_nm'],z['coords_mm'][:,good,:],axis=0,extrapolate=False);n=int(np.ceil((hi-lo)/.005));dl=(hi-lo)/n;lam=lo+(np.arange(n)+.5)*dl;power=np.zeros(N*N);electron=np.zeros(N*N)
 for k in range(0,n,32):
  l=lam[k:k+32];ij=np.floor(interp(l)/.0135+1024).astype(int);inside=(ij[:,:,0]>=0)&(ij[:,:,0]<N)&(ij[:,:,1]>=0)&(ij[:,:,1]<N);idx=(ij[:,:,1]*N+ij[:,:,0])[inside];eta=.25*(1+.20*np.cos(2*np.pi*(l-200)/400));p=flat_W_per_nm*dl*eta[:,None]*rw[None,:];e=p*(.8*.1*(l*1e-9)/(H*C))[:,None];np.add.at(power,idx,p[inside]);np.add.at(electron,idx,e[inside])
 ids=np.flatnonzero((power!=0)|(electron!=0));return ids,power[ids],electron[ids],n,dl
if __name__=='__main__':
 m=int(sys.argv[1]);out=P/f'independent_flat_order_{m:03d}_v1.npz';meta=P/f'independent_flat_order_{m:03d}_v1.json';assert not out.exists() and not meta.exists();ids,p,e,n,dl=render_flat_order(m,FLAT);np.savez_compressed(out,pixel_id=ids.astype(np.uint32),pixel_power_W=p,expected_electrons=e);meta.write_text(json.dumps({'order':m,'flat_W_per_nm':FLAT,'requested_max_step_nm':.005,'actual_step_nm':dl,'sample_count':n,'flat_source':'independent flat source parameter; no science spectrum or science frame','sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2));print('FLAT_DONE',m,'samples',n,flush=True)
