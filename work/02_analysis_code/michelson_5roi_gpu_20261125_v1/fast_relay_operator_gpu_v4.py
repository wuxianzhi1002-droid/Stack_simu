"""Reusable two-stage finite-primary Fresnel relay/Jones operator.
Fixed candidate layout; fold aperture omitted and plate phase quadratic.
"""
import json
from pathlib import Path
import numpy as host
import cupy as np
from gpu_zoom_v1 import GpuZoomFFT as ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'
class FastRelayGPU:
 def __init__(self,meta,jones_path,N=1024,side=.016):
  with host.load(jones_path) as z:self.Ja=np.asarray(z['J_reflected']);self.Jb=np.asarray(z['J_transmitted']);qx=np.asarray(z['qx']);qy=np.asarray(z['qy'])
  if qx.shape!=(N,N):raise ValueError('Jones grid differs from P0')
  self.N=N;self.dx=side/N;dx=self.dx;self.wl=meta['wavelength_nm']*1e-9;wl=self.wl;self.k=2*np.pi/wl;k=self.k;self.qz=np.sqrt(1-qx*qx-qy*qy)
  g=json.loads((R/'unified_geometry_02/geometry.json').read_text(encoding='utf8'));fg=json.loads((R/'folded_layout_02/layout.json').read_text(encoding='utf8'));pm=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text(encoding='utf8'));cent=np.array(pm['fixed_fiber_centers_mm'])*1e-3;xx=cent[0,0]+np.arange(-80,81)*5e-6;yy=cent[0,1]+np.arange(-80,81)*5e-6
  x=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(x,x);L1=g['mirror_z_from_p1_mm']*1e-3;n=meta['medium_index'];ci=pm['plate_normal'][2];si=pm['plate_normal'][0];t=pm['plate_thickness_mm']*1e-3;root=np.sqrt(n*n-1+ci*ci);fp=ci/root-1;fpp=(n*n-1)/root**3;hx=t*(fpp*si*si-fp*ci);hy=-t*fp*ci;shift=-t*fp*si
  nf=np.array(fg['fold_normal_p1']);dout=np.array([0.,1.,0.]);din=dout-2*np.dot(dout,nf)*nf;s=np.cross(din,nf);s/=np.linalg.norm(s);pi=np.cross(s,din);po=np.cross(s,dout);cif=abs(np.dot(din,nf));metal=.7+7j;ct=np.sqrt(1-(1-cif*cif)/metal**2);rs=(cif-metal*ct)/(cif+metal*ct);rp=(metal*cif-ct)/(metal*cif+ct);ib=np.stack((np.stack((np.asarray(1.),np.asarray(0.),-din[0]/din[2])),np.stack((np.asarray(0.),np.asarray(1.),np.asarray(0.))))).T;ob=np.array(fg['fiber_plane_basis_x']+fg['fiber_plane_basis_y']).reshape(2,3).T;J=ob.T@(rs*np.outer(s,s)+rp*np.outer(po,pi))@ib;ctP=np.sqrt(1-(1-ci*ci)/n**2);ts=4*n*ci*ctP/(ci+n*ctP)**2;tp=4*n*ci*ctP/(n*ci+ctP)**2;self.Jconst=np.diag(np.stack([tp,ts]))@J*((1-metal)/(1+metal))
  M=2*int(np.floor(.013/dx))+1;mx=(np.arange(M)-M//2)*dx;MX,MY=np.meshgrid(mx,mx);mr2=MX*MX+MY*MY;ap=mr2<=.013**2;sag=-mr2/(4*(1+np.sqrt(1-mr2/16)));freq=mx/(wl*L1);self.zx1=ZoomFFT(N,[freq[0],freq[-1]+freq[1]-freq[0]],m=M,fs=1/dx);self.zy1=ZoomFFT(N,[freq[0],freq[-1]+freq[1]-freq[0]],m=M,fs=1/dx);self.p1=np.exp(2j*np.pi*freq*(N//2)*dx);self.pre1=np.exp(.5j*k*(X*X+Y*Y)/L1);self.post1=np.exp(.5j*k*mr2/L1)*dx**2/(1j*wl*L1)
  Lx=4-hx;Ly=4-hy;fx=(xx-shift)/(wl*Lx);fy=yy/(wl*Ly);self.zx2=ZoomFFT(M,[fx[0],fx[-1]+fx[1]-fx[0]],m=len(fx),fs=1/dx);self.zy2=ZoomFFT(M,[fy[0],fy[-1]+fy[1]-fy[0]],m=len(fy),fs=1/dx);self.px=np.exp(2j*np.pi*fx*(M//2)*dx);self.py=np.exp(2j*np.pi*fy*(M//2)*dx);self.pre2=ap*np.exp(2j*k*sag+.5j*k*(MX*MX/Lx+MY*MY/Ly));ox,oy=np.meshgrid(xx-shift,yy);self.post2=np.exp(.5j*k*(ox*ox/Lx+oy*oy/Ly))*dx**2/(1j*wl*np.sqrt(Lx*Ly))
  hc=host.asarray(pm['fixed_fiber_centers_mm'])*1e-3;hx=hc[0,0]+host.arange(-80,81)*5e-6;hy=hc[0,1]+host.arange(-80,81)*5e-6;Xabs,Yabs=host.meshgrid(hx,hy);self.masks=np.asarray(host.stack([(Xabs-c[0])**2+(Yabs-c[1])**2<=(100e-6)**2 for c in hc]));self.factor=(5e-6)**2/(2*376.730313668)
 def spectral(self,E):
  F=np.fft.fft2(E,axes=(-2,-1));return np.einsum('yxij,jyx->iyx',self.Ja,F),np.einsum('yxij,jyx->iyx',self.Jb,F)
 def apply(self,F):
  E=np.fft.ifft2(F,axes=(-2,-1));E=np.einsum('ij,jyx->iyx',self.Jconst,E);m=self.zy1(self.zx1(E*self.pre1,axis=-1),axis=-2);m*=self.p1[None,:,None]*self.p1[None,None,:]*self.post1[None];out=self.zy2(self.zx2(m*self.pre2,axis=-1),axis=-2);out*=self.py[None,:,None]*self.px[None,None,:];return out*self.post2[None]
 def powers(self,A):return np.stack([np.sum(abs(A[:,mask])**2)*self.factor for mask in self.masks])
 def crosses(self,A,B):return np.stack([np.sum(A[:,mask]*B[:,mask].conj())*self.factor for mask in self.masks])
