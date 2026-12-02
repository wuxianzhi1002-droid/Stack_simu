from __future__ import annotations
from pathlib import Path
import importlib.util,json,hashlib,time,sys,math
import numpy as np
ROOT=Path.cwd();CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7";RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
spec=importlib.util.spec_from_file_location("w",CODE/"wavefront_huygens_pilot.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
TAB=RES.parent/"multifiber_echelle_zemax_20261101_v60/source_node_table.json";tab=json.loads(TAB.read_text(encoding="utf-8"));src=[x for x in tab["nodes"] if int(x["fiber"])==5];src.sort(key=lambda x:int(x["node"]))
LAM=365.5;ORDER=61;NA=w.CFG["na"];PIX=9.;DEG=8;FIT_NR=128;FIT_NPHI=256
NR=int(sys.argv[1]) if len(sys.argv)>1 else 128;NPHI=int(sys.argv[2]) if len(sys.argv)>2 else 256
node_arg=[int(x) for x in sys.argv[3:]];chosen=set(node_arg) if node_arg else {int(x["node"]) for x in src}
OUT=RES/"v57_fullcore_direct_RS_line_v1"/f"nr{NR}_nphi{NPHI}";OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def terms_upto(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def interp_half(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);o=np.argsort(x);x=x[o];y=y[o];pk=int(np.argmax(y));h=float(y[pk]/2);L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None);xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]));return {"peak_um":float(x[pk]),"left_um":xl,"right_um":xr,"fwhm_um":None if xl is None or xr is None else xr-xl,"fwhm_nm":None if xl is None or xr is None else (xr-xl)/DISP,"half":h}
# Same physical dispersion line for all source nodes: through physical F5 fiber-center chief on detector.
orgc=np.array([np.median([x["field_x_mm"]-x["offset_x_mm"] for x in src]),np.median([x["field_y_mm"]-x["offset_y_mm"] for x in src]),0.]);det=w.SURF["Fixed_8192_detector"];cam=w.SURF["Camera_OAP"];center=w.chief_detector(orgc,LAM/1000.,ORDER);centerxy=np.asarray(center["xy"]);lo=w.chief_detector(orgc,(LAM-.005)/1000,ORDER)["xy"]*1000;hi=w.chief_detector(orgc,(LAM+.005)/1000,ORDER)["xy"]*1000;dispvec=(hi-lo)/.01;DISP=float(np.linalg.norm(dispvec));dhat=dispvec/np.linalg.norm(dispvec);cross=np.array([-dhat[1],dhat[0]]);offsets=np.arange(-100.,800.0001,9.)
# Shared detector physical coordinates are evaluated directly on its tilted surface.
Qloc=centerxy[None,:]+(offsets[:,None]/1000.)*dhat[None,:];Q=det["P"]+(np.column_stack((Qloc,np.zeros(len(Qloc))))@det["R"].T)
cx,cy,kx,ky=w.g.curvatures(cam)
def saggrad(x,y):
 rad=1-(1+kx)*cx*cx*x*x-(1+ky)*cy*cy*y*y;s=np.sqrt(np.maximum(rad,1e-14));N=cx*x*x+cy*y*y;den=1+s;sv=N/den;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return sv,gx,gy
def fit_node(origin):
 pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup["points"]);loc=np.asarray(pup["local"]);wt=np.asarray(pup["weights"]);uv=np.asarray(pup["directions"])[:,:2]/NA;dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv0=dirs[:,:2]/NA
 if len(uv)!=len(P) or len(uv0)!=len(P):raise RuntimeError("fit ray alignment failure")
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
# Nodewise runs are checkpointed; a previously completed node is reused only if input/script hashes match.
meta={"identity":"37-node equal-area finite-core incoherent line-profile; smooth OPD/J pupil fit and direct scalar RS on exact tilted detector line","fiber":5,"wavelength_nm":LAM,"order":ORDER,"physical_fiber_center_mm":orgc.tolist(),"same_detector_line":"cross=0 through physical fiber-center chief; all nodes evaluated at identical XYZ Q points","offset_um":offsets.tolist(),"dispersion_um_per_nm":DISP,"source_node_rule":"v60 37-node original area weights; normalized by total weights after incoherent sum","fit_grid":[FIT_NR,FIT_NPHI],"propagation_grid":[NR,NPHI],"fwhm":"nearest left/right half crossing around global max, corrected linear interpolation","known_limits":["line samples only; no pixel area/cross-strip integral","single wavelength/order; no coating/polarization or unknown mechanical blockers","pupil quadrature convergence must be tested","fit is same-wavelength 20% angular holdout"]}
meta["input_sha256"]={"source_table":sha(TAB),"runner":sha(__file__),"wavefront_code":sha(CODE/"wavefront_huygens_pilot.py")}
progress={"metadata":meta,"completed_nodes":[],"node_results":[]};cp=OUT/"checkpoint.json"
if cp.exists():
 old=json.loads(cp.read_text(encoding="utf-8"));
 if old.get("metadata",{}).get("input_sha256")==meta["input_sha256"]:progress=old
else:cp.write_text(json.dumps(progress,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
start=time.time();records={int(a["node"]):a for a in progress["node_results"]}
for s in src:
 node=int(s["node"]);
 if node not in chosen or node in records:continue
 origin=np.array([s["field_x_mm"],s["field_y_mm"],0.]);qch,pup,terms,cxy,cw,fd=fit_node(origin);I=propagate(origin,pup,qch,terms,cxy,cw);rec={"node":node,"source_xy_mm":origin.tolist(),"area_weight":float(s["area_weight"]),"fit_diagnostics":fd,"intensity":I.tolist(),"fwhm":interp_half(offsets,I),"completed_elapsed_s":time.time()-start};records[node]=rec;progress["completed_nodes"]=sorted(records);progress["node_results"]=[records[k] for k in sorted(records)];cp.write_text(json.dumps(progress,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");np.savez_compressed(OUT/f"node_{node:02d}.npz",offset_um=offsets,intensity=I,source_xy_mm=origin,area_weight=np.array(s["area_weight"]));print(json.dumps({"node":node,"done":len(records),"total_requested":len(chosen),"fwhm_nm":rec["fwhm"]["fwhm_nm"],"holdout_opd_p95_nm":fd["opd_holdout_p95_nm"],"elapsed_s":round(time.time()-start,1)},ensure_ascii=False),flush=True)
if records:
 weights=np.array([records[k]["area_weight"] for k in sorted(records)]);weights=weights/weights.sum();sumI=np.sum(np.array([records[k]["intensity"] for k in sorted(records)])*weights[:,None],axis=0);summary={"metadata":meta,"completed_nodes":sorted(records),"n_completed":len(records),"total_area_weight":float(sum(weights)),"weighted_incoherent_profile":sumI.tolist(),"weighted_fwhm":interp_half(offsets,sumI),"node_fwhm_range_nm":[min(records[k]["fwhm"]["fwhm_nm"] for k in records if records[k]["fwhm"]["fwhm_nm"] is not None),max(records[k]["fwhm"]["fwhm_nm"] for k in records if records[k]["fwhm"]["fwhm_nm"] is not None)],"status":"DIAGNOSTIC_LINE_PROFILE_ONLY"};op=OUT/"result.json";op.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");print(json.dumps({"summary":str(op),"sha256":sha(op),"weighted_fwhm_nm":summary["weighted_fwhm"]["fwhm_nm"],"elapsed_s":time.time()-start},ensure_ascii=False),flush=True)
