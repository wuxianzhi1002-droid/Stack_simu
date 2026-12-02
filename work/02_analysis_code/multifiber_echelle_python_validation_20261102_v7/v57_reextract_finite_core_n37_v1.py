from pathlib import Path
import json,hashlib,importlib.util
import numpy as np
ROOT=Path.cwd();CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
IN=RES/"corepsf_masked_quadrature_v1/f5_365.5_m61_N37_p64x64_s0.5_w101"
OUT=RES/"v57_reextract_saved_raw_fwhm_v8";OUT.mkdir(parents=True,exist_ok=True)
sp=importlib.util.spec_from_file_location("fft",CODE/"v57_pupil_fft_fullwindow.py");fft=importlib.util.module_from_spec(sp);sp.loader.exec_module(fft);w=fft.w
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def extract(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);o=np.argsort(x);x=x[o];y=y[o]
 if np.any(np.diff(x)<=0):raise ValueError("nonunique profile coordinates")
 p=int(np.argmax(y));h=float(y[p]/2);L=next((i for i in range(p-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(p,len(y)-1) if y[i]>=h>y[i+1]),None)
 xl=None if L is None else float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=None if R is None else float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]));fw=None if xl is None or xr is None else xr-xl
 return {"peak_bin_um":float(x[p]),"left_um":xl,"right_um":xr,"fwhm_um":fw,"fwhm_nm":None if fw is None else fw/5442.738953080701,"censored":xl is None or xr is None}
d=json.loads((IN/"result.json").read_text(encoding="utf-8"));z=np.load(IN/"result.npz");maps=z["source_pixel_maps_active"].astype(float);acc=z["pixel_map_active"].astype(float);assert maps.shape[0]==37 and np.max(np.abs(maps.sum(axis=0)-acc))<1e-7
idx=json.loads((ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json").read_text(encoding="utf-8"))["nodes"];nodes=[a for a in idx if int(a["fiber"])==5];bx=float(np.median([a["field_x_mm"]-a["offset_x_mm"] for a in nodes]));by=float(np.median([a["field_y_mm"]-a["offset_y_mm"] for a in nodes]));org=np.array([bx,by,0.]);lam=365.5;order=61;ctr=w.chief_detector(org,lam/1000,order)["xy"]*1000;lo=w.chief_detector(org,(lam-.005)/1000,order)["xy"]*1000;hi=w.chief_detector(org,(lam+.005)/1000,order)["xy"]*1000;dh=(hi-lo)/np.linalg.norm(hi-lo)
xidx=z["pixel_x_index"];yidx=z["pixel_y_index"];px=-w.DET_HALF*1000+(xidx+.5)*9;py=-w.DET_HALF*1000+(yidx+.5)*9;PX,PY=np.meshgrid(px,py);bins=np.floor(((PX-ctr[0])*dh[0]+(PY-ctr[1])*dh[1])/9+.5).astype(int)
rows=[]
for n in (9,15,21,31,41,51,61,81,101):
 h=n//2;sl=slice(50-h,51+h);b=bins[sl,sl];ids=np.arange(b.min(),b.max()+1);node_profiles=[]
 for j,img in enumerate(maps):
  prof=np.asarray([img[sl,sl][b==k].sum() for k in ids]);node_profiles.append(prof)
 summed=np.sum(node_profiles,axis=0);old=next(x for x in d["windows"] if x["window_px"]==n);rows.append({"window_px":n,"old_reported_fwhm_nm":old["fwhm_nm"],"corrected_combined":extract(ids*9,summed),"profile_bins_um":(ids*9).tolist(),"combined_profile_power":summed.tolist(),"node_metrics":[extract(ids*9,q) for q in node_profiles],"absolute_capture_power":float(maps[:,sl,sl].sum()),"edge_fraction_unrecomputed":old["edge_fraction"]})
out={"identity":"postprocess of saved raw per-source pixel maps; 37 nodes incoherently area-weighted then summed; corrected half-height crossings","inputs":{"result":str(IN.relative_to(ROOT)),"result_json_sha256":sha(IN/"result.json"),"result_npz_sha256":sha(IN/"result.npz"),"source_nodes":37,"source_map_sum_max_abs_error":float(np.max(np.abs(maps.sum(axis=0)-acc)))},"pupil_grid":d["pupil_grid"],"subpixel_um":d["subpixel_um"],"fixed_profile_axis":"same physical fiber-center and local dispersion axis as saved v1 extraction; 9um bins; no background subtraction","formula":"left xL=x[i]+(H-y[i])*dx/(y[i+1]-y[i]); right xR=x[j]+(y[j]-H)*dx/(y[j]-y[j+1]); width=xR-xL","windows":rows,"limits":["64x64 pupil is not diffraction-converged","local 101x101 pixel map only; clipping/wing capture not converged for extraction","single wavelength/order; no full band or fixed cross-strip integral","not PASS/FAIL"]}
op=OUT/"finite_core_n37_reextraction.json";op.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
manifest={"runner":str(Path(__file__).relative_to(ROOT)),"runner_sha256":sha(__file__),"input_result_sha256":out["inputs"]["result_json_sha256"],"input_npz_sha256":out["inputs"]["result_npz_sha256"],"output_sha256":sha(op),"runtime":"existing Python/NumPy; no new dependencies","status":"postprocess complete; no simulation run"};mp=OUT/"finite_core_n37_manifest.json";mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"output":str(op),"output_sha256":sha(op),"manifest":str(mp),"manifest_sha256":sha(mp),"runner_sha256":sha(__file__),"levels":[(r["window_px"],r["old_reported_fwhm_nm"],r["corrected_combined"]["fwhm_nm"]) for r in rows]},ensure_ascii=False))
