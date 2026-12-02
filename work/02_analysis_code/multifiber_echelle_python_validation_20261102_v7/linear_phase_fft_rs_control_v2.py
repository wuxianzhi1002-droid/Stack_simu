from __future__ import annotations
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.special import j1
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
lam=.0003655;f=500.;a=8.;dx=.01;ng=1601;nfft=16384;k=2*np.pi/lam;theta=.001
x=(np.arange(ng)-(ng-1)/2)*dx;X,Y=np.meshgrid(x,x);R2=X*X+Y*Y;mask=R2<=a*a;xp=X[mask];yp=Y[mask];r2=R2[mask];dA=dx*dx
# FFT is the paraxial focal-plane transform of a uniform pupil. Direct RS explicitly includes the ideal thin-lens phase.
phase_lens=f-np.sqrt(f*f+r2);field=np.zeros((ng,ng),complex);field[mask]=np.exp(1j*k*(phase_lens+theta*xp));line=np.sum(field,axis=0)*dx;pad=np.zeros(nfft,complex);st=(nfft-ng)//2;pad[st:st+ng]=line*dx;F=np.fft.fftshift(np.fft.fft(np.fft.ifftshift(pad)));freq=np.fft.fftshift(np.fft.fftfreq(nfft,d=dx));out=lam*f*freq;If=np.abs(F)**2/(lam*f)**2
xx=np.arange(460,540.0001,.5);rs=np.zeros(xx.size,complex)
phase_lens=f-np.sqrt(f*f+r2)
for j,qx_um in enumerate(xx):
 qx=qx_um/1000.;rr=np.sqrt((qx-xp)**2+yp**2+f*f);rs[j]=np.sum(dA*np.exp(1j*k*(phase_lens+rr))/(lam*rr))
Ir=np.abs(rs)**2;Ifs=np.interp(xx/1000.,out,If,left=0.,right=0.)
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);p=int(np.argmax(y));h=y[p]/2;L=next((q for q in range(p-1,-1,-1) if y[q]<h<=y[q+1]),None);R=next((q for q in range(p,len(y)-1) if y[q]>=h>y[q+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
A=Ifs/max(Ifs.max(),1e-300);B=Ir/max(Ir.max(),1e-300);u=2*np.pi*a*(xx-theta*f*1000)/(lam*1000*f);airy=np.ones_like(u);nz=np.abs(u)>1e-12;airy[nz]=(2*j1(u[nz])/u[nz])**2;airy/=airy.max()
res={"control":"uniform circular pupil plus ideal thin lens and known linear phase; FFT vs exact RS","lambda_mm":lam,"f_mm":f,"pupil_radius_mm":a,"linear_tilt_rad":theta,"expected_peak_offset_um":theta*f*1000,"pupil_dx_mm":dx,"pupil_grid_n":ng,"pupil_samples":int(mask.sum()),"phase_gradient_nyquist_limit_mm":lam*f/(2*a),"fft_n":nfft,"image_dx_um":float((out[1]-out[0])*1000),"expected_airy_fwhm_um":float(1.028*lam*f/(2*a)*1000),"fft_fwhm_um":fwhm(xx,Ifs),"rs_fwhm_um":fwhm(xx,Ir),"analytic_airy_fwhm_um":fwhm(xx-theta*f*1000,airy),"fft_vs_rs_correlation":float(np.corrcoef(A,B)[0,1]),"fft_vs_rs_relative_rms":float(np.sqrt(np.mean((A-B)**2))/np.sqrt(np.mean(B**2))),"fft_vs_airy_correlation":float(np.corrcoef(A,airy)[0,1]),"parseval_input_area_mm2":float(mask.sum()*dA),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()}
outdir=RES/"linear_phase_fft_rs_control_v2";outdir.mkdir(parents=True,exist_ok=True);p=outdir/"result.json";p.write_text(json.dumps({**res,"x_um":xx.tolist(),"fft_profile":A.tolist(),"rs_profile":B.tolist(),"airy_profile":airy.tolist()},indent=2)+"\n",encoding="utf-8");print(json.dumps(res));print("RESULT",p,hashlib.sha256(p.read_bytes()).hexdigest().upper())
