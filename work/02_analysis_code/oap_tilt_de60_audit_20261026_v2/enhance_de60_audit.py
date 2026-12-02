from pathlib import Path
import argparse,json

def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--repo",type=Path,required=True); ap.add_argument("--input-audit",type=Path,required=True); ap.add_argument("--out",type=Path,required=True); a=ap.parse_args()
 repo=a.repo.resolve(); audit=load(a.input_audit); v2=repo/"work/04_results_and_datasets/oap_tilt_default_20261026_v2/run_20261026_01/cloud_run_20261026_01/output/inverse"
 for row in audit["seeds"]:
  seed=row["seed"]; trace=[json.loads(x) for x in (v2/f"seed_{seed}/de_trace.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
  if len(trace)!=row["DE40"]["generations"]: raise RuntimeError(f"v2 trace length mismatch: {seed}")
  row["DE40"]["last_trace_convergence"]=trace[-1]["convergence"]
  m2=row["DE40"]["MSE"]; m3=row["DE60"]["MSE"]
  row["DE_MSE_relative_change_percent"]=100.0*(m3-m2)/abs(m2) if m2 else None
 audit["interpretation"]={"DE_success": "Both seeds remain false at the 60-generation cap; the last recorded convergence metrics exceed tol=1e-8. Therefore the global DE stage did not meet SciPy's stopping criterion within 60 generations.","MSE": "Best population objective improved between generations 40 and 60 for both seeds, but objective decrease and successful local fitting do not change the DE non-convergence result.","scope": "This is a numerical search-stability check on the unchanged approximate M0 using one fixed synthetic observation; it is not a uniqueness or experimental-accuracy certificate."}
 out=a.out.resolve(); out.mkdir(parents=True,exist_ok=False); target=out/"de60_audit.json"; target.write_text(json.dumps(audit,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
 print(json.dumps({"audit":str(target),"seeds":[{"seed":r["seed"],"DE40_success":r["DE40"]["success"],"DE40_last_convergence":r["DE40"]["last_trace_convergence"],"DE60_success":r["DE60"]["success"],"DE60_last_convergence":r["DE60"]["last_convergence"],"DE60_MSE_relative_change_percent":r["DE_MSE_relative_change_percent"],"local_RMSE_DE40":r["local_RMSE_DE40"],"local_RMSE_DE60":r["local_RMSE_DE60"]} for r in audit["seeds"]]},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
