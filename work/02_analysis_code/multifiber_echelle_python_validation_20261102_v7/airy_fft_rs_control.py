from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
lam=.0003655;f=500.;a=8.;dx=.08;ng=201;nfft=2048; k=2*np.pi/lam
x=(np.arange(ng)-(ng-1)/2)*dx;X,Y=np.meshgrid(x,x);R2=X*X+Y*Y;mask=R2<=a*a;xp=X[mask];yp=Y[mask];r2=R2[mask];dA=dx*dx
# Same discretized circular pupil and ideal thin-lens quadratic phase for FFT and RS.
field=np.zeros((ng,ng),complex);field[mask]=np.exp(-1j*np.pi*r2/(lam*f));pad=np.zeros((nfft,nfft),complex);i=(nfft-ng)//2;pad[i:i+ng,i:i+ng]=field*dA;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));freq=np.fft.fftshift(np.fft.fftfreq(nfft,d=dx));out=lam*f*freq;I=np.abs(F)**2/(lam*f)**2;step=out[1]-out[0]
xx=np.arange(-100,100.01,.5);rs=np.zeros(xx.size,complex)
for st in range(0,len(xx),10):
 qx=xx[st:st+10,None]/1000.;qy=np.zeros_like(qx);z=f
 rr=np.sqrt((qx-xp[None,:])**2+(qy-yp[None,:])**2+z*z); lens=f-np.sqrt(f*f+r2); phase=k*(lens[None,:]+rr);rs[st:st+10]=np.sum(dA*np.exp(1j*phase)/(lam*rr),axis=1)
# FFT image coordinates and RS are sampled at the same physical plane positions.
ix=xx/1000/step+nfft/2; iy=np.full(xx.size,nfft/2); from scipy.ndimage import map_coordinates
If=map_coordinates(I,np.vstack((iy,ix)),order=1,mode="constant",cval=0.);Ir=np.abs(rs)**2

def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);p=int(np.argmax(y));h=y[p]/2;L=next((q for q in range(p-1,-1,-1) if y[q]<h<=y[q+1]),None);R=next((q for q in range(p,len(y)-1) if y[q]>=h>y[q+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
A=If/max(If.max(),1e-300);B=Ir/max(Ir.max(),1e-300);u=2*np.pi*a*xx/(lam*1000*f);airy=np.ones_like(u);nz=np.abs(u)>1e-12;airy[nz]=(2*j1(u[nz])/u[nz])**2;airy/=airy.max();maskx=np.abs(xx)<=100
res={"control":"uniform circular pupil + thin-lens quadratic phase; discrete identical pupil weights","lambda_mm":lam,"f_mm":f,"pupil_radius_mm":a,"pupil_dx_mm":dx,"pupil_grid_n":ng,"pupil_samples":int(mask.sum()),"fft_n":nfft,"image_dx_um":float(step*1000),"expected_airy_fwhm_um":float(1.028*lam*f/(2*a)*1000),"fft_fwhm_um":fwhm(xx,If),"rs_fwhm_um":fwhm(xx,Ir),"analytic_airy_fwhm_um":fwhm(xx,airy),"fft_vs_rs_correlation":float(np.corrcoef(A[maskx],B[maskx])[0,1]),"fft_vs_rs_relative_rms":float(np.sqrt(np.mean((A[maskx]-B[maskx])**2))/np.sqrt(np.mean(B[maskx]**2))),"fft_vs_airy_correlation":float(np.corrcoef(A[maskx],airy[maskx])[0,1]),"parseval_power":float(I.sum()*step**2),"pupil_area_discrete_mm2":float(mask.sum()*dA),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
outdir=RES/"airy_fft_rs_control_v7";outdir.mkdir(parents=True,exist_ok=True);p=outdir/"result.json";p.write_text(json.dumps({**res,"x_um":xx.tolist(),"fft_profile":A.tolist(),"rs_profile":B.tolist(),"airy_profile":airy.tolist()},indent=2)+"\n",encoding="utf-8");print(json.dumps(res));print("RESULT",p,hashlib.sha256(p.read_bytes()).hexdigest().upper())
