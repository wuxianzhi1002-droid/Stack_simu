from __future__ import annotations
from pathlib import Path
import importlib.util,json,hashlib,time,sys,math
import numpy as np
from scipy.interpolate import PchipInterpolator
BACKEND=sys.argv[5].lower() if len(sys.argv)>5 else "cpu"
if BACKEND not in ("cpu","gpu"): raise SystemExit("backend must be cpu or gpu")
NODE_ONLY=None if len(sys.argv)<=6 or sys.argv[6].lower() in ("all","none","*") else int(sys.argv[6])
GPU_SPEC=importlib.util.spec_from_file_location("direct_rs_backend",Path.cwd()/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_backend_v1.py")
gpu_backend=importlib.util.module_from_spec(GPU_SPEC);GPU_SPEC.loader.exec_module(gpu_backend)
ROOT=Path.cwd();CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7";RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
spec=importlib.util.spec_from_file_location("w",CODE/"wavefront_huygens_pilot.py");w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
FIBER=int(sys.argv[9]) if len(sys.argv)>9 else 5
TAB=RES.parent/"multifiber_echelle_zemax_20261101_v60/source_node_table.json";tab=json.loads(TAB.read_text(encoding="utf-8"));src=[x for x in tab["nodes"] if int(x["fiber"])==FIBER];src.sort(key=lambda x:int(x["node"]))
LAM=float(sys.argv[7]) if len(sys.argv)>7 else 400.0;ORDER=int(sys.argv[8]) if len(sys.argv)>8 else 56;NA=w.CFG["na"];PIX=9.;DEG=8;FIT_NR=32;FIT_NPHI=64
NR=int(sys.argv[1]) if len(sys.argv)>1 else 32;NPHI=int(sys.argv[2]) if len(sys.argv)>2 else 64
PATCH=int(sys.argv[3]) if len(sys.argv)>3 else 21;NSUB=int(sys.argv[4]) if len(sys.argv)>4 else 3
OUT=RES/"v57_gpu_migration_v1"/"same_anchor_fullcore_roi_closure_v10"/f"f{FIBER}_{LAM:g}nm_m{ORDER}_nr{NR}_np{NPHI}_p{PATCH}_s{NSUB}_{BACKEND}";OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def terms_upto(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def crossings(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);pk=int(np.argmax(y));h=float(y[pk]/2);L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]))
 return {"peak_um":float(x[pk]),"left_um":xl,"right_um":xr,"fwhm_um":None if xl is None or xr is None or xr<=xl else xr-xl,"half_max":h,"invalid_reason":"missing_or_reversed_half_crossing" if xl is None or xr is None or xr<=xl else None}
def saggrad(x,y):
 c=CODE # use biconic params through helper below
 rad=1-(1+ky)*cy*cy*x*x-(1+kx)*cx*cx*y*y;s=np.sqrt(np.maximum(rad,1e-14));N=cy*x*x+cx*y*y;den=1+s;sv=N/den;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return sv,gx,gy
orgc=np.array([np.median([x["field_x_mm"]-x["offset_x_mm"] for x in src]),np.median([x["field_y_mm"]-x["offset_y_mm"] for x in src]),0.]);det=w.SURF["Fixed_8192_detector"];cam=w.SURF["Camera_OAP"]
requested_cal_lams=np.arange(LAM-6.,LAM+6.00001,.125);requested_cal_lams=requested_cal_lams[np.abs(requested_cal_lams-LAM)>1e-9]
calibration_trace=[(float(t),w.chief_detector(orgc,float(t)/1000.,ORDER)) for t in requested_cal_lams]
valid_cal=[(t,np.asarray(q["xy"],float)) for t,q in calibration_trace if q.get("status")=="ok" and "xy" in q]
invalid_cal=[{"wavelength_nm":t,"status":q.get("status","missing_status"),"at":q.get("at"),"error":q.get("error")} for t,q in calibration_trace if q.get("status")!="ok" or "xy" not in q]
center_trace=w.chief_detector(orgc,LAM/1000.,ORDER)
if center_trace.get("status")!="ok" or "xy" not in center_trace: raise RuntimeError("CENTER_CHIEF_RAY_INVALID "+json.dumps(center_trace,ensure_ascii=False))
cal_lams=np.asarray([t for t,_ in valid_cal],float);cal_xy=np.asarray([xy for _,xy in valid_cal],float)
if len(cal_lams)<9 or np.count_nonzero(cal_lams<LAM)<4 or np.count_nonzero(cal_lams>LAM)<4: raise RuntimeError("INSUFFICIENT_VALID_CHIEF_CALIBRATION "+json.dumps({"valid_count":len(cal_lams),"left_count":int(np.count_nonzero(cal_lams<LAM)),"right_count":int(np.count_nonzero(cal_lams>LAM)),"invalid":invalid_cal},ensure_ascii=False))
steps=np.diff(cal_lams);gap_ok=np.isclose(steps,.125,rtol=0,atol=1e-8)|((cal_lams[:-1]<LAM)&(cal_lams[1:]>LAM)&np.isclose(steps,.25,rtol=0,atol=1e-8))
if not np.all(gap_ok): raise RuntimeError("NONCONTIGUOUS_VALID_CHIEF_CALIBRATION "+json.dumps({"valid_wavelengths_nm":cal_lams.tolist(),"steps_nm":steps.tolist()},ensure_ascii=False))
pxcal=PchipInterpolator(cal_lams,cal_xy[:,0]);pycal=PchipInterpolator(cal_lams,cal_xy[:,1]);centerxy=np.array([pxcal(LAM),pycal(LAM)]);dispvec=np.array([pxcal.derivative()(LAM),pycal.derivative()(LAM)]);DISP=float(np.linalg.norm(dispvec))*1000.;dhat=dispvec/np.linalg.norm(dispvec);direct_holdout_xy=np.asarray(center_trace["xy"],float);calibration_residual_um=float(np.linalg.norm((direct_holdout_xy-centerxy))*1000.)
ix0=int(np.rint((centerxy[0]+36.864)/.009-.5));iy0=int(np.rint((centerxy[1]+36.864)/.009-.5));half=PATCH//2
ix=np.arange(ix0-half,ix0+half+1);iy=np.arange(iy0-half,iy0+half+1);active_mask=((iy[:,None]>=0)&(iy[:,None]<8192)&(ix[None,:]>=0)&(ix[None,:]<8192));px=-36.864+(ix+.5)*.009;py=-36.864+(iy+.5)*.009
# Gauss-Legendre subpixel area integral; weights average over each 9 um square.
gn,gw=np.polynomial.legendre.leggauss(NSUB);gw=gw/2;subx=gn*.0045;suby=gn*.0045
XX,YY=np.meshgrid(px,py);pixel_xy=np.column_stack((XX.ravel(),YY.ravel()));Qlocal=np.concatenate([np.column_stack((pixel_xy[:,0,None]+subx[a],pixel_xy[:,1,None]+suby[b])) for a in range(NSUB) for b in range(NSUB)],axis=0);Q=det["P"]+(np.column_stack((Qlocal,np.zeros(len(Qlocal))))@det["R"].T);NP=len(pixel_xy)
cx,cy,kx,ky=w.g.curvatures(cam)
PREV_PATCH=2001
PREV=RES/"v57_gpu_migration_v1"/"same_anchor_fullcore_roi_closure_v9"/f"f{FIBER}_{LAM:g}nm_m{ORDER}_nr{NR}_np{NPHI}_p{PREV_PATCH}_s{NSUB}_{BACKEND}"
if PATCH<=PREV_PATCH or not PREV.is_dir(): raise RuntimeError("NESTED_REUSE_PREVIOUS_P2001_REQUIRED")
prev_cp=json.loads((PREV/"checkpoint.json").read_text(encoding="utf-8")); prev_meta=prev_cp.get("metadata",{})
if sha(PREV/"checkpoint.json")!="01AF6FD49031BF675E09BBFF2B0F3A4C9519863FBD1971C3F33CD05BBA9331A6": raise RuntimeError("PREVIOUS_P2001_CHECKPOINT_SHA_MISMATCH")
if prev_cp.get("completed_nodes")!=list(range(1,len(src)+1)) or prev_meta.get("input_sha256",{}).get("runner")!="00A38AF861E6D07FE6BD2E2A4C8B6A4E8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB":
 raise RuntimeError("PREVIOUS_P2001_CHECKPOINT_IDENTITY_OR_COMPLETENESS_FAILURE")
prev_inputs=prev_meta.get("input_sha256",{})
if prev_meta.get("operator_manifest_sha256")!="4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4" or prev_meta.get("fiber")!=FIBER or prev_meta.get("wavelength_nm")!=LAM or prev_meta.get("order")!=ORDER or prev_meta.get("propagation_pupil_grid")!=[NR,NPHI] or prev_meta.get("fit_pupil_grid")!=[FIT_NR,FIT_NPHI] or prev_meta.get("subpixel_gauss_order")!=NSUB or prev_meta.get("pixel_pitch_um")!=PIX or prev_meta.get("pixel_center_indices")!={"ix0":ix0,"iy0":iy0} or prev_meta.get("independent_calibration_wavelengths_nm")!=cal_lams.tolist() or prev_meta.get("calibration_centerline_xy_mm")!=cal_xy.tolist() or prev_inputs.get("source_node_table")!=sha(TAB) or prev_inputs.get("wavefront_model")!=sha(CODE/"wavefront_huygens_pilot.py") or prev_inputs.get("v57_zmx")!=sha(ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"):
 raise RuntimeError("PREVIOUS_P2001_MODEL_OR_CENTER_MISMATCH")
prev_records={int(x["node"]):x for x in prev_cp.get("node_results",[])}
if set(prev_records)!=set(range(1,len(src)+1)): raise RuntimeError("PREVIOUS_P2001_NODE_RECORD_SET_MISMATCH")
prev_maps={}
for n,rec in prev_records.items():
 f=PREV/f"node_{n:02d}.npz"
 if not f.is_file() or sha(f)!=rec.get("node_npz_sha256"): raise RuntimeError(f"PREVIOUS_P2001_NODE_HASH_MISMATCH_{n}")
 with np.load(f) as z:
  pm=z["pixel_map"].copy()
 if pm.shape!=(PREV_PATCH,PREV_PATCH): raise RuntimeError(f"PREVIOUS_P2001_NODE_SHAPE_MISMATCH_{n}")
 prev_maps[n]=pm

def fit_node(origin):
 pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup["points"]);loc=np.asarray(pup["local"]);wt=np.asarray(pup["weights"]);dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=dirs[:,:2]/NA
 if len(uv)!=len(P):raise RuntimeError("fit ray alignment failure")
 qch=w.chief_detector(origin,LAM/1000.,ORDER);q0=det["P"]+np.r_[qch["xy"],0.]@det["R"].T;rr=np.linalg.norm(q0[None,:]-P,axis=1);W=np.asarray(pup["opls"])+rr;W-=np.average(W,weights=wt);keep=np.arange(len(W))%5!=0;hold=~keep;terms=terms_upto(DEG);A=design(uv[:,0],uv[:,1],terms);cxymat=np.linalg.lstsq(A[keep],loc[keep,:2],rcond=None)[0];coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];xyerr=(A[hold]@cxymat-loc[hold,:2])*1000.;werr=(A[hold]@coefw-W[hold])*1e6
 return qch,terms,cxymat,coefw,{"n_fit_rays":len(P),"degree":DEG,"map_holdout_p95_um":float(np.quantile(np.linalg.norm(xyerr,axis=1),.95)),"map_holdout_max_um":float(np.max(np.linalg.norm(xyerr,axis=1))),"opd_holdout_p95_nm":float(np.quantile(np.abs(werr),.95)),"opd_holdout_max_nm":float(np.max(np.abs(werr)))}
ring_mask=np.ones(NP,dtype=bool)
ring_offset=(PATCH-PREV_PATCH)//2
ring_mask.reshape(len(iy),len(ix))[ring_offset:ring_offset+PREV_PATCH,ring_offset:ring_offset+PREV_PATCH]=False
Qring=Q.reshape(NSUB*NSUB,NP,3)[:,ring_mask,:].reshape(-1,3)
NRING=int(np.count_nonzero(ring_mask))
def propagate(origin,qch,terms,cxymat,coefw,Q_use=None,n_pixels=None):
 gx0,gw0=np.polynomial.legendre.leggauss(NR);r=(gx0+1)*.5;wr=gw0*.5;phi=(np.arange(NPHI)+.5)*(2*np.pi/NPHI);U=(r[:,None]*np.cos(phi)[None,:]).ravel();V=(r[:,None]*np.sin(phi)[None,:]).ravel();A=design(U,V,terms);XY=A@cxymat;X,Y=XY.T;W=A@coefw
 dxu=np.zeros(len(U));dxv=np.zeros(len(U));dyu=np.zeros(len(U));dyv=np.zeros(len(U))
 for cc,(i,j) in zip(cxymat,terms):
  if i:dxu+=cc[0]*i*U**(i-1)*V**j;dyu+=cc[1]*i*U**(i-1)*V**j
  if j:dxv+=cc[0]*j*U**i*V**(j-1);dyv+=cc[1]*j*U**i*V**(j-1)
 sag,gxv,gyv=saggrad(X,Y);J=np.abs(dxu*dyv-dxv*dyu)*np.sqrt(1+gxv*gxv+gyv*gyv);Rcam=np.asarray(cam["R"]);Pq=np.asarray(cam["P"])+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];q0=det["P"]+np.r_[qch["xy"],0.]@det["R"].T;rref=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum("ij,ij->i",((q0[None,:]-Pq)/rref[:,None]),N));tr=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER);p0=tr["hits"][-1]["p"];d0=np.asarray(tr["direction"]);z=float((q0-p0)@d0);cosplane=np.abs(N@d0);rw=np.repeat(r*wr,NPHI)*(2*np.pi/NPHI);amp=np.sqrt(np.maximum(J,0))*rw*(cos0/np.maximum(cosplane,1e-12))*(z/rref);phasebase=W-rref;k=2*np.pi/(LAM*1e-6);out=np.empty(len(Q),float)
 if BACKEND=="gpu":
  out=gpu_backend.propagate_gpu(Q if Q_use is None else Q_use,Pq,N,amp,phasebase,LAM*1e-6,tile_q=256)
 else:
  out=gpu_backend.propagate_cpu(Q if Q_use is None else Q_use,Pq,N,amp,phasebase,LAM*1e-6,tile_q=16)
 n_pixels=NP if n_pixels is None else int(n_pixels);raw=out.reshape(NSUB,NSUB,n_pixels);weights=gw[:,None]*gw[None,:];pix=np.einsum("ab,abn->n",weights,raw);return pix.reshape(len(iy),len(ix)) if Q_use is None else pix
# Fixed candidate operator: integrate every valid pixel in fixed square patch, sum cross-dispersion rows; pixels are binned on calibrated local dispersion projection. This is an engineering candidate, not a taskbook-prescribed window.
proj=((pixel_xy-centerxy[None,:])@dhat)*1000.;bin_um=9.;edges=np.arange(proj.min()-bin_um/2,proj.max()+bin_um*1.5,bin_um);profile_x=(edges[:-1]+edges[1:])/2
meta={"identity":"v57 parameterized full-core ROI closure; virtual plane map includes extrapolated pixels outside active detector for loss accounting","fiber":FIBER,"wavelength_nm":LAM,"order":ORDER,"core_nodes_source":"v60 source_node_table.json original 37 equal-area nodes","core_nodes_total":len(src),"physical_fiber_center_mm":orgc.tolist(),"detector_active_shape":[8192,8192],"pixel_pitch_um":PIX,"pixel_area_um2":PIX*PIX,"pixel_center_indices":{"ix0":ix0,"iy0":iy0},"fixed_roi_pixel_shape":[len(iy),len(ix)],"requested_roi_pixel_shape":[PATCH,PATCH],"virtual_roi_pixel_shape":[len(iy),len(ix)],"active_roi_pixel_shape":[int(np.count_nonzero(active_mask.any(axis=1))),int(np.count_nonzero(active_mask.any(axis=0)))],"active_pixel_count":int(active_mask.sum()),"off_detector_pixel_count":int(active_mask.size-active_mask.sum()),"active_pixel_index_bounds":{"x":[int(ix[active_mask.any(axis=0)][0]),int(ix[active_mask.any(axis=0)][-1])],"y":[int(iy[active_mask.any(axis=1)][0]),int(iy[active_mask.any(axis=1)][-1])]},"subpixel_gauss_order":NSUB,"backend":BACKEND,"operator_manifest_sha256":"4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4","selected_node_only":NODE_ONLY,"gpu_query_tile_max":256 if BACKEND=="gpu" else None,"gpu_pupil_tile":8192 if BACKEND=="gpu" else None,"gpu_max_query_pupil_pairs":524288 if BACKEND=="gpu" else None,"dispersion_vector_local":dhat.tolist(),"dispersion_um_per_nm":DISP,"independent_calibration_wavelengths_nm":cal_lams.tolist(),"calibration_wavelength_step_nm":0.125,"target_wavelength_excluded_from_fit":True,"calibration_center_holdout_residual_um":calibration_residual_um,"coarse_detector_center_local_mm":centerxy.tolist(),"cross_dispersion_vector_local":[float(-dhat[1]),float(dhat[0])],"calibration_centerline_wavelength_nm":cal_lams.tolist(),"calibration_centerline_xy_mm":cal_xy.tolist(),"invalid_calibration_samples":invalid_cal,"fixed_operator":"area-average intensity in each 9um pixel with tensor Gauss-Legendre, multiply by physical pixel area for pixel power; sum pixel powers by fixed 9um projected-dispersion bins over fixed square ROI; no per-node recentering; finite ROI truncation reported","fit_pupil_grid":[FIT_NR,FIT_NPHI],"propagation_pupil_grid":[NR,NPHI],"pupil_model":"degree-8 OPD and pupil-coordinate fit; 20% ray holdout; smooth Jacobian amplitude","nested_roi_reuse":{"previous_patch":PREV_PATCH,"previous_checkpoint_sha256":sha(PREV/"checkpoint.json"),"previous_node_hashes_verified":len(prev_maps),"computed_new_ring_pixels_per_node":NRING,"reused_previous_pixels_per_node":PREV_PATCH*PREV_PATCH},"known_limits":["single fiber/order/wavelength anchor, not combined order extraction","fixed ROI is local 2D crop, not full 卤450um strip; report truncation and no PASS","scalar direct RS, unknown coatings/polarization, BODIES={} physical blockers absent","pupil/source quadrature convergence not yet established; preserve each stage"]}
meta["input_sha256"]={"source_node_table":sha(TAB),"runner":sha(__file__),"wavefront_model":sha(CODE/"wavefront_huygens_pilot.py"),"v57_zmx":sha(ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx")}
cp=OUT/"checkpoint.json";start=time.time();records={}
def checkpoint_records():
 return [{k:v for k,v in records[n].items() if k not in ("pixel_map","profile")} for n in sorted(records)]
if cp.exists():
 old=json.loads(cp.read_text(encoding="utf-8"))
 old_inputs=old.get("metadata",{}).get("input_sha256",{});new_inputs=meta["input_sha256"];prior_runner="00A38AF861E6D07FE6BD2E2A4C8B6A4E8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB";compatible=(old_inputs==new_inputs)
 if not compatible and old_inputs.get("runner")==prior_runner:
  compatible={k:v for k,v in old_inputs.items() if k!="runner"}=={k:v for k,v in new_inputs.items() if k!="runner"}
 meta["resume_compatibility"]={"accepted_prior_runner_sha256":prior_runner,"difference":"ROI outer-ring continuation from verified p1601 parent; propagation and pixel integration formulas unchanged"}
 if compatible:
  for prior_rec in old.get("node_results",[]):
   n=int(prior_rec["node"]);npz=OUT/f"node_{n:02d}.npz"
   if not npz.exists() or sha(npz)!=prior_rec.get("node_npz_sha256"):raise RuntimeError(f"checkpoint/NPZ mismatch for node {n}")
   with np.load(npz) as z:records[n]={**prior_rec,"pixel_map":z["pixel_map"].copy(),"profile":z["profile"].copy()}
for s in src:
 node=int(s["node"])
 if NODE_ONLY is not None and node != NODE_ONLY: continue
 if node in records:continue
 origin=np.array([s["field_x_mm"],s["field_y_mm"],0.]);qch,terms,cxy,cw,fd=fit_node(origin);pix=np.zeros((len(iy),len(ix)),float);prev0=prev_maps[node];pix[ring_offset:ring_offset+PREV_PATCH,ring_offset:ring_offset+PREV_PATCH]=prev0;ring_values=propagate(origin,qch,terms,cxy,cw,Q_use=Qring,n_pixels=NRING);pix.ravel()[ring_mask]=ring_values;vec=pix.ravel();profile=np.histogram(proj,bins=edges,weights=(vec*active_mask.ravel())*PIX*PIX)[0];active_pix=np.where(active_mask,pix,0.);virtual_total=float(pix.sum()*PIX*PIX);active_power=float(active_pix.sum()*PIX*PIX);off_power=float(max(0.,virtual_total-active_power));rec={"node":node,"source_xy_mm":origin.tolist(),"area_weight":float(s["area_weight"]),"fit_diagnostics":fd,"pixel_map_shape":list(pix.shape),"pixel_map":pix,"profile":profile,"active_pixel_count":int(active_mask.sum()),"off_detector_pixel_count":int(active_mask.size-active_mask.sum()),"active_detector_power":active_power,"off_detector_power":off_power,"virtual_roi_power":virtual_total,"off_detector_fraction_in_virtual_roi":off_power/max(virtual_total,1e-300),"fwhm_projection_um":crossings(profile_x,profile),"roi_edge_fraction":float((active_pix[0].sum()+active_pix[-1].sum()+active_pix[1:-1,0].sum()+active_pix[1:-1,-1].sum())/max(active_pix.sum(),1e-300)),"virtual_roi_edge_fraction":float((pix[0].sum()+pix[-1].sum()+pix[1:-1,0].sum()+pix[1:-1,-1].sum())/max(pix.sum(),1e-300)),"elapsed_s":time.time()-start};rec["node_npz_sha256"]=None;npz=OUT/f"node_{node:02d}.npz";np.savez_compressed(npz,pixel_map=pix,profile=profile,profile_x_um=profile_x,active_mask=active_mask,active_pixel_power=np.array(active_power),off_detector_power=np.array(off_power),area_weight=np.array(s["area_weight"]),pixel_x_index=ix,pixel_y_index=iy);rec["node_npz_sha256"]=sha(npz);records[node]=rec;cp.write_text(json.dumps({"metadata":meta,"completed_nodes":sorted(records),"node_results":checkpoint_records()},ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");print(json.dumps({"node":node,"completed":len(records),"total":len(src),"fwhm_projection_um":rec["fwhm_projection_um"]["fwhm_um"],"opd_holdout_p95_nm":fd["opd_holdout_p95_nm"],"elapsed_s":round(time.time()-start,1)},ensure_ascii=False),flush=True)
weights=np.array([records[k]["area_weight"] for k in sorted(records)]);weights=weights/weights.sum();sumvirtual=np.sum(np.array([records[k]["pixel_map"] for k in sorted(records)])*weights[:,None,None],axis=0);sumimg=np.where(active_mask,sumvirtual,0.);sumoff=np.where(active_mask,0.,sumvirtual);sumprof=np.histogram(proj,bins=edges,weights=sumimg.ravel()*PIX*PIX)[0];vmap=OUT/"weighted_fullcore_virtual_roi.npz";np.savez_compressed(vmap,pixel_map=sumvirtual,active_mask=active_mask,pixel_x_index=ix,pixel_y_index=iy);vmap_sha=sha(vmap);totvirtual=float(sumvirtual.sum()*PIX*PIX);totactive=float(sumimg.sum()*PIX*PIX);totoff=float(sumoff.sum()*PIX*PIX);summary={"metadata":meta,"completed_nodes":sorted(records),"n_completed":len(records),"total_nodes":len(src),"weighted_fullcore_pixel_map":sumimg.tolist(),"weighted_virtual_map_npz":vmap.name,"weighted_virtual_map_sha256":vmap_sha,"weighted_extracted_profile":sumprof.tolist(),"profile_x_um":profile_x.tolist(),"weighted_fwhm_projection_um":crossings(profile_x,sumprof),"weighted_roi_edge_fraction":float((sumimg[0].sum()+sumimg[-1].sum()+sumimg[1:-1,0].sum()+sumimg[1:-1,-1].sum())/max(sumimg.sum(),1e-300)),"weighted_virtual_roi_edge_fraction":float((sumvirtual[0].sum()+sumvirtual[-1].sum()+sumvirtual[1:-1,0].sum()+sumvirtual[1:-1,-1].sum())/max(sumvirtual.sum(),1e-300)),"weighted_active_detector_power":totactive,"weighted_off_detector_power":totoff,"weighted_virtual_roi_power":totvirtual,"weighted_off_detector_fraction_in_virtual_roi":totoff/max(totvirtual,1e-300),"status":"FULLCORE_PIXEL_INTEGRATED_EDGE_DIAGNOSTIC_NOT_ACCEPTANCE" if len(records)==len(src) else "PARTIAL_CORE_CHECKPOINT","not_acceptance":True};op=OUT/"result.json";op.write_text(json.dumps(summary,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");print(json.dumps({"result":str(op),"sha256":sha(op),"n_nodes":len(records),"fwhm_um":summary["weighted_fwhm_projection_um"]["fwhm_um"],"elapsed_s":round(time.time()-start,1)},ensure_ascii=False),flush=True)
