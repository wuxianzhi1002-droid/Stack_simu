"""GPU vector Fresnel/Jones and planar ray phases for fixed Optiland geometry."""
import argparse,json,time
from pathlib import Path
import numpy as np,cupy as cp
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--run',required=True);p.add_argument('--cpu-run');p.add_argument('--grid',type=int,default=1024);p.add_argument('--side-mm',type=float,default=16);a=p.parse_args();O=ROOT/'output'/a.run
if O.exists():raise FileExistsError(O)
meta=json.loads((D/f'field_{a.wavelength:.6f}.json').read_text());n=meta['medium_index'];N=a.grid;dx=a.side_mm*1e-3/N;wl=(a.wavelength/1000.)*1e-6;k=2*np.pi/wl;f=2*np.pi*np.fft.fftfreq(N,dx);hx,hy=np.meshgrid(f/k,f/k);hm=hx*hx+hy*hy<=.006**2;qx=cp.asarray(hx);qy=cp.asarray(hy);mask=cp.asarray(hm);qz=cp.sqrt(1-qx*qx-qy*qy);qx1=qx[mask];qy1=qy[mask];qz1=qz[mask];count=len(qx1);normal=cp.asarray([-2**-.5,0.,2**-.5]);back=3*normal;cf=cp.asarray([100.,0,0]);cb=cf-3*normal;metal=.7+7j;X=cp.asarray([1.,0,0]);Z=cp.asarray([0.,0,1.]);
def step(E,di,do,nn,n1,n2,kind):
 nn=nn*cp.sign(cp.mean(di@nn));ci=di@nn;s=cp.cross(di,nn);sn=cp.linalg.norm(s,axis=1);bad=sn<1e-12;pref=cp.tile(cp.asarray([0.,1.,0.]),(len(di),1));pref-=cp.sum(pref*di,axis=1)[:,None]*di;s=cp.where(bad[:,None],pref,s);sn=cp.linalg.norm(s,axis=1);s=s/sn[:,None];pi=cp.cross(s,di);po=cp.cross(s,do);ct=cp.sqrt(1-(n1/n2)**2*(1-ci**2)+0j)
 if kind=='reflect':cs=(n1*ci-n2*ct)/(n1*ci+n2*ct);cpi=(n2*ci-n1*ct)/(n2*ci+n1*ct)
 else:cs=2*n1*ci/(n1*ci+n2*ct);cpi=2*n1*ci/(n2*ci+n1*ct)
 es=cp.einsum('ri,ric->rc',s,E);ep=cp.einsum('ri,ric->rc',pi,E);return cs[:,None,None]*s[:,:,None]*es[:,None,:]+cpi[:,None,None]*po[:,:,None]*ep[:,None,:]
def branch(kind):
 if kind=='reflected':steps=[(cp.asarray([0.,0,0]),normal,1,n,'reflect'),(cf,normal,1,n,'transmit'),(cb,normal,n,1,'transmit'),(cp.asarray([200.,0,0]),X,1,metal,'reflect'),(cb,normal,1,n,'transmit'),(cf,normal,n,1,'transmit'),(cp.asarray([0.,0,0]),normal,1,n,'transmit'),(back,normal,n,1,'transmit'),(cp.asarray([-100.,0,0]),X,1,1,'none')]
 else:steps=[(cp.asarray([0.,0,0]),normal,1,n,'transmit'),(back,normal,n,1,'transmit'),(cp.asarray([0.,0,200]),Z,1,metal,'reflect'),(back,normal,1,n,'transmit'),(cp.asarray([0.,0,0]),normal,n,1,'reflect'),(back,normal,n,1,'transmit'),(cp.asarray([-100.,0,0]),X,1,1,'none')]
 P=cp.zeros((count,3),dtype=cp.float64);P[:,2]=-100.;d=cp.stack((qx1,qy1,qz1),axis=1);opl=cp.zeros(count,dtype=cp.float64);E=cp.zeros((count,3,2),dtype=cp.complex128);E[:,0,0]=1;E[:,1,1]=1;E[:,2,0]=-qx1/qz1;E[:,2,1]=-qy1/qz1
 for pos,nn,n1,n2,typ in steps:
  dist=cp.sum((pos-P)*nn,axis=1)/cp.sum(d*nn,axis=1);P=P+d*dist[:,None];opl+=n1*dist
  if typ=='none':continue
  orient=nn*cp.sign(cp.mean(d@nn));ci=d@orient
  if typ=='reflect':out=d-2*ci[:,None]*orient
  else:
   tang=(n1/n2)*(d-ci[:,None]*orient);ct=cp.sqrt(1-cp.sum(tang*tang,axis=1));out=tang+ct[:,None]*orient
  E=step(E,d,out,nn,n1,n2,typ);d=out
 fixed=opl-d[:,2]*(P[:,2]-.9575412395817)-d[:,1]*P[:,1]-605.2361785094236;J=E[:,[2,1],:]*cp.exp(1j*k*fixed[:,None,None]*1e-3);return J,fixed
start=time.perf_counter();A,oa=branch('reflected');B,ob=branch('transmitted');Ja=cp.zeros((N,N,2,2),complex);Jb=cp.zeros_like(Ja);Ja[mask]=A;Jb[mask]=B;cp.cuda.Stream.null.synchronize();elapsed=time.perf_counter()-start;comparison=None
if a.cpu_run:
 with np.load(R/a.cpu_run/'transfer.npz') as z:ra=cp.asarray(z['J_reflected']);rb=cp.asarray(z['J_transmitted']);oldmask=cp.asarray(z['mask']);mask_mismatch=int(cp.count_nonzero(mask!=oldmask))
 comparison={'cpu_run':a.cpu_run,'mask_disagreement_count':mask_mismatch,'arm_a_relative_l2':float(cp.linalg.norm(Ja-ra)/cp.linalg.norm(ra)),'arm_b_relative_l2':float(cp.linalg.norm(Jb-rb)/cp.linalg.norm(rb)),'arm_a_max_abs':float(cp.max(abs(Ja-ra))),'arm_b_max_abs':float(cp.max(abs(Jb-rb)))}
O.mkdir(parents=True)
with (O/'transfer.npz').open('xb') as f:np.savez_compressed(f,J_reflected=cp.asnumpy(Ja),J_transmitted=cp.asnumpy(Jb),mask=cp.asnumpy(mask),qx=cp.asnumpy(qx),qy=cp.asnumpy(qy),opd_reflected=cp.asnumpy(oa),opd_transmitted=cp.asnumpy(ob))
r={'scope':'GPU double-precision planar ray intersection, fixed surface geometry and vector s/p Fresnel chain; compare same geometry to Optiland CPU. Nominal metal and lossless glass. Not a new physical layout.','wavelength_nm':a.wavelength,'count':count,'elapsed_s':elapsed,'comparison':comparison,'gpu_used_bytes':int(cp.cuda.runtime.memGetInfo()[1]-cp.cuda.runtime.memGetInfo()[0])};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
