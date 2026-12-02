"""Candidate fast conjugate-plane LCT; compare with saved 400nm full wave.
Ideal paraxial spherical relay with constant Jones fold and plate. Fixed FTS
pupil included, but finite primary/fold apertures and spatially varying slab
phase omitted; this is a numerical test, not a validated fast system.
"""
import json,time,argparse
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--p0-run',required=True);p.add_argument('--p0-file',default='p0_main_field.npz');p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);args=p.parse_args();O=R/args.run;O.mkdir(parents=True,exist_ok=False)
meta=json.loads((D/f'field_{args.wavelength:.6f}.json').read_text(encoding='utf8'))
with np.load(R/args.p0_run/args.p0_file) as z:source=z['fields'][:,:2].copy();x=z['x_m'].copy()
with np.load(R/args.jones_run/'transfer.npz') as z:Ja=z['J_reflected'].copy();Jb=z['J_transmitted'].copy();qx=z['qx'].copy();qy=z['qy'].copy()
g=json.loads((R/'unified_geometry_02/geometry.json').read_text(encoding='utf8'));fgeom=json.loads((R/'folded_layout_02/layout.json').read_text(encoding='utf8'));pm=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text(encoding='utf8'));cent=np.array(pm['fixed_fiber_centers_mm'])*1e-3;xx=cent[0,0]+np.arange(-80,81)*5e-6;yy=cent[0,1]+np.arange(-80,81)*5e-6
N=len(x);dx=x[1]-x[0];wl=args.wavelength*1e-9;k=2*np.pi/wl;L1=g['mirror_z_from_p1_mm']*1e-3;L2=4.;focal=2.
n=meta['medium_index'];ciP=pm['plate_normal'][2];siP=pm['plate_normal'][0];t=pm['plate_thickness_mm']*1e-3;root=np.sqrt(n*n-1+ciP*ciP);fp=ciP/root-1;fpp=(n*n-1)/root**3;hx=t*(fpp*siP*siP-fp*ciP);hy=-t*fp*ciP
plate_shift=-t*fp*siP;Lx=L2-hx;Ly=L2-hy;Ax=1-Lx/focal;Ay=1-Ly/focal;Bx=L1+Lx-L1*Lx/focal;By=L1+Ly-L1*Ly/focal;DD=1-L1/focal
X,Y=np.meshgrid(x,x);input_phase=np.exp(.5j*k*(Ax*X*X/Bx+Ay*Y*Y/By));ox,oy=np.meshgrid(xx-plate_shift,yy);outphase=np.exp(.5j*k*DD*(ox*ox/Bx+oy*oy/By));fx=(xx-plate_shift)/(wl*Bx);fy=(yy)/(wl*By);zx=ZoomFFT(N,[fx[0],fx[-1]+fx[1]-fx[0]],m=len(fx),fs=1/dx);zy=ZoomFFT(N,[fy[0],fy[-1]+fy[1]-fy[0]],m=len(fy),fs=1/dx);px=np.exp(2j*np.pi*fx*(N//2)*dx);py=np.exp(2j*np.pi*fy*(N//2)*dx)
# Same nominal constant mirror and chief fold polarization model as full wave.
nf=np.array(fgeom['fold_normal_p1']);dout=np.array([0.,1.,0.]);din=dout-2*np.dot(dout,nf)*nf;s=np.cross(din,nf);s/=np.linalg.norm(s);pi=np.cross(s,din);po=np.cross(s,dout);ci=abs(np.dot(din,nf));metal=.7+7j;ct=np.sqrt(1-(1-ci**2)/metal**2);rs=(ci-metal*ct)/(ci+metal*ct);rp=(metal*ci-ct)/(metal*ci+ct);ib=np.array([[1.,0.,-din[0]/din[2]],[0.,1.,0.]]).T;ob=np.array(fgeom['fiber_plane_basis_x']+fgeom['fiber_plane_basis_y']).reshape(2,3).T;Jfold=ob.T@(rs*np.outer(s,s)+rp*np.outer(po,pi))@ib
n=meta['medium_index'];ciP=pm['plate_normal'][2];ctP=np.sqrt(1-(1-ciP*ciP)/n**2);ts=4*n*ciP*ctP/(ciP+n*ctP)**2;tp=4*n*ciP*ctP/(n*ciP+ctP)**2;Jconst=np.diag([tp,ts])@Jfold*((1-metal)/(1+metal));qz=np.sqrt(1-qx*qx-qy*qy);Xabs,Yabs=np.meshgrid(xx,yy);masks=[(Xabs-c[0])**2+(Yabs-c[1])**2<=(100e-6)**2 for c in cent];pix=5e-6;Z=376.730313668

# Two-stage isolated Fresnel propagation with the actual primary aperture
# and spherical sag.  Fold aperture is omitted; plate angular phase is
# retained to quadratic order.  No adjustment is fitted to saved wave data.
M=2*int(np.floor(.013/dx))+1;mx=(np.arange(M)-M//2)*dx;MX,MY=np.meshgrid(mx,mx);mr2=MX*MX+MY*MY;mask_m=mr2<=.013**2;sag=-mr2/(4*(1+np.sqrt(1-mr2/16)))
fx1=mx/(wl*L1);zx1=ZoomFFT(N,[fx1[0],fx1[-1]+fx1[1]-fx1[0]],m=M,fs=1/dx);zy1=ZoomFFT(N,[fx1[0],fx1[-1]+fx1[1]-fx1[0]],m=M,fs=1/dx);p1=np.exp(2j*np.pi*fx1*(N//2)*dx);pre1=np.exp(.5j*k*(X*X+Y*Y)/L1);post1=np.exp(.5j*k*mr2/L1)
Lx=4-hx;Ly=4-hy;fx2=(xx-plate_shift)/(wl*Lx);fy2=(yy)/(wl*Ly);zx2=ZoomFFT(M,[fx2[0],fx2[-1]+fx2[1]-fx2[0]],m=len(fx2),fs=1/dx);zy2=ZoomFFT(M,[fy2[0],fy2[-1]+fy2[1]-fy2[0]],m=len(fy2),fs=1/dx);p2x=np.exp(2j*np.pi*fx2*(M//2)*dx);p2y=np.exp(2j*np.pi*fy2*(M//2)*dx);pre2=mask_m*np.exp(2j*k*sag+.5j*k*(MX*MX/Lx+MY*MY/Ly));post2=np.exp(.5j*k*(ox*ox/Lx+oy*oy/Ly))
def trans(F):
 E=np.fft.ifft2(F,axes=(-2,-1));E=np.einsum('ij,jyx->iyx',Jconst,E)
 primary=zy1(zx1(E*pre1,axis=-1),axis=-2);primary*=p1[None,:,None]*p1[None,None,:]*post1[None]*dx**2/(1j*wl*L1)
 out=zy2(zx2(primary*pre2,axis=-1),axis=-2);out*=p2y[None,:,None]*p2x[None,None,:];return out*post2[None]*dx**2/(1j*wl*np.sqrt(Lx*Ly))
def power(E):return np.array([np.sum(abs(E[:,m])**2)*pix**2/(2*Z) for m in masks])
def cross(A,B):return np.array([np.sum(A[:,m]*B[:,m].conj())*pix**2/(2*Z) for m in masks])

from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
slow=np.linspace(-.008,.008,9);checks=np.array([-.0071,-.0033,.0012,.0064]);opd=np.arange(-100000,100001)*80e-9;out={'opd_m':opd,'slow_opd_m':slow,'check_opd_m':checks};results=[];start=time.perf_counter()
for pol in range(2):
 F=np.fft.fft2(source[pol],axes=(-2,-1));fa=np.einsum('yxij,jyx->iyx',Ja,F);fb=np.einsum('yxij,jyx->iyx',Jb,F);A=trans(fa);pa=power(A);cl=[];pb=[];test=[]
 for i,sopd in enumerate(np.r_[slow,checks]):
  B=trans(fb*np.exp(1j*k*qz*sopd));C=cross(A,B)*np.exp(1j*k*sopd);P=power(B)
  if i<len(slow):cl.append(C);pb.append(P)
  else:test.append((C,P))
  print('mode',pol,'point',i,flush=True)
 cs=CubicSpline(slow,np.array(cl),axis=0);ps=CubicSpline(slow,np.array(pb),axis=0);err=max(float(np.max(abs(cs(t)-v[0])/np.maximum(pa,1e-300))) for t,v in zip(checks,test));slowc=cs(opd);pbi=ps(opd);raw=pa[None,:]+pbi+2*np.real(slowc*np.exp(-1j*k*opd)[:,None]);L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);spec=abs(rfft(raw-(pa[None,:]+pbi),n=L,axis=0));near=(freq>1/wl-300)&(freq<1/wl+300);ff=freq[near];ss=spec[near];lines=[]
 for ch in range(5):
  v=ss[:,ch];j=np.argmax(v);h=v[j]/2;lo=hi=j
  while lo>0 and v[lo]>=h:lo-=1
  while hi<len(v)-1 and v[hi]>=h:hi+=1
  left=np.interp(h,[v[lo],v[lo+1]],[ff[lo],ff[lo+1]]);right=np.interp(h,[v[hi],v[hi-1]],[ff[hi],ff[hi-1]]);lines.append({'fwhm_nm':float((1/left-1/right)*1e9),'center_nm':float(1e9/ff[j])})
 out[f'arm_a_W_pol{pol}']=pa;out[f'arm_b_slow_W_pol{pol}']=np.array(pb);out[f'cross_slow_pol{pol}']=np.array(cl);out[f'raw_pol{pol}']=raw;out[f'fiber_field_a_pol{pol}']=A;results.append({'polarization':pol,'arm_a_W':pa.tolist(),'slow_cross_error_normalized':err,'lines':lines})
np.savez_compressed(O/'mode_data.npz',**out)
r={'scope':'Working-mode result, same fixed 0.5deg folded design, two-stage Fresnel with 13mm primary, nominal chief fold Jones and quadratic plate phase. Fold aperture and full angle-dependent plate omitted; fast comparison is limited to currently saved controls. Not complete full-source, ghost, absolute power, or final scientific validation.','wavelength_nm':args.wavelength,'p0_run':args.p0_run,'p0_file':args.p0_file,'jones_run':args.jones_run,'seconds':time.perf_counter()-start,'results':results}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
