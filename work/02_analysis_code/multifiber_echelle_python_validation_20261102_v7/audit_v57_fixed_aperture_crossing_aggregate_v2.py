from __future__ import annotations
import hashlib, json, re, time
from pathlib import Path
import numpy as np
ROOT=Path.cwd()
BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
BRANCHES={"p101":BASE/"v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3", "p201":BASE/"v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3"}
OUT=BASE/"v57_fixed_aperture_fwhm_crossing_audit_v2"
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest().upper()
def fwhm(x,y,legacy):
 x=np.asarray(x,float);y=np.asarray(y,float)
 if len(x)<3 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):return {"fwhm_um":None,"reason":"invalid_profile"}
 if np.all(np.diff(x)<0):x=x[::-1];y=y[::-1]
 elif not np.all(np.diff(x)>0):return {"fwhm_um":None,"reason":"nonmonotone_axis"}
 k=int(np.argmax(y));h=float(y[k]/2)
 L=next((i for i in range(k-1,-1,-1) if y[i]<h<=y[i+1]),None)
 R=next((i for i in range(k,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return {"peak_um":float(x[k]),"left_um":None,"right_um":None,"fwhm_um":None,"reason":"missing_crossing"}
 xl=float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
 if legacy:xr=float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R+1]-y[R]))
 else:xr=float(x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]))
 ok=x[R]<=xr<=x[R+1] and xr>xl
 return {"peak_um":float(x[k]),"left_um":xl,"right_um":xr,"right_crossing_inside_bracket":bool(x[R]<=xr<=x[R+1]),"fwhm_um":xr-xl if ok else None,"reason":None if ok else "invalid_right_bracket_or_width"}
def load(branch,folder):
 cp=folder/"checkpoint.json"; ch=sha(cp) if cp.exists() else None
 cpdata=json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else {}
 files=sorted(folder.glob("node_*.npz")); rec={}
 for p in files:
  m=re.fullmatch(r"node_(\d+)\.npz",p.name)
  if not m:continue
  with np.load(p) as z:
   rec[int(m.group(1))]={"x":np.asarray(z["profile_x_um"],float),"profile":np.asarray(z["profile"],float),"weight":float(np.asarray(z["area_weight"])),"sha256":sha(p)}
 ch_after=sha(cp) if cp.exists() else None
 files_after=sorted(folder.glob("node_*.npz"))
 return {"branch":branch,"records":rec,"checkpoint_sha256_before":ch,"checkpoint_sha256_after":ch_after,"checkpoint_completed_nodes":cpdata.get("completed_nodes",[]),"files_stable":[p.name for p in files]==[p.name for p in files_after],"checkpoint_stable":ch==ch_after}
def main():
 OUT.mkdir(parents=True,exist_ok=True);data={k:load(k,v) for k,v in BRANCHES.items()};common=sorted(set(data["p101"]["records"])&set(data["p201"]["records"]))
 profiles={}
 for branch in ["p101","p201"]:
  rec=data[branch]["records"]
  if not common:raise RuntimeError("no common nodes")
  xref=rec[common[0]]["x"];agg=np.zeros_like(xref);ws=0.;rows=[]
  for nid in common:
   row=rec[nid];x=row["x"]
   if x.shape!=xref.shape or not np.allclose(x,xref,rtol=0,atol=1e-10):raise RuntimeError(f"axis mismatch {branch} node {nid}")
   agg+=row["weight"]*row["profile"];ws+=row["weight"]
   rows.append({"node":nid,"weight":row["weight"],"raw_npz_sha256":row["sha256"],"legacy":fwhm(x,row["profile"],True),"corrected":fwhm(x,row["profile"],False)})
  old=fwhm(xref,agg,True);new=fwhm(xref,agg,False)
  profiles[branch]={"n_common_nodes":len(common),"node_ids":common,"weight_sum":ws,"legacy_weighted_profile_fwhm":old,"corrected_weighted_profile_fwhm":new,"delta_um":None if old["fwhm_um"] is None or new["fwhm_um"] is None else new["fwhm_um"]-old["fwhm_um"],"per_node":rows}
 result={"identity":"offline common-core-node FWHM right-crossing audit for saved square-ROI projected profiles; not acceptance LSF","created_local":time.strftime("%Y-%m-%d %H:%M:%S"),"formula_error":"legacy right crossing used (y[R]-h)/(y[R+1]-y[R]); corrected uses (h-y[R])/(y[R+1]-y[R]) and checks bracket inclusion","branches":{k:{x:y for x,y in v.items() if x!="records"} for k,v in data.items()},"common_node_ids":common,"profiles":profiles,"status":"diagnostic_only; ROI and extraction convergence not established"}
 out=OUT/"aggregate_crossing_audit_current.json";out.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
 print(json.dumps({"result":str(out.relative_to(ROOT)),"sha256":sha(out),"common_nodes":common,"weighted":{k:{"legacy_um":v["legacy_weighted_profile_fwhm"]["fwhm_um"],"corrected_um":v["corrected_weighted_profile_fwhm"]["fwhm_um"],"delta_um":v["delta_um"]} for k,v in profiles.items()},"stable":{k:d["files_stable"] and d["checkpoint_stable"] for k,d in data.items()}},indent=2))
if __name__=="__main__":main()
