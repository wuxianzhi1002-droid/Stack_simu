import argparse,hashlib,json
from pathlib import Path
import numpy as np

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",type=Path,required=True); ap.add_argument("--output-dir",type=Path,required=True); a=ap.parse_args()
    p=a.input.resolve(); d=json.loads(p.read_text(encoding="utf-8")); rows={x["case_id"]:x for x in d["rows"]}
    def comp(aid,bid):
        x=np.asarray(rows[aid]["parameter_vector"],dtype=np.float64); y=np.asarray(rows[bid]["parameter_vector"],dtype=np.float64); delta=x-y
        return {"case_a":aid,"case_b":bid,"RMSE_a":rows[aid]["RMSE_recomputed"],"RMSE_b":rows[bid]["RMSE_recomputed"],"RMSE_delta_a_minus_b":rows[aid]["RMSE_recomputed"]-rows[bid]["RMSE_recomputed"],"parameter_delta_a_minus_b":delta.tolist(),"max_abs_parameter_delta":float(np.max(np.abs(delta))),"L2_parameter_delta":float(np.linalg.norm(delta))}
    comparisons=[
      {"contrast":"S_init versus S_both: exact dedup effect with profile starts present; same GH9 observation/seed","data":comp("B1_GH9_seed2503_S_init","C5_GH9_seed2503_S_both")},
      {"contrast":"S_dedup versus S_both: profile-start effect with exact dedup; same GH9 observation/seed","data":comp("B2_GH9_seed2503_S_dedup","C5_GH9_seed2503_S_both")},
      {"contrast":"search-seed variation on GH5","data":comp("C1_GH5_seed2503_S_both","C2_GH5_seed2504_S_both")},
      {"contrast":"search-seed variation on GH7","data":comp("C3_GH7_seed2503_S_both","C4_GH7_seed2504_S_both")},
      {"contrast":"search-seed variation on GH9","data":comp("C5_GH9_seed2503_S_both","C6_GH9_seed2504_S_both")}
    ]
    result={"input_audit_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"comparisons":comparisons,"interpretation_limits":"These are finite-search comparisons on fixed spectra and fixed M0; seed comparisons are not noise experiments. DE hit generation limit in all cases, so local best agreement is not global uniqueness or physical validation."}
    out=a.output_dir.resolve(); out.mkdir(parents=True,exist_ok=False); (out/"strategy_delta_summary.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8",newline="\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
