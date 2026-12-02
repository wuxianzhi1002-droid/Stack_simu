import json,sys,importlib.util,time,argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';g=json.loads((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_text());centers=np.array(g['fiber_centers_mm']);p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
parser=argparse.ArgumentParser();parser.add_argument('--wavelength',type=int,required=True);parser.add_argument('--mode',default='2_2');parser.add_argument('--polarization',type=int,default=0);args=parser.parse_args();w=float(args.wavelength);models=json.loads((O/f'ray_lct_all_{w:g}.json').read_text());lam=w*1e-6;k=2*np.pi/lam;n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));ns=it.indices([w],reference=float(n));rw=it.rt([w],ns[1:],[30,10,40,40],polarization='s')[0][0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.r_[.5*tout*r,np.array([.5*tout*4*n/(1+n)**2*rw*(-r*rw)**(j-1) for j in range(1,13)])]
mode=np.load(O/f'mode{w:g}_2_2_0.npz');f=mode['field_bs'].astype(complex);dx0=float(mode['pitch_m'])*1000

def calc(f,nrad=24,ntheta=64):
 f=f/dx0;f=f[:,256:768,256:768];dx=dx0;N=512;size=1024;xx=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(xx,xx);z,wg=np.polynomial.legendre.leggauss(nrad);r=.05*(z+1);rw=.05*wg*r;theta=2*np.pi*np.arange(ntheta)/ntheta;U=r[:,None]*np.cos(theta)[None,:];V=r[:,None]*np.sin(theta)[None,:];weights=rw[:,None]*np.ones((1,ntheta))*(2*np.pi/ntheta);outpoints=np.stack([np.stack((U+c[0],V+c[1]),axis=0) for c in centers]);fields=np.empty((14,5,2,nrad,ntheta),complex)
 for im,model in enumerate(models):
  M=np.array(model['jacobian'])[:4,:];A=M[:2,:2];B=M[:2,2:4];D=M[2:4,2:4];Bi=np.linalg.inv(B);chief=np.array(model['chief']);T=Bi@A;S=D@Bi;chirp=np.exp(.5j*k*(T[0,0]*X*X+(T[0,1]+T[1,0])*X*Y+T[1,1]*Y*Y));y=outpoints-chief[:2][None,:,None,None];u=Bi.T@y.reshape(5,2,-1);fx=u[:,0,:]/lam;fy=u[:,1,:]/lam;df=1/(size*dx);q=np.stack([fy.ravel()/df+size//2,fx.ravel()/df+size//2]);phase=np.exp(1j*k*(chief[4]+chief[2]*y[:,0]+chief[3]*y[:,1]+.5*(S[0,0]*y[:,0]**2+(S[0,1]+S[1,0])*y[:,0]*y[:,1]+S[1,1]*y[:,1]**2)));pref=dx**2/(1j*lam*np.sqrt(abs(np.linalg.det(B))))
  for pol in range(2):
   pad=np.zeros((size,size),complex);off=(size-N)//2;pad[off:off+N,off:off+N]=f[pol]*chirp;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));Fv=(map_coordinates(F.real,q,order=3,mode='constant')+1j*map_coordinates(F.imag,q,order=3,mode='constant')).reshape(5,nrad,ntheta);fields[im,:,pol]=Fv*phase*pref
 return fields,weights
if __name__=='__main__':
 f=np.load(O/f'mode{w:g}_{args.mode}_{args.polarization}.npz')['field_bs'].astype(complex);results=[]
 for nr,nt in ((16,48),(24,64),(32,96)):
  f0,weights=calc(f,nr,nt);sample=np.einsum('i,ircyx->rcyx',co,f0[1:]);ref=-.5*f0[0];Ps=np.sum(abs(sample)**2*weights[None,None],axis=(1,2,3));Pr=np.sum(abs(ref)**2*weights[None,None],axis=(1,2,3));C=np.sum(sample*np.conj(ref)*weights[None,None],axis=(1,2,3));results.append((Ps,Pr,C));print('polar',nr,nt,flush=True)
 out={'wavelength_nm':w,'mode':args.mode,'polarization':args.polarization,'max_cross_rel_16to24':float(np.max(abs(results[0][2]-results[1][2])/abs(results[1][2]))),'max_cross_rel_24to32':float(np.max(abs(results[1][2]-results[2][2])/abs(results[2][2]))),'max_Ps_rel_24to32':float(np.max(abs(results[1][0]-results[2][0])/results[2][0])),'max_Pr_rel_24to32':float(np.max(abs(results[1][1]-results[2][1])/results[2][1]))};(O/f'polar_sampling_{w:g}_{args.mode}_{args.polarization}.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
