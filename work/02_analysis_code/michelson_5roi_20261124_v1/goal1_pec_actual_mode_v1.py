"""One actual frozen source mode and ideal PEC reference; fixed five-fiber FTS line."""
import argparse,json,sys,hashlib,time
from pathlib import Path
import numpy as np,finufft
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
from p0_operator_v1 import P0Operator
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations
from model import base_cavity,source_field
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--mode',required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);a=p.parse_args();O=R/a.run
if O.exists():raise FileExistsError(O)
meta=json.loads((D/f'field_{a.wavelength:.6f}.json').read_text());cfg=json.loads((B/'code/config.json').read_text());fp=D/meta['file'];h=hashlib.sha256(fp.read_bytes()).hexdigest()
if h!=meta['sha256']:raise ValueError('frozen field hash mismatch')
with np.load(fp) as z:env=z['envelope'].copy()
eq=build_equations(np,finufft,False);base=base_cavity(eq,np,a.wavelength,meta['carrier'],cfg);point=next(q for q in meta['source_tables']['5'] if q['id']==a.mode);envfft=np.fft.fft2(env);P0=P0Operator(meta);relay=FastRelay(meta,R/a.jones_run/'transfer.npz');slow=np.linspace(-.008,.008,9);check=np.array([-.0071,-.0033,.0012,.0064]);k=relay.k;allp=[];allc=[];checks=[];angles=[];t=time.perf_counter()
for pol in (0,1):
 e=-source_field(np,base,envfft,point,pol);field=P0.apply(e);F=np.fft.fft2(field,axes=(-2,-1));W=np.sum(abs(F)**2,axis=0);q=np.fft.fftfreq(1024,.016/1024)*a.wavelength*1e-9;qx,qy=np.meshgrid(q,q);qr=np.hypot(qx,qy);inside=qr<=.006;weight=W[inside];val=qr[inside];order=np.argsort(val);cdf=np.cumsum(weight[order]);edge=np.ones((1024,1024),bool);edge[16:-16,16:-16]=False;angles.append({'p0_edge_e2_fraction':float(np.sum(abs(field[:,edge])**2)/np.sum(abs(field)**2)),'fraction_outside_q_0p006':float(np.sum(W[~inside])/np.sum(W)),'q_99p9_accepted':float(val[order[np.searchsorted(cdf,.999*cdf[-1])]])})
 fa,fb=relay.spectral(field);aa=relay.apply(fa);pa=relay.powers(aa);ps=[];cs=[];pc=[];cc=[]
 for s in slow:
  bb=relay.apply(fb*np.exp(1j*k*relay.qz*s));ps.append(relay.powers(bb));cs.append(relay.crosses(aa,bb)*np.exp(1j*k*s))
 for s in check:
  bb=relay.apply(fb*np.exp(1j*k*relay.qz*s));pc.append(relay.powers(bb));cc.append(relay.crosses(aa,bb)*np.exp(1j*k*s))
 allp.append((pa,np.array(ps)));allc.append(np.array(cs));checks.append((np.array(pc),np.array(cc)));print('polarization',pol,'seconds',time.perf_counter()-t,flush=True)
pa=.5*(allp[0][0]+allp[1][0]);pb=.5*(allp[0][1]+allp[1][1]);cs=.5*(allc[0]+allc[1]);pcheck=.5*(checks[0][0]+checks[1][0]);ccheck=.5*(checks[0][1]+checks[1][1]);pf=CubicSpline(slow,pb,axis=0);cf=CubicSpline(slow,cs,axis=0);err=float(np.max(abs(cf(check)-ccheck)/pa));perr=float(np.max(abs(pf(check)-pcheck)/pa));opd=np.arange(-100000,100001)*80e-9;C=cf(opd);PB=pf(opd);dc=pa+PB;fringe=2*np.real(C*np.exp(-1j*k*opd[:,None]));mod=2*abs(C)/dc;L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);wave=1e9/freq[1:];Y=abs(rfft(fringe,n=L,axis=0))[1:];order=np.argsort(wave);wave=wave[order];Y=Y[order];rows=[]
for ch in range(5):
 ids=np.flatnonzero(abs(wave-a.wavelength)<.12);i=ids[np.argmax(Y[ids,ch])];half=Y[i,ch]/2;l=i;r=i
 while l>0 and Y[l,ch]>half:l-=1
 while r+1<len(wave) and Y[r,ch]>half:r+=1
 def cut(i,j):return float(wave[i]+(half-Y[i,ch])*(wave[j]-wave[i])/(Y[j,ch]-Y[i,ch]))
 rows.append({'channel':ch,'fwhm_nm':cut(r-1,r)-cut(l,l+1),'center_shift_nm':float(wave[i]-a.wavelength),'min_visibility':float(np.min(mod[:,ch])),'zpd_visibility':float(mod[len(opd)//2,ch]),'arm_a_normalized':float(pa[ch])})
O.mkdir();sel=abs(wave-a.wavelength)<.15
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=(dc+fringe).astype('float32'),fringe=fringe.astype('float32'),visibility=mod.astype('float32'),wavelength_nm=wave[sel],spectrum=Y[sel],slow_opd_m=slow,arm_a=pa,arm_b_slow=pb,cross_slow=cs)
r={'scope':'Single actual GH5 source position with independent ideal PEC reference, both polarizations at equal weight; frozen engineering source, P0 main only, fixed approximate FTS and 13mm effective pupil. Not all source modes, real reference, ghost, sample spectrum or hardware.','wavelength_nm':a.wavelength,'mode':a.mode,'input_sha256':h,'jones_run':a.jones_run,'angles':angles,'cross_check_max_abs_over_arm_a':err,'power_check_max_abs_over_arm_a':perr,'local_gate_0p001_pass':bool(max(err,perr)<.001),'rows':rows,'seconds':time.perf_counter()-t};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
