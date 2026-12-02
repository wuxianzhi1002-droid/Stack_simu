"""Post-seal scoring only; never imported by blind solver."""
from pathlib import Path
import json,hashlib,sys,numpy as np
fit=Path(sys.argv[1]);expected="18c43aa289164e0073b003dddcf2f6a2dd2e0c5b8e0f38fd605ac3aa1ec5edc7"
assert hashlib.sha256(fit.read_bytes()).hexdigest()==expected
root=Path(r"D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu")
cfg=root/"work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/code/config.json"
case=json.loads(cfg.read_text(encoding="utf8"))["case"]
truth=np.array([case["gap_um"],case["beta_x_deg"],case["beta_y_deg"],*case["film_nm"]]); data=json.loads(fit.read_text()); best=min(data["runs"],key=lambda q:q["rmse"]); est=np.array(best["result"]); result={"fit_sha256":expected,"truth_source_sha256":hashlib.sha256(cfg.read_bytes()).hexdigest(),"truth":truth.tolist(),"estimate":est.tolist(),"signed_error":(est-truth).tolist(),"absolute_error":abs(est-truth).tolist(),"order":["L_um","beta_x_deg","beta_y_deg","HSQ_nm","PSS_nm","SOC_nm","TiO2_nm"]}; Path(sys.argv[2]).write_text(json.dumps(result,indent=2),encoding="utf8");print(json.dumps(result,indent=2))
