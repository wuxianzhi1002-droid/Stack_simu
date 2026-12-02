"""Same 1536-grid physical field: q<=.006 versus .008 numerical FTS support."""
import json,time,hashlib,argparse
from pathlib import Path
import numpy as np,cupy as cp
from p0_operator_gpu_qwide_v2 import P0OperatorGPUWide
from fast_relay_operator_gpu_v4 import FastRelayGPU
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--rf-run',required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);arg=p.parse_args();I=R/arg.rf_run/'rf_return_central_400nm.npz';O=ROOT/'output'/arg.run
if O.exists():raise FileExistsError(O)
meta=json.loads((D/f'field_{arg.wavelength:.6f}.json').read_text());start=time.perf_counter()
with np.load(I) as z:rf=z['field'].copy()
p=P0OperatorGPUWide(meta);r=FastRelayGPU(meta,R/arg.jones_run/'transfer.npz',N=1536,side=.016);q=cp.fft.fftfreq(1536,.016/1536)*arg.wavelength*1e-9;qx,qy=cp.meshgrid(q,q);narrow=qx*qx+qy*qy<=.006**2;wide=qx*qx+qy*qy<=.008**2;JA=r.Ja;JB=r.Jb;fields=[];incident=[]
for pol in (0,1):
 E=p.apply(cp.asarray(rf[pol]));F=cp.fft.fft2(E,axes=(-2,-1));W=cp.sum(abs(F)**2,axis=0);incident.append({'fraction_E2_q_006_to_008':float(cp.sum(W[wide&~narrow])/cp.sum(W)),'fraction_E2_outside_008':float(cp.sum(W[~wide])/cp.sum(W))});fields.append(E)
results={}
for label,mask in [('q006',narrow),('q008',wide)]:
 r.Ja=JA*mask[:,:,None,None];r.Jb=JB*mask[:,:,None,None];rows=[]
 for pol,E in enumerate(fields):
  fa,fb=r.spectral(E);A=r.apply(fa);pa=r.powers(A);scan=[]
  for s in (-.008,0.,.008):
   B=r.apply(fb*cp.exp(1j*r.k*r.qz*s));scan.append({'opd_m':s,'arm_b':cp.asnumpy(r.powers(B)).tolist(),'cross_real':cp.asnumpy(r.crosses(A,B)*cp.exp(1j*r.k*s)).real.tolist(),'cross_imag':cp.asnumpy(r.crosses(A,B)*cp.exp(1j*r.k*s)).imag.tolist()})
  rows.append({'polarization':pol,'arm_a':cp.asnumpy(pa).tolist(),'scan':scan})
 results[label]=rows
rows=[]
for pol in (0,1):
 a=results['q006'][pol];b=results['q008'][pol];pa=np.array(a['arm_a']);qa=np.array(b['arm_a']);errA=float(np.max(abs(qa-pa)/np.maximum(pa,1e-300)));errs=[]
 for x,y in zip(a['scan'],b['scan']):
  c=np.array(x['cross_real'])+1j*np.array(x['cross_imag']);d=np.array(y['cross_real'])+1j*np.array(y['cross_imag']);errs.append(float(np.max(abs(d-c)/np.maximum(pa,1e-300))))
 rows.append({'polarization':pol,'arm_a_max_relative_change':errA,'cross_max_abs_change_over_q006_arm_a':max(errs),'cross_errors_at_opd':errs})
cp.cuda.Stream.null.synchronize();used,total=cp.cudarg.runtime.memGetInfo();O.mkdir(parents=True);report={'scope':'Specified frozen sample RF return, two polarizations; identical 16mm/1536 P0 and fixed relay, compare numerical FTS q<=.006 and .008 at three scan positions. P0 retains q<=.009 with margin and finite 16mm; no physical iris introduced, no ghost, not fullband.','wavelength_nm':arg.wavelength,'rf_run':arg.rf_run,'incident':incident,'rows':rows,'raw':results,'observed_used_gpu_bytes':int(total-used),'elapsed_s':time.perf_counter()-start};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
