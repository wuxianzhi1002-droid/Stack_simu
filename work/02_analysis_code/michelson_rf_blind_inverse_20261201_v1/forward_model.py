"""Blind complex 13-return disk proxy. No sample-path truth or generated coefficients."""
import sys,importlib.util
from pathlib import Path
import numpy as np
from scipy.special import j1, jv
R=Path(__file__).resolve().parents[3];Q=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';sp=importlib.util.spec_from_file_location('frozen_interfaces',Q);it=importlib.util.module_from_spec(sp);sys.modules[sp.name]=it;sp.loader.exec_module(it)
LO=np.array([95.,-.015,-.015,20.,1.,30.,30.]);HI=np.array([105.,.015,.015,40.,20.,50.,50.]);SCALE=np.array([.1,.001,.001,10.,10.,10.,10.]);FD=np.array([1e-6,1e-7,1e-7,1e-4,1e-4,1e-4,1e-4]);CENTERS=np.array([[0,0],[-250,0],[250,0],[0,-250],[0,250]],float);RADIUS_UM=100.
def glass(w):
 u=(w/1000)**2;return np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def coefficients(w,film):
 n=glass(w);ns=it.indices(w,reference=1.);rw=it.rt(w,ns[1:],film,polarization='s')[0];r0=(n-1)/(n+1);tt=4*n/(1+n)**2;return r0,tt,rw
def reflect(w,u,phase_sign=1):
 w=np.asarray(w,dtype=float);u=np.asarray(u,dtype=float);r0,tt,rw=coefficients(w,u[3:]);slope=np.tan(np.deg2rad(u[1:3]));local_nm=(u[0]+CENTERS@slope)*1000.;q=4*np.pi/w;R=np.broadcast_to(r0,(5,len(w))).astype(complex).copy();base=tt*rw;rb=-r0;unit=np.exp(1j*phase_sign*local_nm[:,None]*q[None,:]);term=base[None,:]*unit;arg=q*RADIUS_UM*1000*np.linalg.norm(slope)
 for j in range(1,13):
  x=j*arg;disk=np.ones_like(x);nz=abs(x)>1e-12;disk[nz]=2*j1(x[nz])/x[nz];R+=term*disk[None,:];term*=rb[None,:]*rw[None,:]*unit
 return R
class Dataset:
 def __init__(self,path,band=(200.,600.),stride=1,offset=0):
  z=np.load(path);wave=z['wavelength_nm'];valid=np.flatnonzero((wave>=band[0])&(wave<=band[1]));self.ix=valid[offset::stride];self.w=wave[self.ix];self.sample=z['sample_fft'][:,self.ix];self.standard=z['standard_fft'][:,self.ix];self.sigma=z['sigma_fixed'];self.calls=0;self.band=band;self.stride=stride
 def residual(self,u):
  self.calls+=1;r=reflect(self.w,u);v=(self.sample+self.standard*r)/self.sigma[:,None];return np.r_[v.real.ravel(),v.imag.ravel()]/np.sqrt(v.size*2)
 def cost(self,u):
  v=self.residual(u);return float(v@v)

def reflect_with_jac(w,u):
 w=np.asarray(w,dtype=float);u=np.asarray(u,dtype=float);r0,tt,rw=coefficients(w,u[3:]);der=[]
 for k in range(4):
  fp=u[3:].copy();fm=fp.copy();fp[k]+=FD[k+3];fm[k]-=FD[k+3];der.append((coefficients(w,fp)[2]-coefficients(w,fm)[2])/(2*FD[k+3]))
 dr=np.array(der);slope=np.tan(np.deg2rad(u[1:3]));ds=(1+slope*slope)*np.pi/180.;local_nm=(u[0]+CENTERS@slope)*1000.;q=4*np.pi/w;out=np.broadcast_to(r0,(5,len(w))).astype(complex).copy();J=np.zeros((7,5,len(w)),complex);unit=np.exp(1j*local_nm[:,None]*q[None,:]);term=(tt*rw)[None,:]*unit;rad=np.linalg.norm(slope);arg=q*RADIUS_UM*1000*rad
 for j in range(1,13):
  x=j*arg;disk=np.ones_like(x);dd=np.zeros_like(x);nz=abs(x)>1e-10;disk[nz]=2*j1(x[nz])/x[nz];dd[nz]=-2*jv(2,x[nz])/x[nz];component=term*disk[None,:];out+=component;J[0]+=component*(1j*j*q*1000)[None,:]
  for b in range(2):
   J[b+1]+=component*(1j*j*q*1000*CENTERS[:,b,None]*ds[b]);
   if rad>1e-14:J[b+1]+=term*dd[None,:]*(j*q*RADIUS_UM*1000*slope[b]/rad*ds[b])[None,:]
  for k in range(4):J[k+3]+=component*j*(dr[k]/rw)[None,:]
  term*=(-r0*rw)[None,:]*unit
 return out,J
def residual_and_jac(dataset,u):
 dataset.calls+=1;r,j=reflect_with_jac(dataset.w,u);v=(dataset.sample+dataset.standard*r)/dataset.sigma[:,None];g=dataset.standard[None,:,:]*j/dataset.sigma[None,:,None];norm=np.sqrt(v.size*2);res=np.r_[v.real.ravel(),v.imag.ravel()]/norm;J=np.concatenate([g.real.reshape(7,-1),g.imag.reshape(7,-1)],axis=1).T/norm;return res,J
