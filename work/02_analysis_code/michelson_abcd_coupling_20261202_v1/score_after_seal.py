"""Only invoked after all twelve fitted JSONs are sealed."""
from pathlib import Path
import numpy as np,json,hashlib
from fit_model import m
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";cases=["blind_1","blind_2","blind_3"];groups="ABCD";paths=[B/"fits"/c/g/"sealed_fit.json" for c in cases for g in groups];missing=[str(p) for p in paths if not p.exists()]
if missing:raise RuntimeError("Cannot open private truth before all twelve sealed fits exist: "+str(missing))
sealed={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths};(B/"sealed_fits_commitment.json").write_text(json.dumps(sealed,indent=2));truth=B/"private_simulation/blind_cases_private.json";commit=json.loads((B/"pre_fit_private_commitment.json").read_text());assert hashlib.sha256(truth.read_bytes()).hexdigest()==commit["sha256"];cases_truth=json.loads(truth.read_text())["cases"];rows=[]
for c in cases_truth:
 for group in groups:
  p=B/"fits"/c["id"]/group/"sealed_fit.json";fit=json.loads(p.read_text());u=np.array(fit["parameters"]);real=np.r_[c["L_um"],c["beta_x_deg"],c["beta_y_deg"],c["film_nm"]];rows.append({"case":c["id"],"group":group,"parameters":u.tolist(),"truth":real.tolist(),"signed_error":(u-real).tolist(),"signed_L_error_nm":float((u[0]-real[0])*1000),"absolute_L_error_nm":float(abs(u[0]-real[0])*1000),"film_bound_distance_nm":np.minimum(u[3:]-m.LO[3:],m.HI[3:]-u[3:]).tolist(),"objective":fit["finite_objective"],"converged":fit["success"]})
comparisons=[]
for c in cases:
 r={x["group"]:x for x in rows if x["case"]==c}
 for left,right in [("B","A"),("C","A"),("D","B"),("D","C")]:
  comparisons.append({"case":c,"comparison":left+"-"+right,"signed_error_difference_nm":r[left]["signed_L_error_nm"]-r[right]["signed_L_error_nm"],"absolute_error_difference_nm":r[left]["absolute_L_error_nm"]-r[right]["absolute_L_error_nm"]})
out={"method":"scores computed only after SHA-256 sealing all 12 fits and confirming pre-fit private truth commitment","rows":rows,"comparisons":comparisons};(B/"post_seal_scoring.json").write_text(json.dumps(out,indent=2));print("all fits sealed; scoring saved")
