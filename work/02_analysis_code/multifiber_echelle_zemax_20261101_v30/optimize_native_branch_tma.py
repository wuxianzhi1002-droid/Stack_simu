"""Restrict conic roots to Zemax Standard sag sheet and correct field parity."""
from pathlib import Path
import sys,json
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2]
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v28')))
import optimize_folded_tma as base
def intersect(o,d,center,c,k):
 q=o-center;K=1+k;A=c*(d[:,0]**2+d[:,1]**2+K*d[:,2]**2);B=2*c*(q[:,0]*d[:,0]+q[:,1]*d[:,1]+K*q[:,2]*d[:,2])-2*d[:,2];D=c*(q[:,0]**2+q[:,1]**2+K*q[:,2]**2)-2*q[:,2]
 disc=B*B-4*A*D;sq=np.sqrt(np.maximum(disc,0));q0=-.5*(B+np.where(B>=0,1,-1)*sq)
 with np.errstate(divide='ignore',invalid='ignore'):
  roots=np.column_stack((q0/A,D/q0));roots[:,0]=np.where(np.abs(A)<1e-14,-D/B,roots[:,0])
 allpoints=q[:,None,:]+roots[:,:,None]*d[:,None,:];r2=np.sum(allpoints[:,:,:2]**2,axis=2);rad=1-K*c*c*r2;sag=c*r2/(1+np.sqrt(np.maximum(rad,0)))
 native=(disc[:,None]>=0)&(roots>1e-6)&(rad>=0)&(np.abs(allpoints[:,:,2]-sag)<=1e-7*np.maximum(1,np.abs(sag)))
 allowed=np.where(native,roots,np.inf);t=np.min(allowed,axis=1);valid=np.isfinite(t);t=np.where(valid,t,1000.);p=o+t[:,None]*d;l=p-center
 n=base.old.norm(np.column_stack((c*l[:,0],c*l[:,1],K*c*l[:,2]-1)))
 return p,base.old.norm(d-2*np.sum(d*n,axis=1)[:,None]*n),t,valid
base.old.intersect_conic=intersect
def residual(x):
 xy,g,p,t=base.trace(x);xy=np.clip(np.nan_to_num(xy,nan=1e4,posinf=1e4,neginf=-1e4),-1e4,1e4);means=base.old.centroids(xy);spot=xy-means[base.G]
 ideal=base.T-base.T[13];relative=means-means[13];field=.1*(relative-ideal);bad=(~g).astype(float)*100+np.maximum(5-t.min(axis=0),0)*10
 return np.concatenate((spot.ravel(),field.ravel(),bad))
base.residual=residual;base.C=C;base.OUT=ROOT/'work/04_results_and_datasets'/C.name
if __name__=='__main__':base.main()
