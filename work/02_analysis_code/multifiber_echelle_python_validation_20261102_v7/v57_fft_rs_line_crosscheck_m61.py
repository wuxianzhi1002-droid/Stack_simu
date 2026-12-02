from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load("wave","wavefront_huygens_pilot.py");fft=load("fft","v57_pupil_fft_fullwindow.py")
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7";TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
D=json.loads(TAB.read_text(encoding="utf-8"));src=next(x for x in D["nodes"] if int(x["fiber"])==5 and int(x["node"])==21);origin=np.array([src["field_x_mm"],src["field_y_mm"],0.]);lam=365.5;order=61;nr=128;nphi=64;det=w.SURF["Fixed_8192_detector"]
center=w.chief_detector(origin,lam/1000,order);q0=det["P"]+np.r_[center["xy"],0.]@det["R"].T;tr=w.trace_path(origin,[0,0,1],lam/1000,order);p0=tr["hits"][-1]["p"];d0=tr["direction"];z=float(np.dot(q0-p0,d0));ex=det["R"][:,0]-np.dot(det["R"][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex);lo=w.chief_detector(origin,(lam-.005)/1000,order)["xy"]*1000;hi=w.chief_detector(origin,(lam+.005)/1000,order)["xy"]*1000;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp)
pupil=w.pupil_data(origin,lam,order,nr,nphi);fft.LAM=lam;fft.ORDER=order;fft.FIBER=5;fft.NR=nr;fft.NPHI=nphi;fft.GRID_N=1024;fft.GRID_DX=.075;fft.NFFT=4096;fft.PIX=9.
F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False)
off=np.arange(-500,501,1.);locxy=center["xy"][None,:]+off[:,None]*dhat[None,:]/1000.;qpts=det["P"]+np.column_stack((locxy,np.zeros(len(off))))@det["R"].T
trans=np.column_stack(((qpts-q0)@ex,(qpts-q0)@ey));ixf=trans[:,0]/(axis[1]-axis[0])+fft.NFFT/2;iyf=trans[:,1]/(axis[1]-axis[0])+fft.NFFT/2;If=map_coordinates(I,np.vstack((iyf,ixf)),order=1,mode="constant",cval=0.)
# Independent direct Rayleigh-Sommerfeld surface sum, same pupil ray set and physical quadrature weights.
Ir=np.abs(w.rs_field(pupil,qpts,lam,chunk=32))**2

def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);k=int(np.argmax(y));h=y[k]/2;L=next((i for i in range(k-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(k,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 return float((x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L])) and ((x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]))-(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))))
a=If/max(If.max(),1e-300);b=Ir/max(Ir.max(),1e-300);mask=(off>=-200)&(off<=200);corr=float(np.corrcoef(a[mask],b[mask])[0,1]);rms=float(np.sqrt(np.mean((a[mask]-b[mask])**2)));rel=float(rms/max(np.sqrt(np.mean(b[mask]**2)),1e-300))
out={"identity":"same pupil sample, FFT versus direct RS unpixelated dispersion-axis line","fiber":5,"source_node":21,"wavelength_nm":lam,"order":order,"pupil_grid":[nr,nphi],"fft_grid":{"grid_n":1024,"grid_dx_mm":.075,"nfft":4096,"image_step_um":step*1000},"samples":len(off),"offset_range_um":[float(off.min()),float(off.max())],"offset_step_um":1.,"parseval_fft":total,"fft_fwhm_um":fwhm(off,If),"direct_rs_fwhm_um":fwhm(off,Ir),"fft_fwhm_nm":fwhm(off,If)/np.linalg.norm(disp),"direct_rs_fwhm_nm":fwhm(off,Ir)/np.linalg.norm(disp),"normalized_profile_correlation_pm200um":corr,"normalized_profile_relative_rms_pm200um":rel,"offset_um":off.tolist(),"fft_profile_normalized":a.tolist(),"direct_rs_profile_normalized":b.tolist(),"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),"v60_source_sha256":hashlib.sha256(TAB.read_bytes()).hexdigest().upper()}
outdir=RES/"fft_rs_line_crosscheck_m61_f5_365p5";outdir.mkdir(parents=True,exist_ok=True);f=outdir/"result.json";f.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8");print(json.dumps({k:v for k,v in out.items() if k not in ("offset_um","fft_profile_normalized","direct_rs_profile_normalized")}));print("RESULT",f,hashlib.sha256(f.read_bytes()).hexdigest().upper())
