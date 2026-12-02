from pathlib import Path
import argparse,json,hashlib
import numpy as np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--run",type=Path,required=True);ap.add_argument("--out",type=Path,required=True);a=ap.parse_args();run=a.run.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);rows=[]
 for seed in (2026102601,2026102602):
  d=run/"output/inverse"/f"seed_{seed}";s=json.loads((d/"summary.json").read_text(encoding="utf-8"))
  with np.load(d/"joint_spectra.npz",allow_pickle=False) as z: data={k:z[k].copy() for k in z.files}
  req={"wavelength_nm","observed","predicted","residual"}
  if not req.issubset(data):raise RuntimeError(f"missing keys {seed}: {req-set(data)}")
  obs,pred,res=(data[k] for k in ("observed","predicted","residual"))
  exact=float(np.max(np.abs((pred-obs)-res))); rmse=float(np.sqrt(np.mean(res**2))); maxabs=float(np.max(np.abs(res)))
  item={"seed":seed,"shape_observed":list(obs.shape),"shape_predicted":list(pred.shape),"shape_residual":list(res.shape),"wavelength_endpoints_nm":[float(data["wavelength_nm"][0]),float(data["wavelength_nm"][-1])],"all_finite":bool(all(np.isfinite(x).all() for x in data.values())),"residual_closure_max_abs":exact,"recomputed_RMSE":rmse,"summary_RMSE":s["best"]["RMSE"],"RMSE_delta":rmse-float(s["best"]["RMSE"]),"recomputed_max_abs_residual":maxabs,"summary_max_abs_residual":s["best"]["max_abs_residual"],"npz_sha256":sha(d/"joint_spectra.npz")}
  if obs.shape!=(5,20001) or pred.shape!=obs.shape or res.shape!=obs.shape or not item["all_finite"] or exact>1e-12 or abs(item["RMSE_delta"])>1e-12:raise RuntimeError(f"spectrum array check failed seed {seed}: {item}")
  rows.append(item)
 result={"status":"passed_array_integrity_and_residual_closure","task_id":"TASK_OAP_TILT_DE60_20261026_01","seeds":rows,"scope":"Read-only validation of returned NPZ arrays; no model or optimizer rerun."}
 p=out/"spectral_array_audit.json";p.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8");print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
