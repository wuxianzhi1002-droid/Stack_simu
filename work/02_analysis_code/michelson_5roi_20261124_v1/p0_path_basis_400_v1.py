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
OUT=R/'p0_path_basis_400_01';OUT.mkdir(parents=True,exist_ok=False)
class Args:pad=16
args=Args()
meta=json.loads((D/'field_400.000000.json').read_text(encoding='utf8')); G=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));P=G['p0_frame']; B0=np.column_stack([P['x_global'],P['y_global'],P['z_global']]); o0=np.array(P['origin_mm'])*1e-3
pl=meta['planes']; B=np.array(pl['15']['R']);o15=np.array(pl['15']['origin_mm'])*1e-3;o13=np.array(pl['13']['origin_mm'])*1e-3;o10=np.array(pl['10']['origin_mm'])*1e-3
n13=np.array(pl['13']['R'])[:,2];n10=np.array(pl['10']['R'])[:,2]; n=float(meta['medium_index']);k=2*np.pi/400e-9;Z=376.730313668
with np.load(R/'rf_path_basis_400_01/rf_path_basis.npz') as z: field=z['paths'].copy();xx=z['x_m'].copy()
N=field.shape[-1];Nin=N*args.pad;dx=xx[1]-xx[0]; L=Nin*dx;kstep=2*np.pi/L
# Fixed band large enough to cover the admitted P0 Nyquist square at this wavelength.
limit=.016*k; ind=np.arange(int(np.ceil(-limit/kstep)),int(np.floor(limit/kstep))+1);f=ind/L
zx=ZoomFFT(N,[f[0],f[-1]+1/L],m=len(f),fs=1/dx);zy=ZoomFFT(N,[f[0],f[-1]+1/L],m=len(f),fs=1/dx)
kx,ky=np.meshgrid(2*np.pi*f,2*np.pi*f);kx=kx.ravel();ky=ky.ravel();kz=-np.sqrt((n*k)**2-kx*kx-ky*ky);kin=np.stack([kx,ky,kz],axis=-1)@B.T;di=kin/(n*k)
def dot(v,a):return np.einsum('...i,i->...',v,a)
def components(di,norm,n1,n2):
 norm=norm*np.sign(np.mean(dot(di,norm)));ci=dot(di,norm); tangent=n1/n2*(di-ci[...,None]*norm); ct=np.sqrt(1-np.sum(tangent*tangent,axis=-1)); dt=tangent+ct[...,None]*norm
 s=np.cross(di,norm);s/=np.linalg.norm(s,axis=-1)[...,None];pi=np.cross(s,di);pt=np.cross(s,dt)
 ts=2*n1*ci/(n1*ci+n2*ct);tp=2*n1*ci/(n2*ci+n1*ct)
 return dt,s,pi,pt,ts,tp
trans,s1,pi1,pt1,ts,tp=components(di,n13,n,1);nn=n10*np.sign(np.mean(dot(trans,n10))); ci=dot(trans,nn); co=np.sqrt(1-(1-ci*ci)/n**2); dout=trans-2*ci[...,None]*nn
s2=np.cross(trans,nn);s2/=np.linalg.norm(s2,axis=-1)[...,None];pi2=np.cross(s2,trans);pr2=np.cross(s2,dout);rs=(ci-n*co)/(ci+n*co);rp=(n*ci-co)/(n*ci+co)
q=k*(dout@B0); outputN=512;side=8e-3; odx=side/outputN
mask=(abs(q[...,0]*odx)<np.pi)&(abs(q[...,1]*odx)<np.pi)
phase=np.exp(1j*(np.einsum('...i,i->...',kin,o13-o15)+k*np.einsum('...i,i->...',trans,o10-o13)+k*np.einsum('...i,i->...',dout,o0-o10)))
phase*=np.exp(1j*(kx+ky)*(N//2)*dx)
qx=np.ascontiguousarray((q[...,0]*odx)[mask]);qy=np.ascontiguousarray((q[...,1]*odx)[mask]);plan=finufft.Plan(1,(outputN,outputN),n_trans=2,eps=1e-10,isign=1,dtype='complex128',nthreads=2);plan.setpts(qy,qx)
import time,hashlib
start=time.perf_counter();rows=[]
for pol in range(2):
 for j in range(13):
  fft=zy(zx(field[pol,j],axis=-1),axis=-2).reshape(2,-1)/Nin**2;ez=-(kx*fft[0]+ky*fft[1])/kz;E=np.stack((fft[0],fft[1],ez),axis=-1)@B.T
  es=np.sum(E*s1,axis=-1);ep=np.sum(E*pi1,axis=-1);Et=ts[...,None]*es[...,None]*s1+tp[...,None]*ep[...,None]*pt1
  es=np.sum(Et*s2,axis=-1);ep=np.sum(Et*pi2,axis=-1);Er=rs[...,None]*es[...,None]*s2+rp[...,None]*ep[...,None]*pr2
  coeff=np.stack([np.einsum('...i,i->...',Er,B0[:,0]),np.einsum('...i,i->...',Er,B0[:,1])])*phase;c=np.ascontiguousarray(coeff[:,mask]);result=plan.execute(c)
  op=OUT/f'pol{pol}_path{j:02d}.npz'
  with op.open('xb') as fh:np.savez_compressed(fh,field=result)
  rows.append({'polarization':pol,'path':j,'sha256':hashlib.sha256(op.read_bytes()).hexdigest()});print('path checkpoint',pol,j,'seconds',round(time.perf_counter()-start,2),flush=True)
r={'scope':'400nm central GH5 source, 13 separated carrier-factored paths for each polarization, RF->P0 main branch only. No ghosts or upstream convergence.','source_sha256':hashlib.sha256((R/'rf_path_basis_400_01/rf_path_basis.npz').read_bytes()).hexdigest(),'path_count':len(rows),'seconds':time.perf_counter()-start,'rows':rows}
(OUT/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
