"""400nm physical planar FTS: vector Jones matrices per angular mode.
Optiland rays set actual directions and fixed-P1 eikonal; no coherent sum of sources.
"""
import json,time,argparse
from pathlib import Path
import numpy as np
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--run',required=True);p.add_argument('--grid',type=int,default=512);p.add_argument('--side-mm',type=float,default=8.);args=p.parse_args();O=R/args.run;O.mkdir(parents=True,exist_ok=False)
u=(args.wavelength/1000.)**2;meta={'medium_index':float(np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320)))))}
start=time.perf_counter();n=meta['medium_index'];N=args.grid;dx=args.side_mm*1e-3/N;w=args.wavelength/1000.;k=2*np.pi/(w*1e-6);f=2*np.pi*np.fft.fftfreq(N,dx);kx,ky=np.meshgrid(f,f);qx=kx/k;qy=ky/k;qz=np.sqrt(1-qx*qx-qy*qy);mask=qx*qx+qy*qy<=.006**2;a=qx[mask];b=qy[mask];z=qz[mask];count=len(a)
ang=np.pi/4;normal=np.array([-np.sin(ang),0,np.cos(ang)]);back=3*normal;cf=np.array([100.,0.,0.]);cb=cf-3*normal;glass=materials.IdealMaterial(n=n)
def surf(pos,mat='air',ry=-ang,diam=50.):return dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=ry,material=mat,aperture=diam)
def field_step(E,di,do,nn,n1,n2,kind):
 nn=nn*np.sign(np.mean(di@nn));ci=di@nn;s=np.cross(di,nn);sn=np.linalg.norm(s,axis=1);bad=sn<1e-12
 if np.any(bad):
  pref=np.tile([0.,1.,0.],(bad.sum(),1));pref-=np.sum(pref*di[bad],axis=1)[:,None]*di[bad];s[bad]=pref;sn[bad]=np.linalg.norm(pref,axis=1)
 s=s/sn[:,None];pi=np.cross(s,di);po=np.cross(s,do);ct=np.sqrt(1-(n1/n2)**2*(1-ci**2)+0j)
 if kind=='reflect':cs=(n1*ci-n2*ct)/(n1*ci+n2*ct);cp=(n2*ci-n1*ct)/(n2*ci+n1*ct)
 else:cs=2*n1*ci/(n1*ci+n2*ct);cp=2*n1*ci/(n2*ci+n1*ct)
 es=np.einsum('ri,ric->rc',s,E);ep=np.einsum('ri,ric->rc',pi,E)
 return cs[:,None,None]*s[:,:,None]*es[:,None,:]+cp[:,None,None]*po[:,:,None]*ep[:,None,:]
def branch(kind):
 metal=.7+7j;X=np.array([1.,0,0]);Z=np.array([0.,0,1.]);
 if kind=='reflected':
  steps=[(surf([0,0,0],'mirror'),normal,1,n,'reflect'),(surf(cf,glass),normal,1,n,'transmit'),(surf(cb),normal,n,1,'transmit'),(surf([200,0,0],'mirror',np.pi/2,100),X,1,metal,'reflect'),(surf(cb,glass),normal,1,n,'transmit'),(surf(cf),normal,n,1,'transmit'),(surf([0,0,0],glass),normal,1,n,'transmit'),(surf(back),normal,n,1,'transmit'),(surf([-100,0,0],'air',np.pi/2,200),X,1,1,'none')]
 else:
  steps=[(surf([0,0,0],glass),normal,1,n,'transmit'),(surf(back),normal,n,1,'transmit'),(surf([0,0,200],'mirror',0,100),Z,1,metal,'reflect'),(surf(back,glass),normal,1,n,'transmit'),(surf([0,0,0],'mirror'),normal,n,1,'reflect'),(surf(back),normal,n,1,'transmit'),(surf([-100,0,0],'air',np.pi/2,200),X,1,1,'none')]
 o=optic.Optic(kind);o.surfaces.add(index=0,z=-100)
 for i,(kw,*_) in enumerate(steps,1):o.surfaces.add(index=i,**kw)
 ray=RealRays(x=np.zeros(count),y=np.zeros(count),z=np.full(count,-100.),L=a.copy(),M=b.copy(),N=z.copy(),intensity=np.ones(count),wavelength=np.full(count,w));E=np.zeros((count,3,2),complex);E[:,0,0]=1;E[:,1,1]=1;E[:,2,0]=-a/z;E[:,2,1]=-b/z
 for i,(_,nn,n1,n2,typ) in enumerate(steps,1):
  di=np.column_stack([ray.L,ray.M,ray.N]);o.surfaces[i].trace(ray);do=np.column_stack([ray.L,ray.M,ray.N]);
  if typ!='none':E=field_step(E,di,do,nn,n1,n2,typ)
  if np.any(np.asarray(ray.i)<=0):raise ValueError('Aperture lost control ray')
 outdir=np.column_stack([ray.N,ray.M,-ray.L]);fixed=np.asarray(ray.opd)-np.asarray(ray.N)*(np.asarray(ray.z)-.9575412395817)-np.asarray(ray.M)*np.asarray(ray.y);fixed-=605.2361785094236
 J=E[:,[2,1],:]*np.exp(1j*k*fixed[:,None,None]*1e-3)
 return J,outdir,fixed
A,da,oa=branch('reflected');B,db,ob=branch('transmitted');Ja=np.zeros((N,N,2,2),complex);Jb=np.zeros_like(Ja);Ja[mask]=A;Jb[mask]=B
np.savez_compressed(O/'transfer.npz',J_reflected=Ja,J_transmitted=Jb,mask=mask,qx=qx,qy=qy,opd_reflected=oa,opd_transmitted=ob)
j=np.argmin(a*a+b*b);report={'wavelength_nm':args.wavelength,'grid':N,'side_mm':args.side_mm,'scope':'Specified wavelength 45deg bare C79-80 surfaces plus uncoated matching compensator; mirrors constant n=0.7+7i nominal proxy, not actual UV-enhanced data. Propagation phases via Optiland fixed P1 eikonal. NA .006, two transverse input/output components, local s/p per physical interface. No actual mirror relay, front-end ghost or fullband.','mode_count':count,'elapsed_s':time.perf_counter()-start,'max_output_direction_difference':float(np.max(abs(da-db))),'max_output_vs_input_transverse':float(np.max(abs(da[:,:2]-np.column_stack([a,b])))),'max_arm_fixed_opd_difference_mm':float(np.max(abs(oa-ob))),'center_jones_reflected_real':A[j].real.tolist(),'center_jones_reflected_imag':A[j].imag.tolist(),'center_jones_transmitted_real':B[j].real.tolist(),'center_jones_transmitted_imag':B[j].imag.tolist()}
(O/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
