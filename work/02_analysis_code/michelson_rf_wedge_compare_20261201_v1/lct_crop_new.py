import json,sys,importlib.util,time,argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[3];import os;BASE=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1'/os.environ['RF_CASE'];O=BASE;SRC=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v2';g=json.loads((R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json').read_text());centers=np.array(g['fiber_centers_mm']);p=R/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py';spec=importlib.util.spec_from_file_location('it',p);it=importlib.util.module_from_spec(spec);sys.modules[spec.name]=it;spec.loader.exec_module(it)
parser=argparse.ArgumentParser();parser.add_argument('--wavelength',type=int,required=True);parser.add_argument('--mode',default='2_2');parser.add_argument('--polarization',type=int,default=0);args=parser.parse_args();w=float(args.wavelength);models=json.loads((BASE/f'ray_lct_all_{w:g}.json').read_text());lam=w*1e-6;k=2*np.pi/lam;n=np.sqrt(1+sum(b*(w/1000)**2/((w/1000)**2-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))));ns=it.indices([w],reference=float(n));rw=it.rt([w],ns[1:],[30,10,40,40],polarization='s')[0][0];r=(n-1)/(n+1);tout=4*n/(1+n)**2;co=np.r_[.5*tout*r,np.array([.5*tout*4*n/(1+n)**2*rw*(-r*rw)**(j-1) for j in range(1,13)])]
mode=np.load(SRC/f'mode{w:g}_{args.mode}_{args.polarization}.npz');f=mode['field_bs'].astype(complex);f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;dx0=float(mode['pitch_m'])*1000

def calc(f,down,pad,outn):
 start=time.perf_counter();f=f/dx0
 if down==2:f=f[:,256:768,256:768]
 dx=dx0;N=f.shape[-1];size=pad*N;xx=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(xx,xx);pts=np.linspace(-.1,.1,outn);U,V=np.meshgrid(pts,pts);inside=U*U+V*V<=.1**2;du=pts[1]-pts[0];outpoints=np.stack([np.stack((U+c[0],V+c[1]),axis=0) for c in centers]);fields=np.empty((14,5,2,outn,outn),complex);tests=[]
 for im,model in enumerate(models):
  M=np.array(model['jacobian'])[:4,:];A=M[:2,:2];B=M[:2,2:4];D=M[2:4,2:4];Bi=np.linalg.inv(B);chief=np.array(model['chief']);T=Bi@A;S=D@Bi;chirp=np.exp(.5j*k*(T[0,0]*X*X+(T[0,1]+T[1,0])*X*Y+T[1,1]*Y*Y));y=outpoints-chief[:2][None,:,None,None];u=Bi@y.reshape(5,2,-1);fx=u[:,0,:]/lam;fy=u[:,1,:]/lam;df=1/(size*dx);q=np.stack([fy.ravel()/df+size//2,fx.ravel()/df+size//2]);phase=np.exp(1j*k*(chief[4]+chief[2]*y[:,0]+chief[3]*y[:,1]+.5*(S[0,0]*y[:,0]**2+(S[0,1]+S[1,0])*y[:,0]*y[:,1]+S[1,1]*y[:,1]**2)));pref=dx**2/(1j*lam*np.sqrt(abs(np.linalg.det(B))))
  for pol in range(2):
   E=f[pol]*chirp; F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(E),s=(size,size))) if False else None
   padarr=np.zeros((size,size),complex);off=(size-N)//2;padarr[off:off+N,off:off+N]=E;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(padarr)))
   Fv=(map_coordinates(F.real,q,order=3,mode='constant')+1j*map_coordinates(F.imag,q,order=3,mode='constant')).reshape(5,outn,outn);fields[im,:,pol]=Fv*phase*pref
   if im==0 and pol==0:
    direct=[]
    for h in [0,(outn*outn)//2,outn*outn-1]:
     ax=fx[0,h];ay=fy[0,h];z=np.sum(E*np.exp(-2j*np.pi*(ax*X+ay*Y)));interp=Fv.reshape(5,-1)[0,h];direct.append(abs(z-interp)/max(abs(z),1e-30))
    tests=direct
  print('path',im,'down',down,'pad',pad,flush=True)
 sample=np.einsum('i,ircyx->rcyx',co,fields[1:]);ref=-.5*fields[0];Ps=np.sum(abs(sample)**2*inside[None,None],axis=(1,2,3))*du**2;Pr=np.sum(abs(ref)**2*inside[None,None],axis=(1,2,3))*du**2;C=np.sum(sample*np.conj(ref)*inside[None,None],axis=(1,2,3))*du**2;return dict(Ps=Ps,Pr=Pr,C=C,tests=tests,seconds=time.perf_counter()-start,fields=fields)
a=calc(f,2,2,33);b=calc(f,1,2,33);np.savez_compressed(O/f'lct_{w:g}_crop_v4_{args.mode}_{args.polarization}.npz',P_sample_a=a['Ps'],P_reference_a=a['Pr'],C_a=a['C'],P_sample_b=b['Ps'],P_reference_b=b['Pr'],C_b=b['C'],fields_1024=b['fields']);res={'crop512_pad2_seconds':a['seconds'],'full1024_pad2_seconds':b['seconds'],'direct_dft_relative_errors_full':b['tests'],'max_abs_cross_diff':float(np.max(abs(a['C']-b['C']))),'max_rel_cross_diff':float(np.max(abs(a['C']-b['C'])/np.maximum(abs(b['C']),1e-30))),'ps_full':b['Ps'].tolist(),'pr_full':b['Pr'].tolist(),'c_real_full':b['C'].real.tolist(),'c_imag_full':b['C'].imag.tolist(),'definition':f'single GH5 node {args.mode}, polarization {args.polarization}; actual BS field and LCT, 13 coherently summed; scalar ideal BS, common finite disk sampling; no NA filter','caution':'not GH5 ensemble or complete scientific acceptance'};(O/f'lct_{w:g}_crop_v4_{args.mode}_{args.polarization}.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps(res,indent=2),flush=True)
