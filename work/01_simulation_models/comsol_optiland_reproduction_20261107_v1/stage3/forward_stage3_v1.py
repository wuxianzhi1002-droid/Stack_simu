from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import json,time,hashlib,sys
import numpy as np
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parent; S=P.parent/'stage2'; N=2048; pitch=.0135; H=6.62607015e-34; C=299792458.; QE=.8; T=.1; S0=1.2018309886183792e-12; FLAT=1e-12
plan=json.loads((S/'stage2_case_plan_v1.json').read_text(encoding='utf8')); assert len(plan)==88
intervals=sorted([(x['order'],x['lo_nm'],x['hi_nm']) for x in plan],key=lambda x:x[1]);assert abs(intervals[0][1]-200)<1e-9 and abs(intervals[-1][2]-600)<1e-9
assert max(abs(a[2]-b[1]) for a,b in zip(intervals,intervals[1:]))<1e-9

def cachepath(m):return S/('order_044_native_merged_v1.npz' if m==44 else ('order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz'))
def run():
 for m,lo,hi in intervals:
  out=P/f'forward_order_{m:03d}_v1.npz'; meta=P/f'forward_order_{m:03d}_v1.json'
  if out.exists() and meta.exists():print('SKIP',m,flush=True);continue
  assert not out.exists() and not meta.exists(),('partial file',m)
  z=np.load(cachepath(m));w=z['wavelength_nm'];xy=z['coords_mm'];valid=z['valid'];rw=z['ray_weights'];assert xy.shape==(17,4704,2) and np.allclose(rw.sum(),1,rtol=0,atol=1e-8)
  good=valid.all(axis=0); assert np.array_equal(valid, np.broadcast_to(good,valid.shape)), 'cannot interpolate across changing validity'
  interp=PchipInterpolator(w,xy[:,good,:],axis=0,extrapolate=False);weights=rw[good]; arrays=np.zeros((4,N*N),np.float64);totals=[]
  for typ,step in [('coarse',.005),('fine',.0025)]:
   n=int(np.ceil((hi-lo)/step));dl=(hi-lo)/n;lam=lo+(np.arange(n)+.5)*dl;inpower=0.;post=0.;deposit=0.;lost=0.;els=0.
   for st in range(0,n,32):
    l=lam[st:st+32]; pos=interp(l); ij=np.floor(pos/pitch+N/2).astype(np.int32); inside=(ij[:,:,0]>=0)&(ij[:,:,0]<N)&(ij[:,:,1]>=0)&(ij[:,:,1]<N); ids=(ij[:,:,1]*N+ij[:,:,0])[inside];eta=.25*(1+.20*np.cos(2*np.pi*(l-200)/400)); p=S0*dl*eta[:,None]*np.broadcast_to(weights,(len(l),len(weights))); insidew=p[inside];np.add.at(arrays[0 if typ=='coarse' else 1],ids,insidew); fac=(QE*T*(l*1e-9)/(H*C))[:,None];e=(p*fac)[inside];np.add.at(arrays[2 if typ=='coarse' else 3],ids,e);
    if typ=='coarse':
     # Flat uses exactly the same frozen quadrature and 0.005-nm midpoint grid.
     fl=(p*(FLAT/S0)*fac)[inside];np.add.at(flat,ids,fl)
    ip=S0*dl*len(l);pp=float((S0*dl*eta).sum());dp=float(insidew.sum());inpower+=ip;post+=pp;deposit+=dp;lost+=pp-dp;els+=float(e.sum())
   totals.append({'grid':typ,'step_max_nm':step,'samples':n,'actual_step_nm':dl,'input_W':inpower,'eta_out_W':post,'deposited_W':deposit,'geometry_and_invalid_loss_W':lost,'photoelectrons':els})
  ids=np.flatnonzero(np.any(arrays!=0,axis=0)|(flat!=0));np.savez_compressed(out,pixel_id=ids.astype(np.uint32),coarse_power_W=arrays[0,ids],fine_power_W=arrays[1,ids],coarse_electrons=arrays[2,ids],fine_electrons=arrays[3,ids],flat_electrons=flat[ids]);meta.write_text(json.dumps({'order':m,'lo_nm':lo,'hi_nm':hi,'ray_weight_sum':float(rw.sum()),'invalid_weight':float(rw[~good].sum()),'tables':totals,'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2),encoding='utf8');print('DONE',m,json.dumps(totals),flush=True)
if __name__=='__main__':
 # Per-order flat buffer is reset before each order; run a single order per process invocation.
 selected=int(sys.argv[1]);intervals=[x for x in intervals if x[0]==selected];assert len(intervals)==1;flat=np.zeros(N*N,np.float64);run()
