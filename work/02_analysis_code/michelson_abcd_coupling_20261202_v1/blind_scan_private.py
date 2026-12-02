import json,csv,sys,importlib.util
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import hilbert
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];import os;BASE=R/'work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1/private_simulation'/os.environ['ABCD_BLIND'];priv=next(v for v in json.loads((BASE.parent/'blind_cases_private.json').read_text())['cases'] if v['id']==os.environ['ABCD_BLIND']);D=BASE/'full13_scan';OUT=D/'eq_band';OUT.mkdir(exist_ok=True);centers=np.array(json.loads((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_text())['fiber_centers_mm']);p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
nodes=np.array([200,204,209,214,219,224,229,234,239,249,299,324,334,349,364,374,400,449,474,489,499,509,524,549,600]);rnodes=np.array([200,219,224,229,249,299,349,400,449,474,499,524,549,600]);shifts=np.array([-4.,-2.,0.,2.,4.]);nfun=lambda w:np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def coeff(w):
 n=nfun(w);ns=it.indices(w,reference=1.);ns[0]=n;rw=it.rt(w,ns[1:],priv['film_nm'],polarization='s')[0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.empty((len(w),13),complex);co[:,0]=.5*tout*r
 for j in range(1,13):co[:,j]=.5*tout*(4*n/(1+n)**2)*rw*(-r*rw)**(j-1)
 return co,r
def actions(w):
 mod=json.loads((BASE/f'ray_lct_all_{w}.json').read_text());out=[]
 for m in mod:
  q=np.array(m['chief']);M=np.array(m['jacobian'])[:4,:];S=M[2:4,2:4]@np.linalg.inv(M[:2,2:4]);y=centers-q[:2];out.append(q[4]+y@q[2:4]+.5*np.einsum('ni,ij,nj->n',y,S,y))
 out=np.array(out);return (out[1:]-out[0]).T
X=nfun(nodes.astype(float));sort=np.argsort(X);X=X[sort];nodes=nodes[sort];Cnorm=[];Gnorm=[];Pr=[];acts=[]
for w in nodes:
 z=np.load(D/f'gh5_{w}_polar_fast_gram.npz');a=actions(w);co,_=coeff(np.array([float(w)]));fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*a);Cnorm.append(z['cross']/fac);Gnorm.append(z['gram']/(fac[:,:,None]*np.conj(fac[:,None,:])));Pr.append(z['Pr']);acts.append(a)
Cnorm=np.array(Cnorm);Gnorm=np.array(Gnorm);Pr=np.array(Pr);acts=np.array(acts);Rx=nfun(rnodes.astype(float));sort=np.argsort(Rx);Rx=Rx[sort];rnodes=rnodes[sort];Cdiff=[];Pdiff=[]
for w in rnodes:
 r=np.load(D/f'gh5_refscan_{w}.npz');a=actions(w);co,_=coeff(np.array([float(w)]));fac=co[0][None,:]*np.exp(2j*np.pi/(w*1e-6)*a);Cdiff.append((r['cross_slow']-r['cross_slow'][2:3])/fac[None,:,:]);Pdiff.append(r['Pr']-r['Pr'][2:3])
Cdiff=np.array(Cdiff);Pdiff=np.array(Pdiff);dnu=1/32.;Nfft=400000;idx=np.arange(int(np.ceil((1/.0006)/dnu)),int(np.floor((1/.0002)/dnu))+1);nu=idx*dnu;wave=1e6/nu;nv=nfun(wave);co,r=coeff(wave);action=CubicSpline(X,acts,axis=0)(nv);factors=co[:,None,:]*np.exp(2j*np.pi*nu[:,None,None]*action);Cn=CubicSpline(X,Cnorm,axis=0)(nv);baseC=Cn*factors; # frequency x roi x path
pn=CubicSpline(X,Pr,axis=0)(nv);prdelta=CubicSpline(Rx,Pdiff,axis=0)(nv).transpose(1,2,0);cd=CubicSpline(Rx,Cdiff,axis=0)(nv).transpose(1,2,3,0);Cshift=baseC.transpose(1,2,0)[None]+cd*factors.transpose(1,2,0)[None];Psample=np.zeros((len(nu),5));P2=np.zeros_like(Psample);Pstd=np.zeros_like(Psample)
for i in range(13):
 for j in range(i+1):
  g=CubicSpline(X,Gnorm[:,:,i,j],axis=0)(nv)*factors[:,:,i]*np.conj(factors[:,:,j]);term=g.real*(1 if i==j else 2);Psample+=term
  if i<2:P2+=term
  if i==0 and j==0:Pstd+=term/r[:,None]**2
source=np.genfromtxt(R/'wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv',delimiter=',',names=True,encoding='utf-8-sig');L=np.interp(wave,source['wavelength_nm'],source['approx_spectral_radiance_mW_mm2_sr_nm']);weight=L*wave*dnu/nu**2;weight/=weight.sum();Ps=np.sum(Psample*weight[:,None],axis=0);Ps2=np.sum(P2*weight[:,None],axis=0);Pm=np.sum(Pstd*weight[:,None],axis=0);Rshift=np.sum((pn.T[None]+prdelta)*weight[None,None,:],axis=2);csum=Cshift.sum(axis=2);c2=Cshift[:,:,:2].sum(axis=2);c0=Cshift[:,:,0];c1=Cshift[:,:,1];cm=-c0/r[None,None,:]
Cintegrals=np.stack([csum,c2,cm,c0,c1],axis=0);cv=np.linalg.inv(np.vander(shifts/4,5,increasing=True));poly=np.einsum('ts,ksrn->ktrn',cv,Cintegrals);pR=cv@Rshift;opd=np.arange(-100000,100001)*.00008;delta=opd/2;alignment=json.loads((R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/geometry_alignment.json').read_text())['cases']['parallel_aligned'];zero_shift=.5*alignment['sample_minus_reference_opl_mm'];physical_delta=delta+zero_shift;scan=np.zeros((5,5,len(opd)));offset=np.arange(-100000,100001);dc=[Ps,Ps2,Pm,np.zeros(5),np.zeros(5)]
for kind in range(5):
 for t in range(5):
  A=np.zeros((5,Nfft),complex);A[:,idx]=poly[kind,t]*weight*np.exp(-2j*np.pi*nu*(2*zero_shift));A[:,-idx]=np.conj(A[:,idx]);scan[kind]+=(physical_delta/4)[None,:]**t*np.fft.fft(A,axis=1).real[:,offset%Nfft]
 if kind<3:scan[kind]+=dc[kind][:,None]+np.polynomial.polynomial.polyval(physical_delta/4,pR)
 print('synth kind',kind,flush=True)
np.save(OUT/'opd_mm.npy',opd);np.save(OUT/'scan_13_2_mirror_path0_path1.npy',scan);fft=np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(scan[:3],axes=-1),axis=-1),axes=-1)*len(opd);np.save(OUT/'fft_complex_full.npy',fft);freq=np.fft.fftshift(np.fft.fftfreq(len(opd),.00008));valid=(freq>=1/.0006)&(freq<=1/.0002);f=freq[valid];rec=-fft[:2,:,valid].transpose(0,2,1)/fft[2,:,valid].T[None,:,:] if False else np.stack([-fft[t,:,valid].T/fft[2,:,valid].T for t in range(2)]);np.savez_compressed(OUT/'recovered_fft.npz',frequency_per_mm=f,wavelength_nm=1e6/f,recovered=rec)
np.savez_compressed(OUT/'spectral_integrands.npz',nu=nu,source_weight=weight,cross_paths_zeroshift=baseC,Ps=Psample,Ps_two=P2,Ps_mirror=Pstd,Pr=pn,chief_action=action)
# Bounds are numerical controls only; interpolation has known holdout failures outside the measured nodes.
violation=np.max(abs(baseC.sum(axis=2))**2/(np.maximum(Psample*pn,1e-300)));summary={'status':'preliminary diagnostic; NOT fullband acceptance','source':'EQ99X radiance 200–600nm, photons ∝ L_lambda*lambda, common source normalized once','source_nodes_nm':sorted(nodes.tolist()),'mirror_response_nodes_nm':sorted(rnodes.tolist()),'max_energy_inequality_ratio':float(violation),'sample_dc':Ps.tolist(),'reference_dc_at_zero':Rshift[2].tolist(),'std_dc':Pm.tolist(),'frequency_spacing_per_mm':dnu,'periodic_opd_mm':1/dnu,'opd_step_mm':.00008,'samples':len(opd),'source_weights_sum':float(weight.sum()),'constant_400nm_mirror_zero_shift_mm':zero_shift,'mirror_coordinate':'OPD grid centered on the 400nm equal-arm position; common wavelength-independent shift; receiver fixed','caveat':'New 0.008/0.006-degree cavity wedge: 13 direct paths per source mode; 206–207nm source response interpolated, no native source there. Not a proof of fullband convergence.'};(OUT/'diagnostics.json').write_text(json.dumps(summary,indent=2));fig,ax=plt.subplots(2,1,figsize=(12,7))
for j in range(5):ax[0].plot(delta[::20],scan[0,j,::20]+j*.000015,label=f'ROI {j}');ax[1].plot(delta[::20],scan[2,j,::20]+j*.000015)
ax[0].set_ylabel('13-path sample / input');ax[1].set_ylabel('Standard / input');ax[1].set_xlabel('Mirror displacement (mm)');ax[0].legend();fig.tight_layout();fig.savefig(OUT/'interferograms_diagnostic.png',dpi=150);print(json.dumps(summary,indent=2),flush=True)
