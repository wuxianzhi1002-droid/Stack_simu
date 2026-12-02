import json,sys,argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';O=B/'corrected_v2';P=argparse.ArgumentParser();P.add_argument('--wavelength',type=int,required=True);P.add_argument('--mode',default='2_2');P.add_argument('--pol',type=int,default=0);args=P.parse_args();w=args.wavelength;lam=w*1e-6;k=2*np.pi/lam;f=np.load(O/f'mode{w}_{args.mode}_{args.pol}.npz')['field_bs'].astype(complex);dx=.003125;f=f[:,256:768,256:768]/dx;N=512;size=1024;xx=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(xx,xx);models=json.loads((B/f'ray_lct_all_{w}.json').read_text());grid=(np.arange(512)-256)*.00625;U,V=np.meshgrid(grid,grid);out=[]
for im in [0,1,2,13]:
 model=models[im];M=np.array(model['jacobian'])[:4,:];A=M[:2,:2];Bt=M[:2,2:4];D=M[2:4,2:4];Bi=np.linalg.inv(Bt);chief=np.array(model['chief']);T=Bi@A;S=D@Bi;chirp=np.exp(.5j*k*(T[0,0]*X*X+(T[0,1]+T[1,0])*X*Y+T[1,1]*Y*Y));y=np.stack((U,V));u=Bi.T@y.reshape(2,-1);df=1/(size*dx);q=np.stack([u[1]/lam/df+size//2,u[0]/lam/df+size//2]);phase=np.exp(1j*k*(chief[4]+chief[2]*U+chief[3]*V+.5*(S[0,0]*U**2+(S[0,1]+S[1,0])*U*V+S[1,1]*V**2)));field=[]
 for pol in range(2):
  pad=np.zeros((size,size),complex);pad[256:768,256:768]=f[pol]*chirp;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));z=(map_coordinates(F.real,q,order=3,mode='constant')+1j*map_coordinates(F.imag,q,order=3,mode='constant')).reshape(512,512);field.append(z*phase*dx**2/(1j*lam*np.sqrt(abs(np.linalg.det(Bt)))))
 E=np.array(field);H=np.fft.fft2(E,axes=(-2,-1));qx=np.fft.fftfreq(512,.00625)*lam;Qx,Qy=np.meshgrid(qx,qx);Pspec=np.sum(abs(H)**2,axis=0);outside=float(np.sum(Pspec[(Qx*Qx+Qy*Qy)>.0125**2])/np.sum(Pspec));edge=np.zeros((512,512),bool);edge[:16]=edge[-16:]=True;edge[:,:16]=True;edge[:,-16:]=True;edgefrac=float(np.sum(abs(E[:,edge])**2)/np.sum(abs(E)**2));out.append(dict(path=model['name'],spectral_fraction_above_na=outside,output_window_edge16_fraction=edgefrac));print(out[-1],flush=True)
(O/f'na_proxy_{w}_{args.mode}_{args.pol}.json').write_text(json.dumps(out,indent=2),encoding='utf8')
