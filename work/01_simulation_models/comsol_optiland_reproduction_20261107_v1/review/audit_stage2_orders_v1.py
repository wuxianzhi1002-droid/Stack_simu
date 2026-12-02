"""Independently bind COMSOL stage2 raw rows to a native cache and verify held-out interpolation."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from scipy.interpolate import PchipInterpolator
import scipy
p=Path(__file__).resolve().parent;task=p.parent;stage=task/"stage2";root=p.parents[3]
def sha(q):
 h=hashlib.sha256()
 with q.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--orders",required=True);ap.add_argument("--version",default="v2p2");ap.add_argument("--output",required=True)
 a=ap.parse_args();orders=[int(x) for x in a.orders.split(",")];checks={};reports=[]
 f=json.loads((task/"frozen_prescription.json").read_text(encoding="utf-8"));plans=json.loads((stage/"stage2_case_plan_v1.json").read_text(encoding="utf-8"))
 D=f["detector"]["geometry"];C=np.array(D["center_design_mm"]);U=np.array(D["main_axis_design"]);V=np.array(D["cross_axis_design"]);N=np.array(D["normal_design"]);half=D["active_side_mm"]/2
 science=np.loadtxt(task/"stage1/stage1_source_science_v1.csv",delimiter=",",skiprows=1);cal=np.loadtxt(stage/"stage2_calibration_source_v1.csv",delimiter=",",skiprows=1)
 for m in orders:
  prefix=f"m{m}:";plan=next(x for x in plans if x["order"]==m)
  cp=stage/f"order_{m:03d}_checkpoint_{a.version}.json";cache=stage/f"order_{m:03d}_native_{a.version}.npz"
  info=json.loads(cp.read_text(encoding="utf-8"));z=np.load(cache,allow_pickle=False);rv=info.get("raw_version",a.version)
  raw=stage/f"order_{m:03d}_{rv}_stdout.log"
  checks[prefix+"cache_hash"]=sha(cache)==info["cache_sha256"]
  checks[prefix+"raw_hash"]=sha(raw)==info["raw_sha256"]
  with raw.open(errors="replace") as stream:
   rows=np.loadtxt((x[4:] for x in stream if x.startswith("RAY,")),delimiter=",",ndmin=2)
  wanted=np.array(plan["base_wavelength_nm"]+[plan["holdout_nm"]])
  checks[prefix+"17_native_grid"]=np.array_equal(z["wavelength_nm"],wanted[:17]) and np.all(np.diff(wanted[:17])>0)
  checks[prefix+"science_shape"]=z["coords_mm"].shape==(17,4704,2) and z["valid"].shape==(17,4704)
  checks[prefix+"source_ids_weights"]=np.array_equal(z["ray_id"],np.arange(4704)) and np.allclose(z["ray_weights"],science[:,-1],rtol=0,atol=1e-15)
  checks[prefix+"source_positions"]=np.max(abs(z["source_position_mm"]-science[None,:,1:4]))<2e-9
  checks[prefix+"cal_shape"]=z["calibration_coords_mm"].shape==(17,480,2)
  checks[prefix+"cal_source_weights"]=np.allclose(z["calibration_pupil_weights"],cal[:,-2],rtol=0,atol=1e-15) and np.array_equal(z["calibration_height_um"],cal[:,-1])
  coords=np.concatenate([z["coords_mm"],z["holdout_coords_mm"][None,:,:]],axis=0)
  valid=np.concatenate([z["valid"],z["holdout_valid"][None,:]],axis=0)
  path=np.concatenate([z["path_status"],z["holdout_path_status"][None,:]],axis=0)
  max_raw_cache=0.;raw_count=0
  for k in range(18):
   r=rows[rows[:,1]==k];r=r[np.argsort(r[:,2])];reuse=m==44 and k in [0,16];count=480 if reuse else 5184
   checks[prefix+f"case{k}_ids_lambda"]=len(r)==count and np.array_equal(r[:,2],np.arange(count)) and np.all(r[:,0]==m) and np.max(abs(r[:,3]-wanted[k]))<1e-7
   expected=cal[:,1:4] if reuse else np.vstack([science[:,1:4],cal[:,1:4]])
   checks[prefix+f"case{k}_initial_source"]=np.max(np.linalg.norm(r[:,4:7]-expected,axis=1))<2e-9
   end=r[:,10:13];d=end-C;uv=np.column_stack([d@U,d@V])
   ok=np.isfinite(end).all(axis=1)&(np.max(abs(uv),axis=1)<=half+1e-9)&(abs(d@N)<1e-7)&(np.linalg.norm(end-r[:,7:10],axis=1)<1e-8)
   checks[prefix+f"case{k}_actual_CCD"]=bool(ok.all())
   if reuse:
    ref=task/f"stage1/stage1_case{3 if k==0 else 6}_compare_v2.csv"
    ar=np.genfromtxt(ref,delimiter=",",names=True)
    old=np.column_stack([ar["comsol_u_mm"],ar["comsol_v_mm"]])
    err=float(np.max(np.linalg.norm(coords[k]-old,axis=1)));max_raw_cache=max(max_raw_cache,err)
    checks[prefix+f"case{k}_reused_COMSOL"]=err<1e-10 and np.all(path[k]==2)
    c_uv=uv
   else:
    err=float(np.max(np.linalg.norm(coords[k]-uv[:4704],axis=1)));max_raw_cache=max(max_raw_cache,err)
    checks[prefix+f"case{k}_raw_cache"]=err<1e-10 and np.array_equal(valid[k],ok[:4704])
    checks[prefix+f"case{k}_observed_turn"]=r.shape[1]>=14 and np.array_equal(path[k],r[:4704,13].astype(np.int8)) and np.all(path[k]==1)
    c_uv=uv[4704:]
   if k<17:
    checks[prefix+f"case{k}_cal_raw_cache"]=np.max(np.linalg.norm(z["calibration_coords_mm"][k]-c_uv,axis=1))<1e-10 and np.all(z["calibration_valid"][k])
   raw_count+=len(r)
  with raw.open(errors="replace") as stream:done=any(x.startswith(f"ORDER_COMPLETE {m}") for x in stream)
  checks[prefix+"native_completion"]=done
  checks[prefix+"all_science_valid"]=valid.all() and np.isin(path,[1,2]).all()
  old=np.load(root/plan["anchor_path"],allow_pickle=False)
  checks[prefix+"old_grid_exact"]=np.array_equal(old["base_wavelength_nm"],wanted[:17])
  checks[prefix+"old_valid_match"]=np.array_equal(old["valid"],z["valid"])
  err=np.linalg.norm(z["coords_mm"]-old["coords_mm"].astype(float),axis=2);anchor=float(err.max())
  checks[prefix+"full_anchor_agreement"]=anchor<=.00135
  eligible=z["valid"].all(axis=0)&z["holdout_valid"]
  pred=PchipInterpolator(z["wavelength_nm"],z["coords_mm"],axis=0)(float(z["holdout_lambda_nm"]))
  he=np.linalg.norm(pred-z["holdout_coords_mm"],axis=1);hmax=float(he[eligible].max())
  checks[prefix+"all_heldout_eligible"]=eligible.all()
  checks[prefix+"independent_heldout"]=np.min(abs(wanted[:17]-wanted[17]))>1e-10 and abs(float(z["holdout_lambda_nm"])-wanted[17])<1e-10
  checks[prefix+"PCHIP_prediction_bound"]=np.max(np.linalg.norm(pred-z["holdout_predicted_mm"],axis=1))<1e-10 and np.max(abs(he-z["holdout_error_mm"]))<1e-10
  checks[prefix+"holdout_0p05pixel"]=hmax<=.000675
  reports.append({"order":m,"cache_version":a.version,"raw_version":rv,"raw_ray_rows":raw_count,"anchor_max_mm":anchor,"holdout_max_mm":hmax,"heldout_eligible":int(eligible.sum()),"max_raw_cache_difference_mm":max_raw_cache,"cache_sha256":sha(cache),"raw_sha256":info["raw_sha256"]})
  print(json.dumps({"audited_order":m,"anchor_max_mm":anchor,"holdout_max_mm":hmax}),flush=True)
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
 report={"task_id":f["task_id"],"status":"PASS_SELECTED_STAGE2_NATIVE_ORDERS" if ok else "FAIL_SELECTED_STAGE2_NATIVE_ORDERS","scipy":scipy.__version__,"checks":checks,"orders":reports,"scope":"Raw COMSOL row/cache binding, reference geometry and selected held-out kernel interpolation only; no final all-band or calibration/CCD acceptance. Path1 is sampled native OAP-direction-turn inference, not direct event logs; path2 refers to stage1 stop diagnostics."}
 out=p/a.output
 if out.parent!=p or out.exists():raise ValueError("Use new scoped output filename")
 out.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps({"status":report["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"report":str(out)}),flush=True)
 raise SystemExit(0 if ok else 1)
if __name__=="__main__":main()
