from pathlib import Path
import hashlib,json,datetime
ROOT=Path.cwd()
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
RUN=RES/"v57_allorder_fullcore_primaryNA_2nm_v1"
AUDIT=RES/"v57_surface_material_binding_audit_v1/summary.json"
BIND=RES/"input_binding.json"
PRES=RES/"prescription_table_v57.json"
MODEL=ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"
TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json"
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest().upper()
cp=RUN/"checkpoint.json"; c=json.loads(cp.read_text(encoding="utf-8"))
manifest={"identity":"Companion identity binding for active all-order v57 CPU scan; snapshot only, does not mutate live runner files.",
 "captured_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "process_id":5452,"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
 "run_checkpoint":{"path":str(cp.relative_to(ROOT)),"sha256":sha(cp),"completed_order_samples":c["completed_order_samples"],
  "total_order_samples":c["total_order_samples"],"completed_ray_traces":c["completed_ray_traces"],"rows_sha256_at_checkpoint":c["order_samples_sha256"]},
 "model_binding":{"v57_zmx_path":str(MODEL.relative_to(ROOT)),"v57_zmx_sha256":sha(MODEL),
  "v53_surface_table_path":str(TABLE.relative_to(ROOT)),"v53_surface_table_sha256":sha(TABLE),
  "input_binding_sha256":sha(BIND),"prescription_table_sha256":sha(PRES),"binding_audit_path":str(AUDIT.relative_to(ROOT)),"binding_audit_sha256":sha(AUDIT)},
 "runner":{"path":"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1.py","sha256":c["metadata"]["runner_sha256"],"trace_code_sha256":c["metadata"]["trace_code_sha256"]},
 "scope":"The 2 nm all-order full-core/16-direction finite-grid geometry scan remains conditional; no continuous lambda/NA bound, no efficiencies, diffraction, extraction LSF, or mechanical solids. This sidecar is a snapshot; regenerate only after the scan completes for final hashes."}
out=RUN/"v57_allorder_run_input_binding_v1.json"
out.write_text(json.dumps(manifest,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({"path":str(out.relative_to(ROOT)),"sha256":sha(out),"completed":c["completed_order_samples"],"total":c["total_order_samples"],"zmx_sha256":sha(MODEL)},indent=2))
