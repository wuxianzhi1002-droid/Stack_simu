from __future__ import annotations
import importlib.util,json,hashlib,gc
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load("wave","wavefront_huygens_pilot.py");fft=load("fft","v57_pupil_fft_fullwindow.py");RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7";TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
D=json.loads(TAB.read_text(encoding="utf-8"));src=next(x for x in D["nodes"] if int(x["fiber"])==5 and int(x["node"])==21);origin=np.array([src["field_x_mm"],src["field_y_mm"],0.]);lam=365.5;order=61;nr=128;nphi=64;det=w.SURF["Fixed_8192_detector"];center=w.chief_detector(origin,lam/1000,order);q0=det["P"]+np.r_[center["xy"],0.]@det["R"].T;tr=w.trace_path(origin,[0,0,1],lam/1000,order);p0=tr["hits"][-1]["p"];d0=tr["direction"];z=float(np.dot(q0-p0,d0))
ex=det["R"][:,0]-np.dot(det["R"][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex);lo=w.chief_detector(origin,(lam-.005)/1000,order)["xy"]*1000;hi=w.chief_detector(origin,(lam+.005)/1000,order)["xy"]*1000;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp);pupil=w.pupil_data(origin,lam,order,nr,nphi)
P=pupil["points"];N=pupil["normals"];wt=pupil["weights"];area=pupil["area"];coord=np.column_stack(((P-p0)@ex,(P-p0)@ey));r0=np.linalg.norm(q0[None,:]-P,axis=1);cos0=np.abs(np.einsum("ij,ij->i",(q0[None,:]-P)/r0[:,None],N));cosplane=np.abs(N@d0);amp=np.sqrt(wt/area)*(cos0/np.maximum(cosplane,1e-12))*(z/r0);W=pupil["opls"]+r0;W-=np.average(W,weights=wt)
scale=np.max(np.linalg.norm(coord,axis=1));u=coord[:,0]/scale;v=coord[:,1]/scale;terms=[(i,j) for tot in range(9) for i in range(tot,-1,-1) for j in [tot-i]];M=np.column_stack([u**i*v**j for i,j in terms]);coef=np.linalg.lstsq(M,W,rcond=None)[0];pred=M@coef;hold=(np.arange(len(W))%5)==0;fiterr=(pred-W)*1e6
# Fixed line on the detector through chief, along dispersion; shared physical queries for FFT and RS.
off_um=np.arange(-50.,50.0001,.5);loc=center["xy"][None,:]+off_um[:,None]*dhat[None,:]/1000.;qpts=det["P"]+np.column_stack((loc,np.zeros(len(off_um))))@det["R"].T;qxy=np.column_stack(((qpts-p0)@ex,(qpts-p0)@ey));qz=(qpts-p0)@d0
all_results=[]
for name,gn,dx,nfft in [("pupil_dx_0p075",1024,.075,4096),("pupil_dx_0p0375",2048,.0375,8192)]:
 tri=Delaunay(coord);ampinterp=LinearNDInterpolator(tri,amp,fill_value=0.0);g=(np.arange(gn)-gn//2)*dx;X,Y=np.meshgrid(g,g,indexing="xy");pts=np.column_stack((X.ravel(),Y.ravel()));ad=ampinterp(pts).reshape(gn,gn);ad=np.nan_to_num(ad,nan=0.0);U=np.polynomial.polynomial.polyval2d(X/scale,Y/scale,np.zeros((1,1))) if False else np.zeros_like(ad)
 for c,(i,j) in zip(coef,terms):U+=c*(X/scale)**i*(Y/scale)**j
 field=ad*np.exp(2j*np.pi/ (lam*1e-6)*U);finite=(ad>0);r0grid=np.sqrt(X*X+Y*Y+z*z);parseval=float(np.sum(np.abs(field)**2)*dx*dx);pad=np.zeros((nfft,nfft),complex);s0=(nfft-gn)//2;pad[s0:s0+gn,s0:s0+gn]=field*dx*dx;F=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(pad)));freq=np.fft.fftshift(np.fft.fftfreq(nfft,d=dx));axis=lam*1e-6*z*freq;I=np.abs(F)**2/(lam*1e-6*z)**2;step=axis[1]-axis[0];ixf=qxy[:,0]/step+nfft/2;iyf=qxy[:,1]/step+nfft/2;If=map_coordinates(I,np.vstack((iyf,ixf)),order=1,mode="constant",cval=0.)
 # Exact RS propagation from the same rasterized complex pupil field, fixed output coordinates.
 ptsidx=np.argwhere(finite);px=g[ptsidx[:,1]];py=g[ptsidx[:,0]];ef=(field*np.exp(-2j*np.pi/(lam*1e-6)*r0grid))[finite];rs=np.zeros(len(off_um),complex);chunk=4
 for st in range(0,len(off_um),chunk):
  sl=slice(st,min(st+chunk,len(off_um)));dxq=qxy[sl,0,None]-px[None,:];dyq=qxy[sl,1,None]-py[None,:];zz=qz[sl,None];rr=np.sqrt(dxq*dxq+dyq*dyq+zz*zz);rs[sl]=np.sum((ef[None,:]*dx*dx)*(zz/rr)*np.exp(2j*np.pi/(lam*1e-6)*rr)/((lam*1e-6)*rr),axis=1)
 Ir=np.abs(rs)**2;Af=If/max(If.max(),1e-300);Ar=Ir/max(Ir.max(),1e-300);corr=float(np.corrcoef(Af,Ar)[0,1]);rms=float(np.sqrt(np.mean((Af-Ar)**2))/np.sqrt(np.mean(Ar**2)))
 def fw(y):
  p=int(np.argmax(y));h=y[p]/2;L=next((a for a in range(p-1,-1,-1) if y[a]<h<=y[a+1]),None);R=next((a for a in range(p,len(y)-1) if y[a]>=h>y[a+1]),None)
  if L is None or R is None:return None
  xl=off_um[L]+(h-y[L])*(off_um[L+1]-off_um[L])/(y[L+1]-y[L]);xr=off_um[R]+(h-y[R])*(off_um[R+1]-off_um[R])/(y[R+1]-y[R]);return float(xr-xl)
 ff=fw(If);rf=fw(Ir);row={"grid":name,"grid_n":gn,"dx_mm":dx,"nfft":nfft,"FOV_mm":gn*dx,"image_step_um":step*1000,"raster_nonzero_fraction":float(finite.mean()),"parseval_power":parseval,"fft_peak_offset_um":float(off_um[int(np.argmax(If))]),"rs_peak_offset_um":float(off_um[int(np.argmax(Ir))]),"fft_fwhm_um":ff,"rs_fwhm_um":rf,"fft_fwhm_nm":None if ff is None else ff/np.linalg.norm(disp),"rs_fwhm_nm":None if rf is None else rf/np.linalg.norm(disp),"fft_rs_profile_correlation":corr,"fft_rs_relative_rms":rms,"fft_profile":Af.tolist(),"rs_profile":Ar.tolist()};all_results.append(row);print(json.dumps({k:v for k,v in row.items() if k not in ("fft_profile","rs_profile")}),flush=True)
 del F,I,pad,field,ad,X,Y,pts,ampinterp,tri;gc.collect()
res={"identity":"v57 f5 m61 node21 degree8 W=OPL+r0; direct RS uses recovered OPL=W-r0, same field phase convention","fiber":5,"source_node":21,"wavelength_nm":lam,"order":order,"ray_grid":[nr,nphi],"ray_count":len(W),"OPD_fit_degree":8,"OPD_holdout_rms_nm":float(np.sqrt(np.mean(fiterr[hold]**2))),"OPD_holdout_p95_abs_nm":float(np.percentile(abs(fiterr[hold]),95)),"OPD_holdout_max_abs_nm":float(np.max(abs(fiterr[hold]))),"wavelength_dispersion_um_per_nm":float(np.linalg.norm(disp)),"line_offsets_um":off_um.tolist(),"results":all_results,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),"v60_source_sha256":hashlib.sha256(TAB.read_bytes()).hexdigest().upper()}
outdir=RES/"smooth_opd_fft_rs_m61_f5_365p5_v2_opl_corrected";outdir.mkdir(parents=True,exist_ok=True);f=outdir/"result.json";f.write_text(json.dumps(res,indent=2)+"\n",encoding="utf-8");print("RESULT",f,hashlib.sha256(f.read_bytes()).hexdigest().upper())
