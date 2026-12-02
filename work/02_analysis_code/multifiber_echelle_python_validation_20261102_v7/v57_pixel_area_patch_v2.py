from __future__ import annotations
from pathlib import Path
import importlib.util,json,hashlib,time,sys,math
import numpy as np
ROOT=Path.cwd();CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7";RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
spec=importlib.util.spec_from_file_location("w",CODE/"wavefront_huygens_pilot.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
TAB=RES.parent/"multifiber_echelle_zemax_20261101_v60/source_node_table.json";tab=json.loads(TAB.read_text(encoding="utf-8"));src=[x for x in tab["nodes"] if int(x["fiber"])==5];src.sort(key=lambda x:int(x["node"]))
LAM=365.5;ORDER=61;NA=w.CFG["na"];PIX=9.;DEG=8;FIT_NR=128;FIT_NPHI=256
NR=int(sys.argv[1]) if len(sys.argv)>1 else 128;NPHI=int(sys.argv[2]) if len(sys.argv)>2 else 256
chosen=set(int(x) for x in sys.argv[3:]) if len(sys.argv)>3 else {1,19}
OUT=RES/"v57_pixel_area_patch_v2"/f"nr{NR}_nphi{NPHI}";OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def terms_upto(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def interp_half(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);o=np.argsort(x);x=x[o];y=y[o];pk=int(np.argmax(y));h=float(y[pk]/2);L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None);xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]));return {"peak_um":float(x[pk]),"left_um":xl,"right_um":xr,"fwhm_um":None if xl is None or xr is None else xr-xl,"fwhm_nm":None if xl is None or xr is None else (xr-xl)/DISP,"half":h}
# Fixed global detector coordinate axes and ideal 9um square active pixel grid.
orgc=np.array([np.median([x["field_x_mm"]-x["offset_x_mm"] for x in src]),np.median([x["field_y_mm"]-x["offset_y_mm"] for x in src]),0.]);det=w.SURF["Fixed_8192_detector"];cam=w.SURF["Camera_OAP"];center=w.chief_detector(orgc,LAM/1000.,ORDER);centerxy=np.asarray(center["xy"]);lo=w.chief_detector(orgc,(LAM-.005)/1000,ORDER)["xy"]*1000;hi=w.chief_detector(orgc,(LAM+.005)/1000,ORDER)["xy"]*1000;dispvec=(hi-lo)/.01;DISP=float(np.linalg.norm(dispvec));dhat=dispvec/np.linalg.norm(dispvec);cross=np.array([-dhat[1],dhat[0]]);Q=np.zeros((1,3),float)
cx,cy,kx,ky=w.g.curvatures(cam)
def saggrad(x,y):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y;s=np.sqrt(np.maximum(rad,1e-14));N=cx*x*x+cy*y*y;den=1+s;sv=N/den;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return sv,gx,gy
def fit_node(origin):
 pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup["points"]);loc=np.asarray(pup["local"]);wt=np.asarray(pup["weights"]);dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=dirs[:,:2]/NA
 if len(uv)!=len(P):raise RuntimeError("fit ray alignment failure")
 qch=w.chief_detector(origin,LAM/1000.,ORDER);q0=det["P"]+np.r_[qch["xy"],0.]@det["R"].T;rr=np.linalg.norm(q0[None,:]-P,axis=1);W=pup["opls"]+rr;W-=np.average(W,weights=wt);keep=np.arange(len(W))%5!=0;hold=~keep;terms=terms_upto(DEG);A=design(uv[:,0],uv[:,1],terms);cxymat=np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0];coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];xyerr=(A[hold]@cxymat-loc[hold,:2])*1000.;werr=(A[hold]@coefw-W[hold])*1e6
 return qch,pup,terms,cxymat,coefw,{"fit_rays":len(P),"degree":DEG,"map_holdout_p95_um":float(np.quantile(np.linalg.norm(xyerr,axis=1),.95)),"map_holdout_max_um":float(np.max(np.linalg.norm(xyerr,axis=1))),"opd_holdout_p95_nm":float(np.quantile(np.abs(werr),.95)),"opd_holdout_max_nm":float(np.max(np.abs(werr)))}
def propagate(origin,pup,qch,terms,cxymat,coefw):
 gx,gw=np.polynomial.legendre.leggauss(NR);r=(gx+1)*.5;wr=gw*.5;phi=(np.arange(NPHI)+.5)*(2*np.pi/NPHI);U=(r[:,None]*np.cos(phi)[None,:]).ravel();V=(r[:,None]*np.sin(phi)[None,:]).ravel();A=design(U,V,terms);XY=A@cxymat;X,Y=XY.T;W=A@coefw;
 dxu=np.zeros(len(U));dxv=np.zeros(len(U));dyu=np.zeros(len(U));dyv=np.zeros(len(U))
 for cc,(i,j) in zip(cxymat,terms):
  if i:dxu+=cc[0]*i*U**(i-1)*V**j;dyu+=cc[1]*i*U**(i-1)*V**j
  if j:dxv+=cc[0]*j*U**i*V**(j-1);dyv+=cc[1]*j*U**i*V**(j-1)
 sag,gxv,gyv=saggrad(X,Y);J=np.abs(dxu*dyv-dxv*dyu)*np.sqrt(1+gxv*gxv+gyv*gyv);Rcam=np.asarray(cam["R"]);Pq=np.asarray(cam["P"])+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];rref=np.linalg.norm((det["P"]+np.r_[qch["xy"],0.]@det["R"].T)[None,:]-Pq,axis=1);cos0=np.abs(np.einsum("ij,ij->i",((det["P"]+np.r_[qch["xy"],0.]@det["R"].T)[None,:]-Pq)/rref[:,None],N));tr=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER);p0=tr["hits"][-1]["p"];d0=np.asarray(tr["direction"]);z=float((det["P"]+np.r_[qch["xy"],0.]@det["R"].T-p0)@d0);cosplane=np.abs(N@d0);rw=np.repeat(r*wr,NPHI)*(2*np.pi/NPHI);amp=np.sqrt(np.maximum(J,0))*rw*(cos0/np.maximum(cosplane,1e-12))*(z/rref);phasebase=W-rref;k=2*np.pi/(LAM*1e-6);out=np.empty(len(Q),float)
 for j,q in enumerate(Q):
  dv=q[None,:]-Pq;rr=np.linalg.norm(dv,axis=1);ob=np.abs(np.einsum("ij,ij->i",dv/rr[:,None],N));phs=np.remainder(k*(phasebase+rr),2*np.pi);F=np.sum(amp*ob*np.exp(1j*phs)/(LAM*1e-6*rr));out[j]=abs(F)**2
 return out

def pixel_patch_targets(node, nsub):
 # Use the saved 512x4096 same-node line profile to anchor a local 3x3 pixel ROI at its measured peak.
 line_dir=RES/"v57_fullcore_direct_RS_line_v3_fullwindow"/"nr512_nphi4096"/f"node_{node:02d}.npz"
 if not line_dir.exists(): line_dir=RES/"v57_fullcore_direct_RS_line_v3_fullwindow"/"nr1024_nphi8192"/f"node_{node:02d}.npz"
 line=np.load(line_dir);line_offsets=np.asarray(line["offset_um"],float);line_I=np.asarray(line["intensity"],float);peak_offset=float(line_offsets[int(np.argmax(line_I))])
 local_peak=centerxy+(peak_offset/1000.)*dhat
 centers=np.arange(8192,dtype=float)*.009-36.864+.0045
 ix=int(np.argmin(abs(centers-local_peak[0])));iy=int(np.argmin(abs(centers-local_peak[1])))
 ids_x=np.arange(ix-1,ix+2);ids_y=np.arange(iy-1,iy+2)
 sub=(np.arange(nsub,dtype=float)+.5)/nsub-.5
 xx,yy=np.meshgrid(centers[ids_x,None]+sub[None,:]*.009,centers[ids_y,None]+sub[None,:]*.009,indexing="ij")
 qloc=np.column_stack((xx.ravel(),yy.ravel()));qglobal=det["P"]+(np.column_stack((qloc,np.zeros(len(qloc))))@det["R"].T)
 return qglobal, peak_offset, local_peak.tolist(), [int(ix),int(iy)], ids_x.tolist(),ids_y.tolist(),line_dir

# Independently checkpoint 2-D square pixel-area samples for two source locations.
META={"identity":"v57 local 3x3 global-sensor pixel patch; direct RS tilted plane; 3x3 vs 5x5 midpoint area quadrature","fiber":5,"wavelength_nm":LAM,"order":ORDER,"physical_fiber_center_mm":orgc.tolist(),"source_nodes":"v60 37-node area stencil, nodes selected explicitly; no noncoherent 37-node result in this stage","pupil_grid":[NR,NPHI],"fit_grid":[FIT_NR,FIT_NPHI],"pixel_pitch_mm":.009,"active_square_half_width_mm":36.864,"pixel_area_rule":"integrate I(x,y) over each fixed sensor-aligned 9um x 9um square using midpoint nsub x nsub quadrature; report raw integrated patch signal, no renormalization","patch":"3x3 active pixels centered nearest the saved line-profile global peak pixel; per-node position, not a frozen extraction","nsub_levels":[3,5],"runner_sha256":sha(__file__),"wavefront_code_sha256":sha(CODE/"wavefront_huygens_pilot.py")}
records=[];t0=time.time()
for node in sorted(chosen):
 s=next(x for x in src if int(x["node"])==node);origin=np.array([s["field_x_mm"],s["field_y_mm"],0.]);qch,pup,terms,cxy,cw,fd=fit_node(origin);levels={}
 for nsub in (3,5):
  qglobal,peakoff,peaklocal,pixel_index,idsx,idsy,line_path=pixel_patch_targets(node,nsub);Q=qglobal;raw=propagate(origin,pup,qch,terms,cxy,cw);pix=raw.reshape(3,3,nsub,nsub).mean(axis=(2,3))*(.009*.009)
  levels[str(nsub)]={"peak_offset_um_from_chief":peakoff,"peak_local_sensor_xy_mm":peaklocal,"nearest_active_pixel_index_xy":pixel_index,"patch_pixel_indices_x":idsx,"patch_pixel_indices_y":idsy,"pixel_power_integral_relative_units":pix.tolist(),"patch_integrated_signal_relative_units":float(pix.sum()),"subsample_intensity_min":float(raw.min()),"subsample_intensity_max":float(raw.max()),"n_field_samples":len(raw),"line_anchor_path":str(line_path.relative_to(ROOT))}
  OUT.mkdir(parents=True,exist_ok=True);np.savez_compressed(OUT/f"node_{node:02d}_nsub{nsub}.npz",pixel_integral=pix,raw_subsample_intensity=raw,pixel_indices_x=np.array(idsx),pixel_indices_y=np.array(idsy),pixel_pitch_mm=np.array(.009),peak_offset_um=np.array(peakoff))
  write=(OUT/f"checkpoint_node_{node:02d}_nsub{nsub}.json");write.write_text(json.dumps({"metadata":META,"node":node,"source_xy_mm":origin.tolist(),"area_weight":float(s["area_weight"]),"fit_diagnostics":fd,"level":levels[str(nsub)],"completed_elapsed_s":time.time()-t0},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 dif=np.asarray(levels["5"]["pixel_power_integral_relative_units"])-np.asarray(levels["3"]["pixel_power_integral_relative_units"]);den=np.maximum(np.abs(np.asarray(levels["5"]["pixel_power_integral_relative_units"])),np.max(np.abs(np.asarray(levels["5"]["pixel_power_integral_relative_units"]))) * 1e-12)
 records.append({"node":node,"source_xy_mm":origin.tolist(),"area_weight":float(s["area_weight"]),"fit_diagnostics":fd,"levels":levels,"nsub5_minus_nsub3_relative_to_local_max":(dif/float(np.max(np.abs(np.asarray(levels["5"]["pixel_power_integral_relative_units"]))))).tolist(),"max_abs_pixel_difference_relative_to_patch_peak":float(np.max(np.abs(dif))/np.max(np.abs(np.asarray(levels["5"]["pixel_power_integral_relative_units"]))))})
 print(json.dumps({"node":node,"nsub3_patch_signal":levels["3"]["patch_integrated_signal_relative_units"],"nsub5_patch_signal":levels["5"]["patch_integrated_signal_relative_units"],"relative_total_change":levels["5"]["patch_integrated_signal_relative_units"]/levels["3"]["patch_integrated_signal_relative_units"]-1,"max_pixel_change_relative_peak":records[-1]["max_abs_pixel_difference_relative_to_patch_peak"],"elapsed_s":round(time.time()-t0,1)},ensure_ascii=False),flush=True)
summary={"metadata":META,"records":records,"status":"LOCAL_PIXEL_AREA_DIAGNOSTIC_ONLY; not full fixed extraction, no full cross-strip or complete fiber incoherent sum; candidate engineering ROI centered at measured line peak"}
(OUT/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps({"summary":str(OUT/"summary.json"),"sha256":sha(OUT/"summary.json"),"elapsed_s":time.time()-t0},ensure_ascii=False),flush=True)
