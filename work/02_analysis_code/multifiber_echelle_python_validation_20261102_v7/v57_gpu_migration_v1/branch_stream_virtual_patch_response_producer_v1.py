from __future__ import annotations
from pathlib import Path
import importlib.util,json,hashlib,time,sys,math,os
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
OUT_ENV=os.environ.get("V57_STREAM_OUT_DIR")
if not OUT_ENV: raise SystemExit("V57_STREAM_OUT_DIR is required; isolated output path must be explicit")
OUT=Path(OUT_ENV).resolve();OUT.mkdir(parents=True,exist_ok=True)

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
operator_context_path=os.environ.get("V57_OPERATOR_CONTEXT_JSON")
operator_context=None
if operator_context_path:
 operator_context=json.loads(Path(operator_context_path).read_text(encoding="utf-8"))
 if (int(operator_context["fiber"]),int(operator_context["order"]),float(operator_context["wavelength_nm"]))!=(FIBER,ORDER,LAM): raise RuntimeError("OPERATOR_CONTEXT_IDENTITY_MISMATCH")
 if "operator_manifest_sha256" not in operator_context or operator_context.get("centerline_status") not in ("branch_pchip_calibration","pilot_response_metadata"):
  raise RuntimeError("OPERATOR_CONTEXT_NOT_BOUND_OR_STATUS_INVALID")
 if operator_context.get("centerline_status")=="branch_pchip_calibration" and "branch_dispersion_map" not in operator_context:
  raise RuntimeError("FROZEN_BRANCH_PCHIP_DISPERSION_MAP_REQUIRED")
 centerxy=np.asarray(operator_context["centerxy_mm"],float)
 dispvec=np.asarray(operator_context["dispersion_vector_local"],float)
 DISP=float(operator_context["dispersion_um_per_nm"])
 if centerxy.shape!=(2,) or dispvec.shape!=(2,) or not np.isfinite(DISP) or DISP<=0: raise RuntimeError("INVALID_OPERATOR_CONTEXT_GEOMETRY")
 dhat=dispvec/np.linalg.norm(dispvec)
 calibration_residual_um=operator_context.get("centerline_holdout_residual_um")

ix0=int(np.rint((centerxy[0]+36.864)/.009-.5));iy0=int(np.rint((centerxy[1]+36.864)/.009-.5));half=PATCH//2
ix=np.arange(ix0-half,ix0+half+1);iy=np.arange(iy0-half,iy0+half+1);active_x=(ix>=0)&(ix<8192);active_y=(iy>=0)&(iy<8192);active_mask=active_y[:,None]&active_x[None,:];px=-36.864+(ix+.5)*.009;py=-36.864+(iy+.5)*.009
# Gauss-Legendre subpixel area integral; weights average over each 9 um square.
gn,gw=np.polynomial.legendre.leggauss(NSUB);gw=gw/2;subx=gn*.0045;suby=gn*.0045
XX,YY=np.meshgrid(px,py);pixel_xy=np.column_stack((XX.ravel(),YY.ravel()));Qlocal=np.concatenate([np.column_stack((pixel_xy[:,0,None]+subx[a],pixel_xy[:,1,None]+suby[b])) for a in range(NSUB) for b in range(NSUB)],axis=0);Q=det["P"]+(np.column_stack((Qlocal,np.zeros(len(Qlocal))))@det["R"].T);NP=len(pixel_xy)
cx,cy,kx,ky=w.g.curvatures(cam)
def fit_node(origin):
 pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup["points"]);loc=np.asarray(pup["local"]);wt=np.asarray(pup["weights"]);dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=dirs[:,:2]/NA
 if len(uv)!=len(P):raise RuntimeError("fit ray alignment failure")
 qch=w.chief_detector(origin,LAM/1000.,ORDER);q0=det["P"]+np.r_[qch["xy"],0.]@det["R"].T;rr=np.linalg.norm(q0[None,:]-P,axis=1);W=np.asarray(pup["opls"])+rr;W-=np.average(W,weights=wt);keep=np.arange(len(W))%5!=0;hold=~keep;terms=terms_upto(DEG);A=design(uv[:,0],uv[:,1],terms);cxymat=np.linalg.lstsq(A[keep],loc[keep,:2],rcond=None)[0];coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];xyerr=(A[hold]@cxymat-loc[hold,:2])*1000.;werr=(A[hold]@coefw-W[hold])*1e6
 return qch,terms,cxymat,coefw,{"n_fit_rays":len(P),"degree":DEG,"map_holdout_p95_um":float(np.quantile(np.linalg.norm(xyerr,axis=1),.95)),"map_holdout_max_um":float(np.max(np.linalg.norm(xyerr,axis=1))),"opd_holdout_p95_nm":float(np.quantile(np.abs(werr),.95)),"opd_holdout_max_nm":float(np.max(np.abs(werr)))}
def propagate(origin,qch,terms,cxymat,coefw):
 gx0,gw0=np.polynomial.legendre.leggauss(NR);r=(gx0+1)*.5;wr=gw0*.5;phi=(np.arange(NPHI)+.5)*(2*np.pi/NPHI);U=(r[:,None]*np.cos(phi)[None,:]).ravel();V=(r[:,None]*np.sin(phi)[None,:]).ravel();A=design(U,V,terms);XY=A@cxymat;X,Y=XY.T;W=A@coefw
 dxu=np.zeros(len(U));dxv=np.zeros(len(U));dyu=np.zeros(len(U));dyv=np.zeros(len(U))
 for cc,(i,j) in zip(cxymat,terms):
  if i:dxu+=cc[0]*i*U**(i-1)*V**j;dyu+=cc[1]*i*U**(i-1)*V**j
  if j:dxv+=cc[0]*j*U**i*V**(j-1);dyv+=cc[1]*j*U**i*V**(j-1)
 sag,gxv,gyv=saggrad(X,Y);J=np.abs(dxu*dyv-dxv*dyu)*np.sqrt(1+gxv*gxv+gyv*gyv);Rcam=np.asarray(cam["R"]);Pq=np.asarray(cam["P"])+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];q0=det["P"]+np.r_[qch["xy"],0.]@det["R"].T;rref=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum("ij,ij->i",((q0[None,:]-Pq)/rref[:,None]),N));tr=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER);p0=tr["hits"][-1]["p"];d0=np.asarray(tr["direction"]);z=float((q0-p0)@d0);cosplane=np.abs(N@d0);rw=np.repeat(r*wr,NPHI)*(2*np.pi/NPHI);amp=np.sqrt(np.maximum(J,0))*rw*(cos0/np.maximum(cosplane,1e-12))*(z/rref);phasebase=W-rref;k=2*np.pi/(LAM*1e-6);out=np.empty(len(Q),float)
 if BACKEND=="gpu":
  out=gpu_backend.propagate_gpu(Q,Pq,N,amp,phasebase,LAM*1e-6,tile_q=256)
 else:
  out=gpu_backend.propagate_cpu(Q,Pq,N,amp,phasebase,LAM*1e-6,tile_q=16)
 raw=out.reshape(NSUB,NSUB,NP);weights=gw[:,None]*gw[None,:];pix=np.einsum("ab,abn->n",weights,raw).reshape(len(iy),len(ix));return pix
# Fixed candidate operator: integrate every valid pixel in fixed square patch, sum cross-dispersion rows; pixels are binned on calibrated local dispersion projection. This is an engineering candidate, not a taskbook-prescribed window.
proj=((pixel_xy-centerxy[None,:])@dhat)*1000.;bin_um=9.;edges=np.arange(proj.min()-bin_um/2,proj.max()+bin_um*1.5,bin_um);x=(edges[:-1]+edges[1:])/2
meta={"identity":"v57 parameterized same-anchor CPU/GPU closure; pixel-integrated full-core map; candidate projection profile","fiber":FIBER,"wavelength_nm":LAM,"order":ORDER,"core_nodes_source":"v60 source_node_table.json original 37 equal-area nodes","core_nodes_total":len(src),"physical_fiber_center_mm":orgc.tolist(),"detector_active_shape":[8192,8192],"pixel_pitch_um":PIX,"pixel_area_um2":PIX*PIX,"pixel_center_indices":{"ix0":ix0,"iy0":iy0},"fixed_roi_pixel_shape":[len(iy),len(ix)],"requested_roi_pixel_shape":[PATCH,PATCH],"virtual_patch_mode":True,"virtual_patch_pixel_shape":[len(iy),len(ix)],"active_patch_pixel_shape":[int(active_y.sum()),int(active_x.sum())],"active_patch_pixel_count":int(active_mask.sum()),"virtual_patch_pixel_count":int(active_mask.size),"global_pixel_x_indices":ix.tolist(),"global_pixel_y_indices":iy.tolist(),"subpixel_gauss_order":NSUB,"backend":BACKEND,"operator_manifest_sha256":"4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4","selected_node_only":NODE_ONLY,"gpu_query_tile_max":256 if BACKEND=="gpu" else None,"gpu_pupil_tile":8192 if BACKEND=="gpu" else None,"gpu_max_query_pupil_pairs":524288 if BACKEND=="gpu" else None,"dispersion_vector_local":dhat.tolist(),"dispersion_um_per_nm":DISP,"independent_calibration_wavelengths_nm":cal_lams.tolist(),"calibration_wavelength_step_nm":0.125,"target_wavelength_excluded_from_fit":True,"calibration_center_holdout_residual_um":calibration_residual_um,"centerline_status":operator_context.get("centerline_status","local_response_pchip_pilot") if operator_context else "local_response_pchip_pilot","operator_context_sha256":sha(operator_context_path) if operator_context_path else None,"fixed_operator":"area-average intensity in each 9um pixel with tensor Gauss-Legendre, multiply by physical pixel area for pixel power; sum pixel powers by fixed 9um projected-dispersion bins over fixed square ROI; no per-node recentering; finite ROI truncation reported","fit_pupil_grid":[FIT_NR,FIT_NPHI],"propagation_pupil_grid":[NR,NPHI],"pupil_model":"degree-8 OPD and pupil-coordinate fit; 20% ray holdout; smooth Jacobian amplitude","known_limits":["single fiber/order/wavelength anchor, not combined order extraction","fixed ROI is local 2D crop, not full 卤450um strip; report truncation and no PASS","scalar direct RS, unknown coatings/polarization, BODIES={} physical blockers absent","pupil/source quadrature convergence not yet established; preserve each stage"]}
meta["input_sha256"]={"source_node_table":sha(TAB),"runner":sha(__file__),"wavefront_model":sha(CODE/"wavefront_huygens_pilot.py"),"v57_zmx":sha(ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx")}

# Versioned bounded-memory response producer: hold only the running noncoherent map
# plus one node map in RAM. No per-node 2D NPZ and no full-map JSON are written.
consumer_path=CODE/"v57_gpu_migration_v1"/"branch_stream_fixed_extraction_v1.py"
consumer_spec=importlib.util.spec_from_file_location("branch_stream_consumer",consumer_path)
consumer=importlib.util.module_from_spec(consumer_spec);consumer_spec.loader.exec_module(consumer)
meta["input_sha256"]["stream_consumer"]=sha(consumer_path)
meta["input_sha256"]["direct_rs_backend"]=sha(CODE/"v57_direct_rs_backend_v1.py")
run_id={"fiber":FIBER,"order":ORDER,"wavelength_nm":LAM,"role":os.environ.get("V57_RESPONSE_ROLE","nominal_calibration"),"handoff_id":operator_context.get("handoff_id") if operator_context else None,"NR":NR,"NPHI":NPHI,"patch":PATCH,"nsub":NSUB,"backend":BACKEND,"fixed_width_um":os.environ.get("V57_FIXED_WIDTH_UM"),"keep_response_map":os.environ.get("V57_KEEP_RESPONSE_MAP","0")=="1","virtual_patch_mode":True,"operator_context_sha256":meta["operator_context_sha256"],"input_sha256":meta["input_sha256"]}
run_sha=consumer.canonical_sha(run_id)
response_json=OUT/"response.json";profile_npz=OUT/"profile.npz";accum_path=OUT/"virtual_response_accumulator.npz";cp=OUT/"checkpoint.json"
if response_json.exists() and profile_npz.exists() and cp.exists():
 prior=json.loads(response_json.read_text(encoding="utf-8")); prior_cp=json.loads(cp.read_text(encoding="utf-8"))
 if prior.get("run_sha256")==run_sha and prior.get("profile_npz_sha256")==sha(profile_npz) and (not run_id["keep_response_map"] or (prior.get("response_map_scratch_sha256")==sha(OUT/"response_map_scratch.npz") and prior_cp.get("response_map_scratch_sha256")==sha(OUT/"response_map_scratch.npz"))) and prior_cp.get("run_sha256")==run_sha and prior_cp.get("status")=="COMPLETE_COMPACT_RESPONSE" and prior_cp.get("response_sha256")==sha(response_json) and prior_cp.get("profile_npz_sha256")==sha(profile_npz):
  print(json.dumps({"status":"ALREADY_COMPLETE_HASH_VERIFIED","response":str(response_json),"response_sha256":sha(response_json)},ensure_ascii=False),flush=True);raise SystemExit(0)
 raise SystemExit("OUTPUT_ID_COLLISION_OR_HASH_MISMATCH; preserve existing result")
start=time.time();completed=[];node_hashes=[];weight_sum=0.;weighted_map=None
if cp.exists():
 checkpoint=json.loads(cp.read_text(encoding="utf-8"))
 if checkpoint.get("run_sha256")!=run_sha or not accum_path.exists() or checkpoint.get("accumulator_sha256")!=sha(accum_path): raise SystemExit("CHECKPOINT_BINDING_MISMATCH; no overwrite/recompute")
 with np.load(accum_path,allow_pickle=False) as z:
  weighted_map=np.asarray(z["weighted_map"],dtype=np.float64)
  weight_sum=float(z["weight_sum"])
  completed=json.loads(str(z["completed_json"].item()))
  node_hashes=json.loads(str(z["node_hashes_json"].item()))
for source_row in src:
 node=int(source_row["node"])
 if NODE_ONLY is not None and node!=NODE_ONLY: continue
 if node in completed: continue
 origin=np.array([source_row["field_x_mm"],source_row["field_y_mm"],0.]);qch,terms,cxy,cw,fd=fit_node(origin);pix=propagate(origin,qch,terms,cxy,cw)
 aw=float(source_row["area_weight"]); canon=np.ascontiguousarray(np.asarray(pix,dtype="<f8")); hh=hashlib.sha256();hh.update(json.dumps({"node":node,"shape":list(canon.shape),"dtype":"<f8","area_weight":aw},sort_keys=True,separators=(",",":")).encode("ascii"));hh.update(canon.tobytes(order="C"))
 active_crop=np.ascontiguousarray(np.asarray(pix,dtype=np.float64)[np.ix_(active_y,active_x)].astype("<f8",copy=False)); crop_hash=hashlib.sha256(); crop_hash.update(json.dumps({"node":node,"shape":list(active_crop.shape),"dtype":"<f8","area_weight":aw},sort_keys=True,separators=(",",":")).encode("ascii")); crop_hash.update(active_crop.tobytes(order="C")); weighted_map=aw*canon if weighted_map is None else weighted_map+aw*canon;weight_sum+=aw;completed.append(node);node_hashes.append({"node":node,"area_weight":aw,"shape":list(canon.shape),"sha256":hh.hexdigest().upper(),"active_crop_shape":list(active_crop.shape),"active_crop_sha256":crop_hash.hexdigest().upper()})
 tmp=accum_path.with_name("virtual_response_accumulator.tmp.npz")
 with tmp.open("wb") as f: np.savez_compressed(f,weighted_map=weighted_map,weight_sum=np.array(weight_sum),completed_json=np.array(json.dumps(sorted(completed))),node_hashes_json=np.array(json.dumps(node_hashes,separators=(",",":"))))
 os.replace(tmp,accum_path)
 checkpoint={"run_sha256":run_sha,"run_id":run_id,"metadata_sha256":meta["input_sha256"],"completed_nodes":sorted(completed),"accumulator_sha256":sha(accum_path),"updated_utc_unix":time.time()}
 cp_tmp=cp.with_name("checkpoint.tmp.json");cp_tmp.write_text(json.dumps(checkpoint,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");os.replace(cp_tmp,cp)
 print(json.dumps({"node":node,"completed":len(completed),"total":len(src),"node_map_sha256":hh.hexdigest().upper(),"accumulator_sha256":checkpoint["accumulator_sha256"],"elapsed_s":round(time.time()-start,1)},ensure_ascii=False),flush=True)
if len(set(completed))!=37 or sorted(completed)!=list(range(1,38)):
 print(json.dumps({"status":"PARTIAL_CHECKPOINT","completed_nodes":sorted(completed),"checkpoint":str(cp)},ensure_ascii=False),flush=True);raise SystemExit(0)
if weighted_map is None or weight_sum<=0: raise RuntimeError("empty noncoherent accumulator")
sumimg=weighted_map/weight_sum
keep_response_map=os.environ.get("V57_KEEP_RESPONSE_MAP","0")=="1"
response_map_path=OUT/"response_map_scratch.npz"
if keep_response_map:
 map_tmp=response_map_path.with_name("response_map_scratch.tmp.npz")
 with map_tmp.open("wb") as f: np.savez_compressed(f,weighted_fullcore_pixel_map=sumimg)
 os.replace(map_tmp,response_map_path)
# The operator context must explicitly supply the center/frame/map. Pilot-only local
# per-response PCHIP is allowed solely for matched CPU closure.
mapmeta=dict(meta);mapmeta["coarse_detector_center_local_mm"]=centerxy.tolist();mapmeta["dispersion_vector_local"]=dhat.tolist();mapmeta["cross_dispersion_vector_local"]=[float(-dhat[1]),float(dhat[0])];mapmeta["dispersion_um_per_nm"]=DISP
rec={"fiber":FIBER,"order":ORDER,"wavelength_nm":LAM,"role":os.environ.get("V57_RESPONSE_ROLE","nominal_calibration"),"handoff_id":operator_context.get("handoff_id") if operator_context else None}
if operator_context and operator_context.get("branch_dispersion_map") is not None: mapmeta["branch_dispersion_map"]=operator_context["branch_dispersion_map"]
item=consumer.reduce_pixel_map(sumimg,mapmeta,rec,result_path=response_json,result_hash="IN_MEMORY_PRODUCER_OUTPUT",node_hashes=sorted(node_hashes,key=lambda x:x["node"]))
fixed_width=float(os.environ.get("V57_FIXED_WIDTH_UM",item["W90_um"]))
prof=consumer.profile_reduce(item,fixed_width)
active_img=sumimg*active_mask
active_item=consumer.reduce_pixel_map(active_img,mapmeta,rec,result_path=response_json,result_hash="IN_MEMORY_ACTIVE_MASKED_MAP",node_hashes=sorted(node_hashes,key=lambda x:x["node"]))
active_item["total"]=float(sumimg.sum())
active_prof=consumer.profile_reduce(active_item,fixed_width)
np.savez_compressed(profile_npz,bins_um=prof["bins_um"],profile_power=prof["profile_power"],active_bins_um=active_prof["bins_um"],active_profile_power=active_prof["profile_power"])
result={"status":"PILOT_ONLY" if mapmeta["centerline_status"]!="branch_pchip_calibration" else "STREAM_RESPONSE_COMPLETE_NOT_FULL_ACCEPTANCE","run_id":run_id,"run_sha256":run_sha,"metadata":mapmeta,"operator_manifest_sha256":meta["operator_manifest_sha256"],"operator_context_sha256":meta["operator_context_sha256"],"node_count":37,"node_hashes":sorted(node_hashes,key=lambda x:x["node"]),"node_hash_set_sha256":consumer.canonical_sha(sorted(node_hashes,key=lambda x:x["node"])),"map_shape":list(sumimg.shape),"virtual_pixel_power":float(sumimg.sum()),"active_pixel_power":float(active_img.sum()),"off_detector_pixel_power":float(sumimg[~active_mask].sum()),"active_power_fraction_of_virtual":float(active_img.sum()/sumimg.sum()),"off_detector_power_fraction_of_virtual":float(sumimg[~active_mask].sum()/sumimg.sum()),"active_off_power_sum_abs_residual":float(abs(float(active_img.sum())+float(sumimg[~active_mask].sum())-float(sumimg.sum()))),"active_pixel_count":int(active_mask.sum()),"virtual_pixel_count":int(active_mask.size),"active_map_W90_um":active_item["W90_um"],"active_map_EE90_at_W90":active_item["EE90"],"virtual_map_W90_um":item["W90_um"],"W90_i_um":item["W90_um"],"EE90_at_W90":item["EE90"],"roi_edge_perimeter_fraction":item["edge_perimeter_fraction"],"fixed_width_um":fixed_width,"virtual_profile_fwhm":prof["fwhm"],"active_profile_fwhm":active_prof["fwhm"],"profile_fwhm":active_prof["fwhm"],"virtual_profile_captured_fraction":prof["captured_fraction"],"profile_captured_fraction":active_prof["captured_fraction"],"profile_npz":str(profile_npz.name),"profile_npz_sha256":sha(profile_npz),"response_map_scratch":response_map_path.name if keep_response_map else None,"response_map_scratch_sha256":sha(response_map_path) if keep_response_map else None,"input_hashes":meta["input_sha256"],"not_acceptance":True,"limits":["virtual patch is not the physical active array; active/off-detector power is split by global pixel index after pixel integration","ROI and pupil/source quadrature convergence are separate gates","branch PCHIP context must be frozen from complete calibration rows before nonpilot use","no order efficiency blend or detector serialization losses included"]}
response_tmp=response_json.with_name("response.tmp.json");response_tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");os.replace(response_tmp,response_json)
cp_final={"run_sha256":run_sha,"run_id":run_id,"status":"COMPLETE_COMPACT_RESPONSE","response_sha256":sha(response_json),"profile_npz_sha256":sha(profile_npz),"response_map_scratch_sha256":sha(response_map_path) if keep_response_map else None,"node_hash_set_sha256":result["node_hash_set_sha256"],"completed_nodes":list(range(1,38)),"metadata_sha256":meta["input_sha256"]}
cp_tmp=cp.with_name("checkpoint.final.tmp.json");cp_tmp.write_text(json.dumps(cp_final,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8");os.replace(cp_tmp,cp)
# Remove only this producer's verified active accumulator after compact outputs are durable.
if response_json.parent.resolve()==OUT.resolve() and accum_path.name=="virtual_response_accumulator.npz" and cp_final["status"]=="COMPLETE_COMPACT_RESPONSE" and cp_final["response_sha256"]==sha(response_json): accum_path.unlink(missing_ok=True)
print(json.dumps({"status":result["status"],"response":str(response_json),"response_sha256":sha(response_json),"profile_sha256":sha(profile_npz),"W90_um":item["W90_um"],"fwhm_nm":prof["fwhm"].get("fwhm_nm"),"elapsed_s":round(time.time()-start,1)},ensure_ascii=False),flush=True)
