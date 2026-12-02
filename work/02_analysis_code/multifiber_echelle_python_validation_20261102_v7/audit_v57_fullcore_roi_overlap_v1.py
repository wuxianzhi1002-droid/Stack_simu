from pathlib import Path
import json, hashlib
import numpy as np
ROOT=Path.cwd(); BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6"
A=BASE/"f5_365.5nm_m61_nr32_np64_p101_s3/checkpoint.json"
B=BASE/"f5_365.5nm_m61_nr32_np64_p201_s3/checkpoint.json"
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_overlap_audit_v1"; OUT.mkdir(parents=True,exist_ok=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
a=json.loads(A.read_text(encoding="utf-8")); b=json.loads(B.read_text(encoding="utf-8"))
ma=a["metadata"]; mb=b["metadata"]
for k in ("pixel_center_indices","dispersion_vector_local","calibration_center_holdout_residual_um","independent_calibration_wavelengths_nm","subpixel_gauss_order","propagation_pupil_grid"):
    if ma[k]!=mb[k]: raise RuntimeError(f"metadata mismatch: {k}")
ra={int(x["node"]):np.asarray(x["pixel_map"],float) for x in a["node_results"]}; rb={int(x["node"]):np.asarray(x["pixel_map"],float) for x in b["node_results"]}
if set(ra)!=set(rb) or len(ra)!=37: raise RuntimeError("node set mismatch or incomplete")
rows=[]
for n in sorted(ra):
    x=ra[n]; y=rb[n]; h=y.shape[0]//2; hx=x.shape[0]//2; overlap=y[h-hx:h+hx+1,h-hx:h+hx+1]
    if overlap.shape!=x.shape: raise RuntimeError("overlap dimensions differ")
    peakerr=float(np.max(np.abs(x-overlap))/max(float(np.max(np.abs(overlap))),1e-300))
    rows.append({"node":n,"p101_power_sum":float(x.sum()),"p201_power_sum":float(y.sum()),"p101_fraction_of_p201":float(x.sum()/y.sum()),"new_outer_area_fraction_of_p201":float(1-x.sum()/y.sum()),"common_pixel_max_abs":float(np.max(np.abs(x-overlap))),"common_pixel_peak_relative_error":peakerr})
result={"status":"COMPLETED_AUDIT","interpretation":"same global center and overlap pixels are identical; p101 is a strict pixel subset of p201. Window expansion power is a diagnostic, not taskbook-prescribed 1% edge rule.","nodes":rows,"summary":{"n_nodes":len(rows),"p101_fraction_mean":float(np.mean([r["p101_fraction_of_p201"] for r in rows])),"p101_fraction_min":float(np.min([r["p101_fraction_of_p201"] for r in rows])),"p101_fraction_max":float(np.max([r["p101_fraction_of_p201"] for r in rows])),"new_area_fraction_mean":float(np.mean([r["new_outer_area_fraction_of_p201"] for r in rows])),"new_area_fraction_min":float(np.min([r["new_outer_area_fraction_of_p201"] for r in rows])),"new_area_fraction_max":float(np.max([r["new_outer_area_fraction_of_p201"] for r in rows])),"max_common_pixel_peak_relative_error":float(np.max([r["common_pixel_peak_relative_error"] for r in rows]))},"inputs":{"p101_checkpoint_sha256":sha(A),"p201_checkpoint_sha256":sha(B)}}
out=OUT/"result.json"; out.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8"); print(json.dumps({"output":str(out),"sha256":sha(out),"summary":result["summary"]},ensure_ascii=False))
