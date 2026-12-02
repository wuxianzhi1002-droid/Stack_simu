"""400nm P0-to-FTS-to-five circular detectors prototype.
No actual imaging relay: P1 circles are NOT old RF ROI conjugates.
Approximate diagonal s/p, common glass phase; not final optical system.
"""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from optiland import optic,materials
from optiland.rays import RealRays
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'p1_fiber_prototype_02';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'p0_main_zoom2_pad16_01/p0_main_400.npz') as z:E=z['fields'][:,:2].copy();x=z['x_m'].copy()
N=len(x);dx=x[1]-x[0];wl=400e-9;k=2*np.pi/wl;Z=376.730313668;n=1.470127387399971;f=2*np.pi*np.fft.fftfreq(N,dx);KX,KY=np.meshgrid(f,f);qx=KX/k;qy=KY/k;qz=np.sqrt(1-qx*qx-qy*qy);ci=(qz-qx)/np.sqrt(2);ct=np.sqrt(1-(1-ci*ci)/n**2);qx2=qx*qx;qy2=qy*qy; pupil=qx2+qy2<=.01**2
r_s=(ci-n*ct)/(ci+n*ct);r_p=(n*ci-ct)/(n*ci+ct);t_s=2*np.sqrt(ci*n*ct)/(ci+n*ct);t_p=2*np.sqrt(ci*n*ct)/(n*ci+ct);g_s=r_s*t_s**6;g_p=r_p*t_p**6
# Common phase at fixed P1 centre from physical Optiland chief-ray eikonal.
# Branch reflection/transmission amplitude remains the explicitly declared
# diagonal s/p engineering approximation; not full vector branch transport.
tilt=np.pi/4; normal=np.array([-np.sin(tilt),0,np.cos(tilt)]);back=3*normal; cf=np.array([100.,0.,0.]);cb=cf-3*normal; glass=materials.IdealMaterial(n=n)
def surf(pos,material='air',ry=-tilt):return dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=ry,material=material)
seq=[surf([0,0,0],'mirror'),surf(cf,glass),surf(cb),surf([200,0,0],'mirror',np.pi/2),surf(cb,glass),surf(cf),surf([0,0,0],glass),surf(back),surf([-100,0,0],'air',np.pi/2)]
o=optic.Optic('fixed P1 angular transfer');o.surfaces.add(index=0,z=-100)
for i,kw in enumerate(seq,1):o.surfaces.add(index=i,**kw)
a=qx[pupil];b=qy[pupil];zq=qz[pupil];r=RealRays(x=np.zeros(len(a)),y=np.zeros(len(a)),z=np.full(len(a),-100.),L=a,M=b,N=zq,intensity=np.ones(len(a)),wavelength=np.full(len(a),.4))
for i in range(1,len(seq)+1):o.surfaces[i].trace(r)
center_z=.9575412395817; opl=np.asarray(r.opd);fixed=opl-np.asarray(r.N)*(np.asarray(r.z)-center_z)-np.asarray(r.M)*np.asarray(r.y);fixed-=605.2361785094236
if not np.isfinite(fixed).all():raise ValueError('Nonfinite physical angular eikonal')
common=np.zeros((N,N),complex);common[pupil]=np.exp(1j*k*fixed*1e-3)
masks=[];X,Y=np.meshgrid(x,x)
for cx,cy in [(0,0),(-250,0),(250,0),(0,-250),(0,250)]:masks.append((X-cx*1e-6)**2+(Y-cy*1e-6)**2<(100e-6)**2)
def EH(A):
 ex,ey=A;hx=(qx*qy*ex-(1-qx2)*ey)/(Z*qz);hy=((1-qy2)*ex-qx*qy*ey)/(Z*qz)
 return np.fft.ifft2(np.stack([ex,ey,hx,hy]),axes=(-2,-1))
def power(a,mask):return float(.5*np.sum(np.real(a[0]*a[3].conj()-a[1]*a[2].conj())[mask])*dx**2)
def cross(a,b,mask):
 return .25*np.sum((a[0]*b[3].conj()-a[1]*b[2].conj()+(b[0]*a[3].conj()-b[1]*a[2].conj()).conj())[mask])*dx**2
out=[];dense_opd=np.arange(-100000,100001)*80e-9;coarse=np.linspace(-.008,.008,33);checks=np.array([-.00731,-.00327,.00119,.00643]);arrays={'opd_m':dense_opd,'coarse_opd_m':coarse}
for pol in range(2):
 F=np.fft.fft2(E[pol],axes=(-2,-1));Af=np.stack([F[0]*g_p,F[1]*g_s])*common*pupil;A=EH(Af);PA=np.array([power(A,m) for m in masks]);Cs=[];PB=[]
 def evaluate(opd):
  B=EH(-Af*np.exp(1j*k*qz*opd));return np.array([cross(A,B,m) for m in masks]),np.array([power(B,m) for m in masks])
 for opd in coarse:
  C,P=evaluate(opd);Cs.append(C*np.exp(1j*k*opd));PB.append(P)
 Cs=np.array(Cs);PB=np.array(PB);cs=CubicSpline(coarse,Cs,axis=0);ps=CubicSpline(coarse,PB,axis=0);errs=[]
 for opd in checks:
  C,P=evaluate(opd);errs.append(np.max(abs(cs(opd)-C*np.exp(1j*k*opd))/np.maximum(PA,1e-300)))
 slow=cs(dense_opd);pb=ps(dense_opd);raw=PA[None,:]+pb+2*np.real(slow*np.exp(-1j*k*dense_opd)[:,None]);L=next_fast_len(8*len(dense_opd));freq=rfftfreq(L,80e-9);spec=abs(rfft(raw-(PA[None,:]+pb),n=L,axis=0));near=(freq>1/wl-300)&(freq<1/wl+300);ff=freq[near];ss=spec[near];lines=[]
 for j in range(5):
  v=ss[:,j];idx=np.argmax(v);half=v[idx]/2;lo=idx;hi=idx
  while lo>0 and v[lo]>=half:lo-=1
  while hi<len(v)-1 and v[hi]>=half:hi+=1
  left=np.interp(half,[v[lo],v[lo+1]],[ff[lo],ff[lo+1]]);right=np.interp(half,[v[hi],v[hi-1]],[ff[hi],ff[hi-1]])
  lines.append({'fwhm_nm':float((1/left-1/right)*1e9),'center_nm':float(1e9/ff[idx])})
 arrays[f'raw_pol{pol}']=raw;arrays[f'arm_a_pol{pol}']=PA;arrays[f'arm_b_coarse_pol{pol}']=PB;arrays[f'cross_slow_coarse_pol{pol}']=Cs
 out.append({'polarization':pol,'arm_a_W':PA.tolist(),'slow_cross_midpoint_errors_relative_to_arm_a':errs,'lines':lines})
np.savez_compressed(O/'prototype_data.npz',**arrays)
report={'scope':'Prototype: actual saved 400nm P0 two independent central GH5 polarizations, approximate passive bare-glass diagonal s/p amplitudes, actual fixed-P1 phase from 400nm Optiland glass-plane rays, five 200um circles physically at P1. No real reflective relay; P1 circles are not mapped RF ROIs or certified five fiber channels. No ghost, source ensemble, fullband, QE or absolute lamp power.','phase_transfer':'Optiland geometrical eikonal corrected to one P1 point, but no vector polarization rotation or throughput verification.','sampling':'33 slow envelope nodes and four off-node controls; real fast carrier synthesised at 80nm OPD. 8mm period input implies physical diffraction/edge artifacts.','results':out}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
