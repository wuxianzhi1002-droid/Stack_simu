from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load("wave","wavefront_huygens_pilot.py");fft=load("fft","v57_pupil_fft_fullwindow.py")
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7";TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
D=json.loads(TAB.read_text(encoding="utf-8"));src=next(x for x in D["nodes"] if int(x["fiber"])==5 and int(x["node"])==21);origin=np.array([src["field_x_mm"],src["field_y_mm"],0.]);lam=365.5;order=61;det=w.SURF["Fixed_8192_detector"]
center=w.chief_detector(origin,lam/1000,order);q0=det["P"]+np.r_[center["xy"],0.]@det["R"].T;tr=w.trace_path(origin,[0,0,1],lam/1000,order);p0=tr["hits"][-1]["p"];d0=tr["direction"];z=float(np.dot(q0-p0,d0));ex=det["R"][:,0]-np.dot(det["R"][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
lo=w.chief_detector(origin,(lam-.005)/1000,order)["xy"]*1000;hi=w.chief_detector(origin,(lam+.005)/1000,order)["xy"]*1000;disp=(hi-lo)/.01;dhat=disp/np.linalg.norm(disp)
pupil=w.pupil_data(origin,lam,order,128,64);P=pupil["points"];N=pupil["normals"];A=pupil["area"];wt=pupil["weights"];r0=np.linalg.norm(q0[None,:]-P,axis=1);W=pupil["opls"]+r0;W-=np.average(W,weights=wt)
results=[]
for name,gn,dx,nfft in [("base",512,.15,2048),("pad2",512,.15,4096),("raster2",1024,.075,4096)]:
 fft.LAM=lam;fft.ORDER=order;fft.FIBER=5;fft.NR=128;fft.NPHI=64;fft.GRID_N=gn;fft.GRID_DX=dx;fft.NFFT=nfft;fft.PIX=9.
 F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False);pix,pm,qpts,cosdet=fft.window_map(I,axis,det,center["xy"],q0,ex,ey,d0,dhat,101,.5)
 ix0=int(np.floor((center["xy"][0]*1000+36.864e3)/9));iy0=int(np.floor((center["xy"][1]*1000+36.864e3)/9));o=np.arange(-50,51);px=-36.864e3+(ix0+o+.5)*9;py=-36.864e3+(iy0+o+.5)*9;PX,PY=np.meshgrid(px,py);ss=(PX-center["xy"][0]*1000)*dhat[0]+(PY-center["xy"][1]*1000)*dhat[1];bins=np.floor((ss+4.5)/9).astype(int);ids=np.arange(bins.min(),bins.max()+1);profile=np.array([pix[bins==i].sum() for i in ids]);pk=int(np.argmax(profile));h=profile[pk]/2;L=next((i for i in range(pk-1,-1,-1) if profile[i]<h<=profile[i+1]),None);R=next((i for i in range(pk,len(profile)-1) if profile[i]>=h>profile[i+1]),None);fw=None if L is None or R is None else ((ids[R]+(h-profile[R])/(profile[R+1]-profile[R]))-(ids[L]+(h-profile[L])/(profile[L+1]-profile[L])))*9/np.linalg.norm(disp)
 row={"grid":name,"grid_n":gn,"grid_dx_mm":dx,"nfft":nfft,"image_step_um":step*1000,"pupil_field_nonzero_fraction":float(np.count_nonzero(field)/field.size),"field_raster_power":float(np.sum(abs(field)**2)*dx**2),"parseval_power":total,"window_capture":float(pix.sum()/total),"fwhm_nm":fw};results.append(row);print(json.dumps(row),flush=True)
uniq=len(np.unique(np.round(pupil["local"][:,:2],12),axis=0));tri=pupil["triangles"];diag={"unique_local_points":uniq,"input_points":len(P),"triangles":tri,"duplicate_points":len(P)-uniq,"pupil_area_sum_mm2":float(A.sum()),"area_min_max_mm2":[float(A.min()),float(A.max())],"opd_weighted_rms_mm":float(np.sqrt(np.average(W*W,weights=wt))),"opd_weighted_rms_nm":float(np.sqrt(np.average(W*W,weights=wt))*1e6),"opd_min_max_mm":[float(W.min()),float(W.max())],"nan_field_count":int(np.isnan(field).sum())}
outdir=RES/"fixed_ray_grid_refinement_m61_f5_365p5";outdir.mkdir(parents=True,exist_ok=True);scriptsha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper();out={"identity":"fixed NR128xNPHI64 pupil samples, image raster / FFT grid refinement only","fiber":5,"source_node":21,"wavelength_nm":lam,"order":order,"pupil_diagnostics":diag,"grid_results":results,"runner_sha256":scriptsha,"v60_source_sha256":hashlib.sha256(TAB.read_bytes()).hexdigest().upper()};f=outdir/"result.json";f.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8");print("RESULT",f,hashlib.sha256(f.read_bytes()).hexdigest().upper())
