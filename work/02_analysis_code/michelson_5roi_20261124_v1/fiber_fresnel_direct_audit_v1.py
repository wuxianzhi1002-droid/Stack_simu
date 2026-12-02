"""400 nm two-mode RF/P0 -> vector FTS -> spherical mirror -> five fiber cores.
Fresnel scalar mirror propagation, exact RF-to-P0 input retained; phase and
metal response at .25deg use a declared tangent-plane approximation. Does not
include first ghost, all source modes or fullband. Each calculation is checkpointed.
"""
import json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'fiber_fresnel_direct_audit_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'p0_main_zoom2_pad16_01/p0_main_400.npz') as z: source=z['fields'][:,:2].copy();xx=z['x_m'].copy()
with np.load(R/'vector_fts_transfer_01/transfer.npz') as z: Ja=z['J_reflected'].copy();Jb=z['J_transmitted'].copy();qx=z['qx'].copy();qy=z['qy'].copy()
geom=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));audit=json.loads((R/'fixed_plate_mapping_01/mapping.json').read_text(encoding='utf8'));centers=np.array(audit['fixed_fiber_centers_mm'])*1e-3
N=512;P=2048;dx=xx[1]-xx[0];wl=400e-9;k=2*np.pi/wl;Z=376.730313668;L1=geom['mirror_z_from_p1_mm']*1e-3;L2=4.;offset=(P-N)//2;u=(np.arange(P)-P//2)*dx;U,V=np.meshgrid(u,u);rad2=U*U+V*V;aperture=rad2<=.013**2
f=2*np.pi*np.fft.fftfreq(P,dx);KX,KY=np.meshgrid(f,f);qxL=KX/k;qyL=KY/k;qzL=np.sqrt(1-qxL*qxL-qyL*qyL);prop=np.exp(1j*k*(qzL-1)*L1)
# A single common 69.8878mm fixed plate: exact planar angular Fresnel
# coefficients and eikonal with parallel interfaces; no internal ghost/bulk loss.
normal=np.array(audit['plate']['normal']);ci=qxL*normal[0]+qzL*normal[2];nt=1.470127387399971;ct=np.sqrt(1-(1-ci*ci)/nt**2);ts=4*nt*ci*ct/(ci+nt*ct)**2;tp=4*nt*ci*ct/(nt*ci+ct)**2
sx=qyL*normal[2];sy=qzL*normal[0]-qxL*normal[2];sz=-qyL*normal[0];sn=np.sqrt(sx*sx+sy*sy+sz*sz);bad=sn<1e-12;sn[bad]=1;sx/=sn;sy/=sn;sz/=sn;sx[bad]=0;sy[bad]=1;sz[bad]=0
px=sy*qzL-sz*qyL;py=sz*qxL-sx*qzL;pz=sx*qyL-sy*qxL
plate_phase=np.exp(1j*k*(audit['plate']['normal_thickness_mm']*1e-3)*(nt*ct-ci))
# Local tangent-plane sphere sag; 0.25deg tilt produces the fixed output shift.
tilt=np.deg2rad(.25);sphere=-rad2/(4.+4.*np.sqrt(1-rad2/4.**2));sag=sphere-np.tan(tilt)*U
rmetal=(1-(.7+7j))/(1+(.7+7j));mirror=aperture*rmetal*np.exp(2j*k*sag)
image_x=centers[0,0]+np.arange(-80,81)*5e-6;image_y=centers[0,1]+np.arange(-80,81)*5e-6;fx=image_x/(wl*L2);fy=image_y/(wl*L2)
zx=ZoomFFT(P,[fx[0],fx[-1]+(fx[1]-fx[0])],m=len(fx),fs=1/dx);zy=ZoomFFT(P,[fy[0],fy[-1]+(fy[1]-fy[0])],m=len(fy),fs=1/dx)
post=np.exp(1j*k*(U*U+V*V)/(2*L2));oy,ox=np.meshgrid(image_y,image_x,indexing='ij');output_phase=np.exp(1j*k*(ox*ox+oy*oy)/(2*L2));phase_x=np.exp(2j*np.pi*fx*(P//2)*dx);phase_y=np.exp(2j*np.pi*fy*(P//2)*dx)
mask=[(ox-c[0])**2+(oy-c[1])**2<=(100e-6)**2 for c in centers];pixel=5e-6;slow=np.linspace(-.008,.008,9);checks=np.array([-.0071,-.0033,.0012,.0064]);test=np.r_[slow,checks];Z0=376.730313668; qz=np.sqrt(1-qx*qx-qy*qy)
def propagate(F):
 field=np.fft.ifft2(F,axes=(-2,-1));big=np.zeros((2,P,P),complex);big[:,offset:offset+N,offset:offset+N]=field
 F=np.fft.fft2(big,axes=(-2,-1));fz=-(qxL*F[0]+qyL*F[1])/qzL;es=F[0]*sx+F[1]*sy+fz*sz;ep=F[0]*px+F[1]*py+fz*pz; Fx=(ts*es*sx+tp*ep*px)*plate_phase*prop;Fy=(ts*es*sy+tp*ep*py)*plate_phase*prop;mirrorfield=np.fft.ifft2(np.stack((Fx,Fy)),axes=(-2,-1));before=float(np.sum(abs(mirrorfield)**2));inside=float(np.sum(abs(mirrorfield[:,aperture])**2));edge=np.ones((P,P),bool);edge[64:-64,64:-64]=False;edgefrac=float(np.sum(abs(mirrorfield[:,edge])**2)/before)
 a=zy(zx(mirrorfield*mirror*post,axis=-1),axis=-2);a*=phase_y[None,:,None]*phase_x[None,None,:];a*=output_phase[None]*dx**2/(1j*wl*L2)
 return a,{'aperture_power_proxy_fraction':inside/before,'mirror_edge_power_proxy_fraction':edgefrac}
def power(E):return np.array([np.sum(abs(E[:,m])**2)*pixel**2/(2*Z0) for m in mask])
def cross(A,B):return np.array([np.sum(A[:,m]*B[:,m].conj())*pixel**2/(2*Z0) for m in mask])
 
# Independent direct sums at selected fiber-grid positions for real saved input.
source_fft=np.fft.fft2(source[0],axes=(-2,-1));Fa=np.einsum('yxij,jyx->iyx',Ja,source_fft);field=np.fft.ifft2(Fa,axes=(-2,-1));big=np.zeros((2,P,P),complex);big[:,offset:offset+N,offset:offset+N]=field
F=np.fft.fft2(big,axes=(-2,-1));fz=-(qxL*F[0]+qyL*F[1])/qzL;es=F[0]*sx+F[1]*sy+fz*sz;ep=F[0]*px+F[1]*py+fz*pz;Fx=(ts*es*sx+tp*ep*px)*plate_phase*prop;Fy=(ts*es*sy+tp*ep*py)*plate_phase*prop;mirrorfield=np.fft.ifft2(np.stack((Fx,Fy)),axes=(-2,-1));g=mirrorfield*mirror*post
with np.load(R/'fiber_400_wave_02/pol0_arm_a.npz') as z:ref=z['field']
points=[(80,80),(80,30),(80,130),(30,80),(130,80)];rows=[]
for j,i in points:
 phase=np.exp(-2j*np.pi*(fx[i]*U+fy[j]*V));direct=np.sum(g*phase,axis=(-2,-1))*output_phase[j,i]*dx**2/(1j*wl*L2);rr=ref[:,j,i];rows.append({'index_yx':[j,i],'direct_real':direct.real.tolist(),'direct_imag':direct.imag.tolist(),'zoom_relative_l2':float(np.linalg.norm(direct-rr)/np.linalg.norm(rr))})
report={'scope':'Five points, two field components, independent direct Fresnel sum vs saved ZoomFFT on the identical discrete mirror field; not a continuous sampling or physical mirror validation.','points':rows,'max_relative_l2':max(r['zoom_relative_l2'] for r in rows)}
(O/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
