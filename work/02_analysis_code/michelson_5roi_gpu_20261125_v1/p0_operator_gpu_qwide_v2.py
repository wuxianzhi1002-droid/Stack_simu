"""Reusable vector RF->P0 main-branch operator for fixed P0 16mm grid.
Engineering interfaces match saved propagation. No ghost/aperture qualification.
"""
import json
from pathlib import Path
import cupy as np, cufinufft as finufft
from gpu_zoom_v1 import GpuZoomFFT as ZoomFFT
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'
class P0OperatorGPUWide:
 def __init__(self,meta,dx=1.6e-3/512,pad=16):
  N=512;Nin=N*pad;L=Nin*dx;self.N=N;self.Nin=Nin;self.dx=dx;self.n=meta['medium_index'];self.k=2*np.pi/(meta['wavelength_nm']*1e-9);n=self.n;k=self.k
  G=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));P=G['p0_frame'];B0=np.column_stack([np.asarray(P['x_global']),np.asarray(P['y_global']),np.asarray(P['z_global'])]);o0=np.array(P['origin_mm'])*1e-3;pl=meta['planes'];B=np.array(pl['15']['R']);o15=np.array(pl['15']['origin_mm'])*1e-3;o13=np.array(pl['13']['origin_mm'])*1e-3;o10=np.array(pl['10']['origin_mm'])*1e-3;n13=np.array(pl['13']['R'])[:,2];n10=np.array(pl['10']['R'])[:,2]
  support=json.loads((R/'p0_support_scan_02/report.json').read_text(encoding='utf8'));rr=next(t for t in support['rows'] if abs(t['wavelength_nm']-meta['wavelength_nm'])<1e-9);kstep=2*np.pi/L
  def axis(bounds):
   lo,hi=bounds;ii=np.arange(int(np.ceil((lo-.0005)*k/kstep)),int(np.floor((hi+.0005)*k/kstep))+1);return ii/L
  fx=axis([rr['accepted_rf_qx_range'][0]-.004,rr['accepted_rf_qx_range'][1]+.004]);fy=axis([rr['accepted_rf_qy_range'][0]-.004,rr['accepted_rf_qy_range'][1]+.004]);self.zx=ZoomFFT(N,[fx[0],fx[-1]+1/L],m=len(fx),fs=1/dx);self.zy=ZoomFFT(N,[fy[0],fy[-1]+1/L],m=len(fy),fs=1/dx)
  kx,ky=np.meshgrid(2*np.pi*fx,2*np.pi*fy);kx=kx.ravel();ky=ky.ravel();kz=-np.sqrt((n*k)**2-kx*kx-ky*ky);kin=np.stack([kx,ky,kz],axis=-1)@B.T;di=kin/(n*k)
  def dot(v,a):return np.einsum('...i,i->...',v,a)
  nn=n13*np.sign(np.mean(dot(di,n13)));ci=dot(di,nn);tang=n*(di-ci[...,None]*nn);ct=np.sqrt(1-np.sum(tang*tang,axis=-1));trans=tang+ct[...,None]*nn;s1=np.cross(di,nn);s1/=np.linalg.norm(s1,axis=-1)[...,None];pi1=np.cross(s1,di);pt1=np.cross(s1,trans);ts=2*n*ci/(n*ci+ct);tp=2*n*ci/(ci+n*ct)
  nn=n10*np.sign(np.mean(dot(trans,n10)));ci2=dot(trans,nn);co=np.sqrt(1-(1-ci2*ci2)/n**2);dout=trans-2*ci2[...,None]*nn;s2=np.cross(trans,nn);s2/=np.linalg.norm(s2,axis=-1)[...,None];pi2=np.cross(s2,trans);pr2=np.cross(s2,dout);rs=(ci2-n*co)/(ci2+n*co);rp=(n*ci2-co)/(n*ci2+co)
  q=k*(dout@B0);outputN=1536;side=.016;odx=side/outputN;mask=(abs(q[...,0]*odx)<np.pi)&(abs(q[...,1]*odx)<np.pi)&((q[...,0]/k)**2+(q[...,1]/k)**2<=.009**2);edge=mask.reshape(len(fy),len(fx))
  if edge[0].any() or edge[-1].any() or edge[:,0].any() or edge[:,-1].any():raise ValueError('source frequency box clips accepted P0 support')
  phase=np.exp(1j*(np.einsum('...i,i->...',kin,o13-o15)+k*np.einsum('...i,i->...',trans,o10-o13)+k*np.einsum('...i,i->...',dout,o0-o10)))*np.exp(1j*(kx+ky)*(N//2)*dx)
  self.kx=kx;self.ky=ky;self.kz=kz;self.B=B;self.B0=B0;self.s1=s1;self.pi1=pi1;self.pt1=pt1;self.ts=ts;self.tp=tp;self.s2=s2;self.pi2=pi2;self.pr2=pr2;self.rs=rs;self.rp=rp;self.phase=phase;self.mask=mask;self.x=(np.arange(outputN)-outputN//2)*odx
  self.plan=finufft.Plan(1,(outputN,outputN),n_trans=2,eps=1e-10,isign=1,dtype='complex128');self.plan.setpts(np.ascontiguousarray((q[...,1]*odx)[mask]),np.ascontiguousarray((q[...,0]*odx)[mask]))
 def apply(self,field):
  if field.shape!=(2,self.N,self.N):raise ValueError('expected RF tangential field')
  f=self.zy(self.zx(field,axis=-1),axis=-2).reshape(2,-1)/self.Nin**2;ez=-(self.kx*f[0]+self.ky*f[1])/self.kz;E=np.stack((f[0],f[1],ez),axis=-1)@self.B.T
  es=np.sum(E*self.s1,axis=-1);ep=np.sum(E*self.pi1,axis=-1);Et=self.ts[...,None]*es[...,None]*self.s1+self.tp[...,None]*ep[...,None]*self.pt1
  es=np.sum(Et*self.s2,axis=-1);ep=np.sum(Et*self.pi2,axis=-1);Er=self.rs[...,None]*es[...,None]*self.s2+self.rp[...,None]*ep[...,None]*self.pr2
  coeff=np.stack([np.einsum('...i,i->...',Er,self.B0[:,0]),np.einsum('...i,i->...',Er,self.B0[:,1])])*self.phase
  return self.plan.execute(np.ascontiguousarray(coeff[:,self.mask]))
