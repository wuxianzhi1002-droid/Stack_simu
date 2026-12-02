from pathlib import Path
import hashlib, json, math

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4"
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4_completion_audit_v1"
OUT.mkdir(parents=True,exist_ok=True)
def sha_stream(path):
 h=hashlib.sha256(); n=0; lines=0; last=b""
 with path.open("rb") as f:
  for block in iter(lambda:f.read(4*1024*1024),b""):
   h.update(block);n+=len(block);lines+=block.count(b"\n");last=block[-1:]
 return h.hexdigest().upper(),n,lines,last==b"\n"
def check_input(rel, expected):
 p=ROOT/rel
 actual=sha_stream(p)[0] if p.exists() else None
 return {"path":rel,"exists":p.exists(),"expected_sha256":expected,"actual_sha256":actual,"match":actual==expected}
summary_p=BASE/"summary.json";cp_p=BASE/"checkpoint.json";rows_p=BASE/"order_samples.jsonl";cov_p=BASE/"coverage_by_fiber_wavelength.jsonl"
s=json.loads(summary_p.read_text(encoding="utf-8"));cp=json.loads(cp_p.read_text(encoding="utf-8"))
rows_sha,rows_bytes,rows_lines,rows_newline=sha_stream(rows_p);cov_sha,cov_bytes,cov_lines,cov_newline=sha_stream(cov_p)
coverage=[]
with cov_p.open("r",encoding="utf-8") as f:
 for i,line in enumerate(f,1):
  r=json.loads(line)
  if r.get("fiber")!=1: raise ValueError(f"unexpected fiber at coverage row {i}")
  coverage.append(r)
waves=[float(r["wavelength_nm"]) for r in coverage]
expected_waves=[float(x) for x in range(200,601)]
if waves!=expected_waves: raise ValueError("coverage wavelengths are missing, duplicated, or out of order")
assigned=[float(r["area_weighted_assigned_union_fraction"]) for r in coverage]
expanded=[float(r["area_weighted_expanded_union_fraction"]) for r in coverage]
if any(not math.isfinite(x) or x < -1e-12 or x > 1+1e-10 for x in assigned+expanded): raise ValueError("coverage fraction outside [0,1] beyond tolerance")
if any(len(r.get("assigned_orders",[]))==0 for r in coverage): raise ValueError("coverage row missing assigned order")
inputs=s["metadata"]["input_sha256"]
input_checks=[
 check_input("work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py",inputs["runner"]),
 check_input("work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py",inputs["trace_code"]),
 check_input("work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_lsf_candidate_schedule_20261103.json",inputs["schedule"]),
 check_input("work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json",inputs["source_node_table"]),
 check_input("work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx",inputs["v57_zmx"]),
 check_input("work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json",inputs["v53_surface_table"])]
if any(not x["match"] for x in input_checks): raise ValueError("one or more bound scientific inputs changed/missing")
checks={"checkpoint_stage_complete":cp.get("stage")=="complete","summary_sha256_matches_checkpoint":hashlib.sha256(summary_p.read_bytes()).hexdigest().upper()==cp.get("summary_sha256"),"raw_line_count_matches_expected":rows_lines==s["expected_order_samples"],"raw_rows_hash_matches_summary_and_checkpoint":rows_sha==s["rows_sha256"]==cp.get("rows_sha256"),"coverage_lines_match_pair_count":cov_lines==s["fiber_wavelength_pairs"]==len(coverage),"coverage_hash_matches_summary_and_checkpoint":cov_sha==s["coverage_sha256"]==cp.get("coverage_sha256"),"all_401_lambda_cells_present":waves==expected_waves,"all_assigned_and_expanded_fractions_finite_bounded":True,"exception_retrace_count_matches_nonpropagating_count":s["retrace_exception_ray_count"]==s["nonpropagating_order_ray_count"],"unresolved_exception_ray_count_zero":s["unresolved_exception_ray_count"]==0,"recovered_exception_count_zero_expected":s["recovered_exception_ray_count"]==0,"bound_input_hashes_match":all(x["match"] for x in input_checks)}
checks["all_checks_pass"]=all(checks.values())
report={"status":"F1_1NM_FINITE_GEOMETRY_PILOT_INTEGRITY_AUDIT_NOT_ACCEPTANCE","summary_sha256":hashlib.sha256(summary_p.read_bytes()).hexdigest().upper(),"checkpoint_sha256":hashlib.sha256(cp_p.read_bytes()).hexdigest().upper(),"raw_rows":{"sha256":rows_sha,"bytes":rows_bytes,"lines":rows_lines,"newline_terminated":rows_newline},"coverage":{"sha256":cov_sha,"bytes":cov_bytes,"lines":cov_lines,"newline_terminated":cov_newline,"fiber":1,"wavelengths_nm":[200,600,1],"assigned_union_min":min(assigned),"assigned_union_max":max(assigned),"assigned_incomplete_cells":sum(x<1-1e-12 for x in assigned),"expanded_union_min":min(expanded),"expanded_union_max":max(expanded),"expanded_incomplete_cells":sum(x<1-1e-12 for x in expanded),"adjacent_order_rescue_cells":sum(e>a+1e-12 for a,e in zip(assigned,expanded))},"counts":{"completed_order_samples":s["completed_order_samples"],"expected_order_samples":s["expected_order_samples"],"fiber_wavelength_pairs":s["fiber_wavelength_pairs"],"ray_traces":s["ray_traces"],"nonpropagating_order_rays":s["nonpropagating_order_ray_count"],"unresolved_exception_rays":s["unresolved_exception_ray_count"],"recovered_exception_rays":s["recovered_exception_ray_count"],"exception_type_counts":s["exception_type_counts"]},"input_hash_checks":input_checks,"checks":checks,"limitations":["Fiber 1 only; does not establish five-fiber acceptance.","1nm wavelength cells and 16 NA directions are a finite geometry grid; no continuous interpolation error bound.","Candidate plus risk/adjacent orders derive from the recorded partial 2nm parent snapshot; 25 noncandidate 2nm hit keys are added as risk, but this is not a proof for every odd-nm order.","Any-order or adjacent-order union is geometric reachability only; no diffraction efficiency, physical obstruction solids, optical PSF, pixel area response, frozen W extraction, or FWHM.","No independent optical holdout/test-line FWHM was included; these are geometry tasks, not extraction-calibration rows."],"source_status":s["status"]}
out=OUT/"result.json";out.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({"output":str(out.relative_to(ROOT)).replace("\\","/"),"output_sha256":sha_stream(out)[0],"checks":checks,"coverage":report["coverage"],"counts":report["counts"]},indent=2,ensure_ascii=False))
