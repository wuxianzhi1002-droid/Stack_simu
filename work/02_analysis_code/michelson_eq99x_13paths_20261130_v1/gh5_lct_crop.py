import json,sys,importlib.util,time,argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';g=json.loads((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_text());centers=np.array(g['fiber_centers_mm']);p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
parser=argparse.ArgumentParser();parser.add_argument('--wavelength',type=int,required=True);w=float(parser.parse_args().wavelength);models=json.loads((O/f'ray_lct_all_{w:g}.json').read_text());lam=w*1e-6;k=2*np.pi/lam;n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));ns=it.indices([w],reference=float(n));rw=it.rt([w],ns[1:],[30,10,40,40],polarization='s')[0][0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.r_[.5*tout*r,np.array([.5*tout*4*n/(1+n)**2*rw*(-r*rw)**(j-1) for j in range(1,13)])]
mode=np.load(O/f'mode{w:g}_2_2_0.npz');f=mode['field_bs'].astype(complex);dx0=float(mode['pitch_m'])*1000

def calc(f,down,pad,outn):
 start=time.perf_counter();f=f/dx0
 if down==2:f=f[:,256:768,256:768]
 dx=dx0;N=f.shape[-1];size=pad*N;xx=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(xx,xx);pts=np.linspace(-.1,.1,outn);U,V=np.meshgrid(pts,pts);inside=U*U+V*V<=.1**2;du=pts[1]-pts[0];outpoints=np.stack([np.stack((U+c[0],V+c[1]),axis=0) for c in centers]);fields=np.empty((14,5,2,outn,outn),complex);tests=[]
 for im,model in enumerate(models):
  M=np.array(model['jacobian'])[:4,:];A=M[:2,:2];B=M[:2,2:4];D=M[2:4,2:4];Bi=np.linalg.inv(B);chief=np.array(model['chief']);T=Bi@A;S=D@Bi;chirp=np.exp(.5j*k*(T[0,0]*X*X+(T[0,1]+T[1,0])*X*Y+T[1,1]*Y*Y));y=outpoints-chief[:2][None,:,None,None];u=Bi.T@y.reshape(5,2,-1);fx=u[:,0,:]/lam;fy=u[:,1,:]/lam;df=1/(size*dx);q=np.stack([fy.ravel()/df+size//2,fx.ravel()/df+size//2]);phase=np.exp(1j*k*(chief[4]+chief[2]*y[:,0]+chief[3]*y[:,1]+.5*(S[0,0]*y[:,0]**2+(S[0,1]+S[1,0])*y[:,0]*y[:,1]+S[1,1]*y[:,1]**2)));pref=dx**2/(1j*lam*np.sqrt(abs(np.linalg.det(B))))
  for pol in range(2):
   E=f[pol]*chirp; F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(E),s=(size,size))) if False else None
   padarr=np.zeros((size,size),complex);off=(size-N)//2;padarr[off:off+N,off:off+N]=E;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(padarr)))
   Fv=(map_coordinates(F.real,q,order=3,mode='constant')+1j*map_coordinates(F.imag,q,order=3,mode='constant')).reshape(5,outn,outn);fields[im,:,pol]=Fv*phase*pref
   if im==0 and pol==0:
    direct=[]
    for h in [0,(outn*outn)//2,outn*outn-1]:
     ax=fx[0,h];ay=fy[0,h];z=np.sum(E*np.exp(-2j*np.pi*(ax*X+ay*Y)));interp=Fv.reshape(5,-1)[0,h];direct.append(abs(z-interp)/max(abs(z),1e-30))
    tests=direct
  pass
 sample=np.einsum('i,ircyx->rcyx',co,fields[1:]);ref=-.5*fields[0];Ps=np.sum(abs(sample)**2*inside[None,None],axis=(1,2,3))*du**2;Pr=np.sum(abs(ref)**2*inside[None,None],axis=(1,2,3))*du**2;C=np.sum(sample*np.conj(ref)*inside[None,None],axis=(1,2,3))*du**2;return dict(Ps=Ps,Pr=Pr,C=C,tests=tests,seconds=time.perf_counter()-start,fields=fields)
rows=json.loads((O/f'field_interface_{w:g}.json').read_text())['rows']; gram=np.zeros((5,13,13),complex);cross=np.zeros((5,13),complex);pr=np.zeros(5);points=np.linspace(-.1,.1,33);X,Y=np.meshgrid(points,points);mask=X*X+Y*Y<=.1**2;du=points[1]-points[0];t0=time.perf_counter()
for j,row in enumerate(rows):
 if row['id']=='2_2' and row['polarization']==0:
  inputf=np.load(O/row['output'])['field_bs'].astype(complex)
 else:inputf=np.load(O/row['output'])['field_bs'].astype(complex)
 a=calc(inputf,2,2,33);fs=a['fields'][1:]*co[:,None,None,None,None];ref=-.5*a['fields'][0];wt=row['source_weight']*row['polarization_weight'];pr+=wt*a['Pr']
 for i in range(13):
  cross[:,i]+=wt*np.sum(fs[i]*np.conj(ref)*mask[None,None],axis=(1,2,3))*du**2
  for h in range(13):gram[:,i,h]+=wt*np.sum(fs[i]*np.conj(fs[h])*mask[None,None],axis=(1,2,3))*du**2
 if (j+1)%5==0:print('mode',j+1,'of',len(rows),'elapsed_s',time.perf_counter()-t0,flush=True)
np.savez_compressed(O/f'gh5_{w:g}_gram_crop512.npz',gram=gram,cross=cross,Pr=pr);Ps=gram.sum(axis=(1,2)).real;C=cross.sum(axis=1);V=2*abs(C)/(Ps+pr);out={'wavelength_nm':w,'source_modes':25,'polarizations':2,'elapsed_s':time.perf_counter()-t0,'Ps':Ps.tolist(),'Pr':pr.tolist(),'C_real':C.real.tolist(),'C_imag':C.imag.tolist(),'visibility':V.tolist(),'basis':'full finite core, GH5 incoherent sum of same-source 13-path complex contributions; scalar ideal BS; achromatic source perturbation proxy','status':'preliminary engineering, no exact NA filter, no full vector optics, cropped 512 input preserving original spatial pitch; grid sensitivity validation on central mode'};(O/f'gh5_{w:g}_crop512.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2),flush=True)
