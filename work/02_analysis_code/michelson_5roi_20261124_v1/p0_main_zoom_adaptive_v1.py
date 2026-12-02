"""Single-mode vector plane-wave propagation: RF lower plane to P0 main branch.
Infinite planar interfaces; angular-spectrum representation and FINUFFT type 1.
Not a treatment of ghost, RF feedback, finite apertures, whole source or spectrum.
"""
import json,argparse,hashlib
from pathlib import Path
import numpy as np, finufft
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3]; R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'
D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--rf-run',required=True);p.add_argument('--pad',type=int,choices=[1,2,4,8,16],required=True);p.add_argument('--run',required=True);args=p.parse_args()
OUT=R/args.run;OUT.mkdir(parents=True,exist_ok=False)
meta=json.loads((D/f'field_{args.wavelength:.6f}.json').read_text(encoding='utf8')); G=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));P=G['p0_frame']; B0=np.column_stack([P['x_global'],P['y_global'],P['z_global']]); o0=np.array(P['origin_mm'])*1e-3
pl=meta['planes']; B=np.array(pl['15']['R']);o15=np.array(pl['15']['origin_mm'])*1e-3;o13=np.array(pl['13']['origin_mm'])*1e-3;o10=np.array(pl['10']['origin_mm'])*1e-3
n13=np.array(pl['13']['R'])[:,2];n10=np.array(pl['10']['R'])[:,2]; n=float(meta['medium_index']);k=2*np.pi/(args.wavelength*1e-9);Z=376.730313668
with np.load(R/args.rf_run/'rf_return_central_400nm.npz') as z: field=z['field'].copy();xx=z['x_m'].copy()
N=field.shape[-1];Nin=N*args.pad;dx=xx[1]-xx[0]; L=Nin*dx;kstep=2*np.pi/L
# Source-frequency bounds from independent 93-node direction support scan,
# with 5e-4 k0 padding on each edge. Reject boundary acceptance below.
support=json.loads((R/'p0_support_scan_02/report.json').read_text(encoding='utf8'));rr=next(t for t in support['rows'] if abs(t['wavelength_nm']-args.wavelength)<1e-9)
def freq_axis(bounds):
 lo,hi=bounds;ii=np.arange(int(np.ceil((lo-.0005)*k/kstep)),int(np.floor((hi+.0005)*k/kstep))+1);return ii/L
fx=freq_axis(rr['accepted_rf_qx_range']);fy=freq_axis(rr['accepted_rf_qy_range'])
zx=ZoomFFT(N,[fx[0],fx[-1]+1/L],m=len(fx),fs=1/dx);zy=ZoomFFT(N,[fy[0],fy[-1]+1/L],m=len(fy),fs=1/dx)
kx,ky=np.meshgrid(2*np.pi*fx,2*np.pi*fy);kx=kx.ravel();ky=ky.ravel();kz=-np.sqrt((n*k)**2-kx*kx-ky*ky);kin=np.stack([kx,ky,kz],axis=-1)@B.T;di=kin/(n*k)
def dot(v,a):return np.einsum('...i,i->...',v,a)
def components(di,norm,n1,n2):
 norm=norm*np.sign(np.mean(dot(di,norm)));ci=dot(di,norm); tangent=n1/n2*(di-ci[...,None]*norm); ct=np.sqrt(1-np.sum(tangent*tangent,axis=-1)); dt=tangent+ct[...,None]*norm
 s=np.cross(di,norm);s/=np.linalg.norm(s,axis=-1)[...,None];pi=np.cross(s,di);pt=np.cross(s,dt)
 ts=2*n1*ci/(n1*ci+n2*ct);tp=2*n1*ci/(n2*ci+n1*ct)
 return dt,s,pi,pt,ts,tp
trans,s1,pi1,pt1,ts,tp=components(di,n13,n,1);nn=n10*np.sign(np.mean(dot(trans,n10))); ci=dot(trans,nn); co=np.sqrt(1-(1-ci*ci)/n**2); dout=trans-2*ci[...,None]*nn
s2=np.cross(trans,nn);s2/=np.linalg.norm(s2,axis=-1)[...,None];pi2=np.cross(s2,trans);pr2=np.cross(s2,dout);rs=(ci-n*co)/(ci+n*co);rp=(n*ci-co)/(n*ci+co)
q=k*(dout@B0); outputN=1024;side=16e-3; odx=side/outputN
mask=(abs(q[...,0]*odx)<np.pi)&(abs(q[...,1]*odx)<np.pi)
edge=mask.reshape(len(fy),len(fx));
if edge[0].any() or edge[-1].any() or edge[:,0].any() or edge[:,-1].any():raise ValueError('Adaptive source frequency box clips accepted support')
phase=np.exp(1j*(np.einsum('...i,i->...',kin,o13-o15)+k*np.einsum('...i,i->...',trans,o10-o13)+k*np.einsum('...i,i->...',dout,o0-o10)))
phase*=np.exp(1j*(kx+ky)*(N//2)*dx)
outputs=[];stats=[]
for pol in range(2):
 fft=zy(zx(field[pol],axis=-1),axis=-2).reshape(2,-1)/Nin**2
 ez=-(kx*fft[0]+ky*fft[1])/kz; E=np.stack((fft[0],fft[1],ez),axis=-1)@B.T
 es=np.sum(E*s1,axis=-1); ep=np.sum(E*pi1,axis=-1); Et=ts[...,None]*es[...,None]*s1+tp[...,None]*ep[...,None]*pt1
 es=np.sum(Et*s2,axis=-1);ep=np.sum(Et*pi2,axis=-1); Er=rs[...,None]*es[...,None]*s2+rp[...,None]*ep[...,None]*pr2
 Hr=np.cross(dout,Er)/Z
 coeff=np.stack([np.einsum('...i,i->...',Er,B0[:,0]),np.einsum('...i,i->...',Er,B0[:,1]),np.einsum('...i,i->...',Hr,B0[:,0]),np.einsum('...i,i->...',Hr,B0[:,1])])*phase
 all_power=np.sum(abs(coeff[:2])**2); dropped=float(np.sum(abs(coeff[:2,~mask])**2)/all_power)
 qx=np.ascontiguousarray((q[...,0]*odx)[mask]);qy=np.ascontiguousarray((q[...,1]*odx)[mask]);c=np.ascontiguousarray(coeff[:,mask]);plan=finufft.Plan(1,(outputN,outputN),n_trans=4,eps=1e-10,isign=1,dtype='complex128',nthreads=2);plan.setpts(qy,qx);result=plan.execute(c)
 intensity=.5*np.real(result[0]*result[3].conj()-result[1]*result[2].conj()); x=(np.arange(outputN)-outputN//2)*odx;X,Y=np.meshgrid(x,x); power=float(np.sum(intensity)*odx**2)
 cx=float(np.sum(intensity*X)*odx**2/power);cy=float(np.sum(intensity*Y)*odx**2/power)
 rmsx=float(np.sqrt(np.sum(intensity*(X-cx)**2)*odx**2/power));rmsy=float(np.sqrt(np.sum(intensity*(Y-cy)**2)*odx**2/power))
 border=np.ones((outputN,outputN),bool);border[16:-16,16:-16]=False
 stats.append({'polarization':pol,'power_flux_W':power,'centroid_mm':[cx*1e3,cy*1e3],'rms_mm':[rmsx*1e3,rmsy*1e3],'edge16_flux_fraction':float(np.sum(intensity[border])*odx**2/power),'spectral_E2_outside_output_Nyquist_fraction':dropped,'min_flux_density':float(np.min(intensity))})
 outputs.append(result)
np.savez_compressed(OUT/'p0_main_field.npz',fields=np.array(outputs),x_m=x)
report={'wavelength_nm':args.wavelength,'rf_run':args.rf_run,'scope':'Specified saved GH5 source mode, two independent polarizations, main reflection at pickoff surface 10; infinite planes, lossless nominal material; 16 mm output window. FTS not simulated. Flux retains original per-mode 1W nominal incident normalization, not source absolute output.','input_frequency_box_k0':[[float(2*np.pi*fx[0]/k),float(2*np.pi*fx[-1]/k)],[float(2*np.pi*fy[0]/k),float(2*np.pi*fy[-1]/k)]],'support_scan_padding_k0':.0005,'transform':'two-axis ZoomFFT','input_zero_pad_factor':args.pad,'input_period_mm':L*1e3,'output_window_mm':side*1e3,'output_grid':outputN,'output_pixel_um':odx*1e6,'stats':stats,'p0_frame':P,'known_limits':['No first ghost propagation, finite apertures, surface-13 feedback, source-mode ensemble or wavelength interpolation.','Output angular frequencies outside Nyquist dropped; Fourier replicas and finite window need numerical checks.','Scalar raw field norm alone is not flux.'],'file_sha256':hashlib.sha256((OUT/'p0_main_field.npz').read_bytes()).hexdigest()}
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
