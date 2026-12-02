"""v18 trace runner for the v17 M2-curvature-sign sensitivity branch."""
from __future__ import annotations
import importlib.util,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
TRACE=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v16/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v18"

def main():
    spec=importlib.util.spec_from_file_location("b1_v16_trace_logic",TRACE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    m.MODEL=MODEL;m.OUT=OUT
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v18 folder not empty; preserve and increment")
    status=m.main()
    rp=OUT/"native_trace_summary.json";report=json.loads(rp.read_text(encoding="utf-8"))
    report["version"]="v18";report["runner"]=str(Path(__file__));report["runner_sha256"]=m.sha(Path(__file__))
    report["trace_logic"]=str(TRACE);report["trace_logic_sha256"]=m.sha(TRACE)
    report["M2_sign_sensitivity_model_sha256"]=m.sha(MODEL)
    rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"version":"v18","status":status,"all_three_wavelength_geometry_pass":report.get("all_three_wavelength_geometry_pass"),
      "model_sha256":report.get("model_sha256_before"),"case_summaries":[{"wave":c["wavelength_nm"],"valid":c["native_rays_all_valid"],
      "magnification":c["mapping"]["singular_values_magnification"],"reflection":c["reflection_pass"],"segments":c["segments_pass"]} for c in report.get("cases",[])],"errors":report.get("errors")},ensure_ascii=False,indent=2),flush=True)
    return status
if __name__=="__main__":raise SystemExit(main())
