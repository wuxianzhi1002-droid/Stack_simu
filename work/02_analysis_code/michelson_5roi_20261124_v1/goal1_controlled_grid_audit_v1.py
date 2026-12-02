"""Fixed P0 gaussian source; compare 512 vs 1024 grid through physical FTS/relay."""
import json,time
from pathlib import Path
import numpy as np
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'goal1_grid_audit_01'
if O.exists():raise FileExistsError(O)
q=(.0025,.0002);sigma=.00075;opd=[-.008,0.,.008];rows=[]
for wl in [200.,400.,600.]:
 meta=json.loads((D/f'field_{wl:.6f}.json').read_text());out={}
 for N,jname in [(512,'goal1_jones_'+str(int(wl))+'_512_01'),(1024,'vector_fts_'+str(int(wl))+'_16mm_01')]:
  relay=FastRelay(meta,R/jname/'transfer.npz',N=N,side=.016);dx=.016/N;x=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(x,x);k=2*np.pi/(wl*1e-9);shape=np.exp(-(X*X+Y*Y)/(4*sigma*sigma))*np.exp(1j*k*(q[0]*X+q[1]*Y));shape/=np.sqrt(np.sum(abs(shape)**2)*dx*dx/(2*376.730313668));A=[];B=[];C=[]
  for pol in range(2):
   e=np.zeros((2,N,N),complex);e[pol]=shape;fa,fb=relay.spectral(e);aa=relay.apply(fa);A.append(relay.powers(aa));bb=[];cc=[]
   for s in opd:
    field=relay.apply(fb*np.exp(1j*k*relay.qz*s));bb.append(relay.powers(field));cc.append(relay.crosses(aa,field)*np.exp(1j*k*s))
   B.append(bb);C.append(cc)
  out[N]=(np.array(A),np.array(B),np.array(C))
 a,b,c=out[512];aa,bb,cc=out[1024];rows.append({'wavelength_nm':wl,'max_arm_a_relative':float(np.max(abs(a-aa)/aa)),'max_arm_b_relative':float(np.max(abs(b-bb)/bb)),'max_cross_abs_over_full_arm_a':float(np.max(abs(c-cc)/aa[:,None,:]))})
 print(json.dumps(rows[-1]),flush=True)
O.mkdir();r={'scope':'Controlled normalized gaussian in fixed P0, 2.5mrad x, 0.2mrad y, intensity sigma .75mm, both polarizations; 512 vs 1024 on same 16mm plane with physical vector FTS and fixed approximate 13mm-pupil relay. Not actual source ensemble or hardware.','opd_m':opd,'rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
