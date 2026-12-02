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


# SVD basis paths at three physically fixed OPDs; compare the reconstructed
# coherent sample with independent direct-total fast fields at the same positions.
with np.load(R/'rf_svd_400_01/basis_coefficients.npz') as z:U=z['U'].copy();ranks=z['ranks'].copy();phi=z['phi'].copy()
with np.load(R/'fast_sample_400_mode22_01/mode_data.npz') as z:reference={k:z[k].copy() for k in z.files if k.startswith(('arm_a','arm_b','cross_slow'))}
pos=np.array([-.008,0.,.008]);indices=[0,4,8];GA=[];GB=[];GC=[];rows=[];start=time.perf_counter()
for pol in range(2):
 rank=int(ranks[pol]);basis=np.zeros((rank,2,N,N),complex)
 for j in range(13):
  with np.load(R/'p0_path_basis_400_01'/f'pol{pol}_path{j:02d}.npz') as z:basis+=U[pol,j,:rank].conj()[:,None,None,None]*z['field'][None]
 FF=np.fft.fft2(basis,axes=(-2,-1));FFa=np.einsum('yxij,bjyx->biyx',Ja,FF);FFb=np.einsum('yxij,bjyx->biyx',Jb,FF);A=np.array([trans(FFa[i]) for i in range(rank)]);C=U[pol,:,:rank];v=np.exp(1j*np.arange(13)*phi[pol]);gA=[]
 for mask in masks:
  aa=A[:,:,mask];gA.append(np.einsum('icp,jcp->ij',aa,aa.conj())*pix**2/(2*Z))
 ga=np.einsum('ia,rab,jb->rij',C,np.array(gA),C.conj());GA.append(ga);p_ref=reference[f'arm_a_W_pol{pol}'];gbpos=[];gcpos=[]
 for sidx,opd0 in enumerate(pos):
  B=np.array([trans(FFb[i]*np.exp(1j*k*qz*opd0)) for i in range(rank)]);gb=[];gc=[]
  for mask in masks:
   aa=A[:,:,mask];bb=B[:,:,mask];fac=pix**2/(2*Z);gb.append(np.einsum('icp,jcp->ij',bb,bb.conj())*fac);gc.append(np.einsum('icp,jcp->ij',aa,bb.conj())*fac*np.exp(1j*k*opd0))
  gb=np.einsum('ia,rab,jb->rij',C,np.array(gb),C.conj());gc=np.einsum('ia,rab,jb->rij',C,np.array(gc),C.conj());predb=np.einsum('i,rij,j->r',v,gb,v.conj());predc=np.einsum('i,rij,j->r',v,gc,v.conj());refb=reference[f'arm_b_slow_W_pol{pol}'][indices[sidx]];refc=reference[f'cross_slow_pol{pol}'][indices[sidx]];rows.append({'polarization':pol,'opd_m':float(opd0),'arm_b_error_over_arm_a_max':float(np.max(abs(predb-refb)/p_ref)),'cross_error_over_arm_a_max':float(np.max(abs(predc-refc)/p_ref))});gbpos.append(gb);gcpos.append(gc);print('svd scan',pol,sidx,round(time.perf_counter()-start,2),flush=True)
 GB.append(gbpos);GC.append(gcpos)
np.savez_compressed(O/'gram_scan.npz',gram_a=np.array(GA),gram_b=np.array(GB),gram_cross_slow=np.array(GC),opd_m=pos,phi=phi)
r={'scope':'One 400nm central mode; SVD reconstructed 13-path five-core Gram at three OPDs vs direct coherent total, same working fast operator. Not a fullband SVD or independent full physical scan proof.','seconds':time.perf_counter()-start,'rows':rows}
(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
