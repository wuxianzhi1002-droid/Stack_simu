"""Identical complex likelihood for A/B/C/D; never reads simulation truth."""
import sys,importlib.util,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];Q=R/"work/02_analysis_code/michelson_rf_blind_inverse_20261201_v1/forward_model.py"
s=importlib.util.spec_from_file_location("old_inverse",Q);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
from coupling_surrogate import disk
from coupling_second import disk2
class Model:
 def __init__(self,obs,group,coupling=None,stride=1,second=None):
  z=np.load(obs);self.w=z["wavelength_nm"][::stride];self.sample=z["sample_fft"][:,::stride];self.standard=z["standard_fft"][:,::stride];self.sigma=z["sigma_fixed"];self.nfull=len(z["wavelength_nm"]);self.group=group;self.coupling=coupling;self.second=second;self.calls=0
  self.prior=json.loads((Path(obs).parent/"film_measurement.json").read_text()) if group in "CD" else None
  if group in "BD" and coupling is None:raise ValueError("independent verified coupling required")
 def reflect(self,w,u):
  r=m.reflect(w,u)
  if self.group in "BD":
   r0,tt,rw=m.coefficients(w,u[3:]);local=(u[0]+m.CENTERS@np.tan(np.deg2rad(u[1:3])))*1000;phase=np.exp(1j*4*np.pi/w[None,:]*local[:,None])
   for order,coupling,fn in [(1,self.coupling,disk),(2,self.second,disk2)]:
    if coupling is None:continue
    k=coupling(w,*u[:3]);r+=(tt*rw*(-r0*rw)**(order-1))[None,:]*phase**order*(k-fn(w,u[1],u[2])[None,:])
  return r
 def point(self,u):
  self.calls+=1;v=(self.sample+self.standard*self.reflect(self.w,u))/self.sigma[:,None];r=np.r_[v.real.ravel(),v.imag.ravel()]/np.sqrt(v.size*2)
  if self.prior:r=np.r_[r,(u[3:]-np.asarray(self.prior["measured_nm"]))/np.asarray(self.prior["sigma_nm"])/np.sqrt(2*5*self.nfull)]
  return r
 def pointcost(self,u):
  r=self.point(u);return r@r
 def finite(self,u,operator):
  self.calls+=1;pred=operator.project(self.reflect(operator.wave,u));v=(self.sample-pred)/self.sigma[:,None];r=np.r_[v.real.ravel(),v.imag.ravel()]/np.sqrt(v.size*2)
  if self.prior:r=np.r_[r,(u[3:]-np.asarray(self.prior["measured_nm"]))/np.asarray(self.prior["sigma_nm"])/np.sqrt(2*5*self.nfull)]
  return r

 def reflect_jac(self,w,u):
  r,J=m.reflect_with_jac(w,u)
  if self.group in "BD":
   r0,tt,rw=m.coefficients(w,u[3:]);sl=np.tan(np.deg2rad(u[1:3]));local=(u[0]+m.CENTERS@sl)*1000;q=4*np.pi/w;phase=np.exp(1j*q[None,:]*local[:,None])
   for order,coupling,fn in [(1,self.coupling,disk),(2,self.second,disk2)]:
    if coupling is None:continue
    K=coupling(w,*u[:3]);delta=K-fn(w,u[1],u[2])[None,:];coef=(tt*rw*(-r0*rw)**(order-1))[None,:]*phase**order;corr=coef*delta;r+=corr
    for k in range(3):
     e=[1e-4,1e-6,1e-6][k];up=np.array(u[:3]);dn=up.copy();up[k]=min(m.HI[k],u[k]+e);dn[k]=max(m.LO[k],u[k]-e);dp=coupling(w,*up)-fn(w,up[1],up[2])[None,:];dm=coupling(w,*dn)-fn(w,dn[1],dn[2])[None,:];grad=(dp-dm)/(up[k]-dn[k]);phaseder=1000 if k==0 else 1000*m.CENTERS[:,k-1,None]*(1+sl[k-1]**2)*np.pi/180;J[k]+=coef*grad+corr*(1j*order*q[None,:]*phaseder)
    for k in range(4):
     up=u[3:].copy();dn=up.copy();up[k]+=m.FD[k+3];dn[k]-=m.FD[k+3];dr=(m.coefficients(w,up)[2]-m.coefficients(w,dn)[2])/(2*m.FD[k+3]);der=tt*order*dr*(-r0)**(order-1)*rw**(order-1);J[k+3]+=der[None,:]*phase**order*delta
  return r,J
 def point_with_jac(self,u):
  self.calls+=1;r,j=self.reflect_jac(self.w,u);v=(self.sample+self.standard*r)/self.sigma[:,None];g=self.standard[None,:,:]*j/self.sigma[None,:,None];norm=np.sqrt(v.size*2);out=np.r_[v.real.ravel(),v.imag.ravel()]/norm;G=np.concatenate([g.real.reshape(7,-1),g.imag.reshape(7,-1)],axis=1).T/norm
  if self.prior:
   sig=np.asarray(self.prior["sigma_nm"]);out=np.r_[out,(u[3:]-np.asarray(self.prior["measured_nm"]))/sig/np.sqrt(2*5*self.nfull)];Q=np.zeros((4,7));Q[:,3:]=np.diag(1/sig/np.sqrt(2*5*self.nfull));G=np.vstack([G,Q])
  return out,G
 def finite_with_jac(self,u,operator):
  self.calls+=1;r,j=self.reflect_jac(operator.wave,u);pred=operator.project(r);v=(self.sample-pred)/self.sigma[:,None];norm=np.sqrt(v.size*2);out=np.r_[v.real.ravel(),v.imag.ravel()]/norm;g=np.array([-operator.project(j[k])/self.sigma[:,None] for k in range(7)]);G=np.concatenate([g.real.reshape(7,-1),g.imag.reshape(7,-1)],axis=1).T/norm
  if self.prior:
   sig=np.asarray(self.prior["sigma_nm"]);out=np.r_[out,(u[3:]-np.asarray(self.prior["measured_nm"]))/sig/np.sqrt(2*5*self.nfull)];Q=np.zeros((4,7));Q[:,3:]=np.diag(1/sig/np.sqrt(2*5*self.nfull));G=np.vstack([G,Q])
  return out,G
