"""400 nm two-mode RF/P0 -> vector FTS -> spherical mirror -> five fiber cores.
Fresnel scalar mirror propagation, exact RF-to-P0 input retained; phase and
metal response at .25deg use a declared tangent-plane approximation. Does not
include first ghost, all source modes or fullband. Each calculation is checkpointed.
"""
import json,time,hashlib,argparse
from pathlib import Path
import numpy as np
from scipy.signal import ZoomFFT
from scipy.interpolate import CubicSpline
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--p0-run',required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);args=p.parse_args();O=R/args.run;O.mkdir(parents=True,exist_ok=False)
meta=json.loads((D/f'field_{args.wavelength:.6f}.json').read_text(encoding='utf8'))
with np.load(R/args.p0_run/'p0_main_field.npz') as z:source=z['fields'][:,:2].copy();xx=z['x_m'].copy()
with np.load(R/args.jones_run/'transfer.npz') as z:Ja=z['J_reflected'].copy();Jb=z['J_transmitted'].copy();qx=z['qx'].copy();qy=z['qy'].copy()
geom=json.loads((R/'unified_geometry_01/geometry.json').read_text(encoding='utf8'));audit=json.loads((R/'fixed_plate_mapping_01/mapping.json').read_text(encoding='utf8'));centers=np.array(audit['fixed_fiber_centers_mm'])*1e-3
N=512;P=2048;dx=xx[1]-xx[0];wl=args.wavelength*1e-9;k=2*np.pi/wl;Z=376.730313668;L1=geom['mirror_z_from_p1_mm']*1e-3;L2=4.;offset=(P-N)//2;u=(np.arange(P)-P//2)*dx;U,V=np.meshgrid(u,u);rad2=U*U+V*V;aperture=rad2<=.013**2
f=2*np.pi*np.fft.fftfreq(P,dx);KX,KY=np.meshgrid(f,f);qxL=KX/k;qyL=KY/k;qzL=np.sqrt(1-qxL*qxL-qyL*qyL);prop=np.exp(1j*k*(qzL-1)*L1)
# A single common 69.8878mm fixed plate: exact planar angular Fresnel
# coefficients and eikonal with parallel interfaces; no internal ghost/bulk loss.
normal=np.array(audit['plate']['normal']);ci=qxL*normal[0]+qzL*normal[2];nt=meta['medium_index'];ct=np.sqrt(1-(1-ci*ci)/nt**2);ts=4*nt*ci*ct/(ci+nt*ct)**2;tp=4*nt*ci*ct/(nt*ci+ct)**2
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
results=[];bundle={'opd_m':np.arange(-100000,100001)*80e-9,'image_x_m':image_x,'image_y_m':image_y,'slow_opd_m':slow,'check_opd_m':checks};start=time.perf_counter()
for pol in range(2):
 src=np.fft.fft2(source[pol],axes=(-2,-1));Fa=np.einsum('yxij,jyx->iyx',Ja,src);Fb=np.einsum('yxij,jyx->iyx',Jb,src)
 A,astats=propagate(Fa);PA=power(A);np.savez_compressed(O/f'pol{pol}_arm_a.npz',field=A,power=PA);print('checkpoint arm A',pol,flush=True)
 slowC=[];slowB=[];checkC=[];checkB=[];bstats=[]
 for j,opd in enumerate(test):
  B,bstat=propagate(Fb*np.exp(1j*k*qz*opd));C=cross(A,B)*np.exp(1j*k*opd);PB=power(B)
  np.savez_compressed(O/f'pol{pol}_point{j:02d}.npz',opd_m=opd,power=PB,cross_slow=C);print('checkpoint',pol,j,'seconds',round(time.perf_counter()-start,2),flush=True)
  (slowC if j<len(slow) else checkC).append(C);(slowB if j<len(slow) else checkB).append(PB);bstats.append(bstat)
 cs=CubicSpline(slow,np.array(slowC),axis=0);ps=CubicSpline(slow,np.array(slowB),axis=0);errs=np.max(abs(cs(checks)-np.array(checkC))/np.maximum(PA[None,:],1e-300));perr=np.max(abs(ps(checks)-np.array(checkB))/np.maximum(PA[None,:],1e-300));dense=bundle['opd_m'];PB=ps(dense);cross_slow=cs(dense);raw=PA[None,:]+PB+2*np.real(cross_slow*np.exp(-1j*k*dense)[:,None]);L=next_fast_len(8*len(dense));freq=rfftfreq(L,80e-9);s=abs(rfft(raw-(PA[None,:]+PB),n=L,axis=0));near=(freq>1/wl-300)&(freq<1/wl+300);ff=freq[near];s=s[near];lines=[]
 for j in range(5):
  v=s[:,j];m=np.argmax(v);half=v[m]/2;lo=m;hi=m
  while lo>0 and v[lo]>=half:lo-=1
  while hi<len(v)-1 and v[hi]>=half:hi+=1
  a=np.interp(half,[v[lo],v[lo+1]],[ff[lo],ff[lo+1]]);b=np.interp(half,[v[hi],v[hi-1]],[ff[hi],ff[hi-1]]);lines.append({'fwhm_nm':float((1/a-1/b)*1e9),'center_nm':float(1e9/ff[m])})
 bundle[f'raw_pol{pol}']=raw;bundle[f'arm_a_W_pol{pol}']=PA;bundle[f'arm_b_slow_W_pol{pol}']=np.array(slowB);bundle[f'cross_slow_pol{pol}']=np.array(slowC);bundle[f'image_arm_a_pol{pol}']=A
 results.append({'polarization':pol,'arm_a_W':PA.tolist(),'slow_cross_error_relative_to_arm_a':float(errs),'slow_arm_b_error_relative_to_arm_a':float(perr),'lines':lines,'arm_a_mirror_stats':astats,'arm_b_mirror_stats':bstats})
np.savez_compressed(O/'fiber_data.npz',**bundle)
report={'wavelength_nm':args.wavelength,'p0_run':args.p0_run,'jones_run':args.jones_run,'scope':'Specified saved GH5 mode pair; frozen RF-return-derived P0 -> vector Fresnel FTS -> fixed 69.8878mm correction plate, finite 26mm stop and physical R=-4m tilted mirror tangent-plane scalar wave approximation -> 5 fixed 200um fibers. No source ensemble, ghost, true vector spherical mirror, fullband or measured coating, no strict diffraction/finite-window convergence. Fiber guide assumes all light inside core and angular content guided; NA/relay acceptance not separately verified.','inputs':[args.p0_run+'/p0_main_field.npz',args.jones_run+'/transfer.npz','fixed_plate_mapping_01/mapping.json'],'common_plate_model':'parallel C79-80, two-interface s/p Fresnel and exact planar phase; lossless bulk, no internal ghost or finite plate clipping','mirror_distance_from_p1_m':L1,'mirror_to_image_m':L2,'mirror_stop_radius_m':.013,'mirror_model':'paraxial tangent-plane scalar phase, exact spherical sag plus linear tilt; geometry fixed by RF ray conjugacy; central mirror reflectance n=0.7+7i.','input_output_grid':'P1 512@15.625um zero padded to 2048; mirror 32mm; fiber region 161@5um; 9 envelope samples+4 checks','seconds':time.perf_counter()-start,'results':results}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
