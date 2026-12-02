from pathlib import Path
import hashlib, json
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1"
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_p401_node19_profile_audit_v1"
OUT.mkdir(parents=True,exist_ok=True)
CASES=[("nr64_np128","f5_365.5nm_m61_nr64_np128_p401_s3_nodes19"),("nr128_np256","f5_365.5nm_m61_nr128_np256_p401_s3_nodes19")]
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
 return h.hexdigest()
def crossings(x,y):
 pk=int(np.argmax(y)); h=float(y[pk]/2)
 L=[i for i in range(pk) if y[i]<h<=y[i+1]]
 R=[i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]]
 def il(i): return float(x[i]+(h-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i]))
 def ir(i): return float(x[i]+(y[i]-h)*(x[i+1]-x[i])/(y[i]-y[i+1]))
 return {"peak_index":pk,"peak_x_um":float(x[pk]),"peak_value":float(y[pk]),"half_max_no_background":h,"all_left_crossings_um":[il(i) for i in L],"all_right_crossings_um":[ir(i) for i in R],"nearest_left_um":il(L[-1]) if L else None,"nearest_right_um":ir(R[0]) if R else None,"nearest_fwhm_um":(ir(R[0])-il(L[-1])) if L and R else None,"left_crossing_index":L[-1] if L else None,"right_crossing_index":R[0] if R else None}
rows=[]
for label,dn in CASES:
 dpath=BASE/dn/"result.json"; cpath=BASE/dn/"checkpoint.json"; npath=BASE/dn/"node_19.npz"
 d=json.loads(dpath.read_text(encoding="utf-8")); x=np.asarray(d["profile_x_um"],float); y=np.asarray(d["weighted_extracted_profile"],float); im=np.asarray(d["weighted_fullcore_pixel_map"],float)
 rows.append({"case":label,"relative_dir":str((BASE/dn).relative_to(ROOT)).replace("\\","/"),"result_sha256":sha(dpath),"checkpoint_sha256":sha(cpath),"npz_sha256":sha(npath),"grid":d["metadata"]["propagation_pupil_grid"],"completed_nodes":d["completed_nodes"],"total_nodes":d["total_nodes"],"status":d["status"],"not_acceptance":d["not_acceptance"],"roi_shape":d["metadata"]["fixed_roi_pixel_shape"],"roi_halfwidth_um":(d["metadata"]["fixed_roi_pixel_shape"][0]-1)*9/2,"corrected_raw_profile_crossings":crossings(x,y),"stored_fwhm_um":d["weighted_fwhm_projection_um"],"roi_edge_fraction":d["weighted_roi_edge_fraction"],"pixel_map_integral_sum":float(im.sum()),"profile_bins":len(y),"profile_x_range_um":[float(x.min()),float(x.max())]})
if rows[0]["profile_bins"]!=rows[1]["profile_bins"] or not np.allclose(np.asarray(json.loads((BASE/CASES[0][1]/"result.json").read_text(encoding="utf-8"))["profile_x_um"]),np.asarray(json.loads((BASE/CASES[1][1]/"result.json").read_text(encoding="utf-8"))["profile_x_um"]),rtol=0,atol=1e-10): raise SystemExit("profile bins/coordinates differ")
a,b=rows
report={"status":"DIAGNOSTIC_ONLY_ROI_TRUNCATED_NOT_CONVERGENCE","identity":{"fiber":5,"wavelength_nm":365.5,"order":61,"source_node":19,"fixed_roi":"401x401 sensor pixels, 9um pitch, same sensor pixel coordinates"},"method":"Recompute half-height crossings from saved weighted_extracted_profile; no background subtraction; nearest crossings outside global maximum; correct falling-edge interpolation denominator y[i]-y[i+1]. Raw runs are not modified.","cases":rows,"comparison":{"fwhm_delta_nr128_minus_nr64_um":b["corrected_raw_profile_crossings"]["nearest_fwhm_um"]-a["corrected_raw_profile_crossings"]["nearest_fwhm_um"],"fwhm_relative_delta":(b["corrected_raw_profile_crossings"]["nearest_fwhm_um"]-a["corrected_raw_profile_crossings"]["nearest_fwhm_um"])/a["corrected_raw_profile_crossings"]["nearest_fwhm_um"],"peak_shift_nr128_minus_nr64_um":b["corrected_raw_profile_crossings"]["peak_x_um"]-a["corrected_raw_profile_crossings"]["peak_x_um"],"pixel_map_integral_ratio_nr128_to_nr64":b["pixel_map_integral_sum"]/a["pixel_map_integral_sum"],"pixel_map_integral_relative_delta":b["pixel_map_integral_sum"]/a["pixel_map_integral_sum"]-1},"interpretation":"Both corrected half-height crossings lie near the fixed ROI edges; the near-full-ROI width is window-limited and invalid for instrument FWHM. Peak displacement and absolute map-sum change show the two pupil levels are not converged. Selected node 19 only, not 37-node full-core or multi-order extraction.","exit_evidence":"PID 26872 absent at audit time. Complete result/checkpoint/NPZ exist for the selected node, but no dedicated stdout/stderr/exit-code record was found; process exit mode cannot be proven.","inputs":{"runner_sha256":sha(Path(__file__)),"nr64_result_sha256":a["result_sha256"],"nr128_result_sha256":b["result_sha256"]}}
out=OUT/"result.json"; out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"output":str(out),"sha256":sha(out),"comparison":report["comparison"],"cases":[{k:r[k] for k in ("case","corrected_raw_profile_crossings","roi_edge_fraction","pixel_map_integral_sum","result_sha256")} for r in rows]},ensure_ascii=False,indent=2))
