"""Finalize hashes for the uniform-input simulation without rerunning it."""
import datetime,hashlib,importlib.metadata,json,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
OLD=ROOT/"work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1"

def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
 return h.hexdigest()
def entry(path):
 p=Path(path);return {"path":p.resolve().relative_to(ROOT.resolve()).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)}
def main():
 expected="39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6"
 oldm=OLD/"final_manifest.json"
 if sha(oldm)!=expected:raise RuntimeError("Previous closed-loop project manifest changed")
 summary=json.loads((OUT/"uniform_validation_summary.json").read_text(encoding="utf-8"))
 if summary["status"]!="PASS_UNIFORM_SPECTRUM_L2":raise RuntimeError("Uniform validation gate not passed")
 anchor_manifest=json.loads((OLD/"native_anchor_manifest.json").read_text(encoding="utf-8"))
 anchors=[]
 for a in anchor_manifest["files"]:
  q=ROOT/a["path"]
  e=entry(q)
  if e["sha256"]!=a["sha256"] or e["bytes"]!=a["bytes"]:raise RuntimeError(f"Reused anchor changed: {a['path']}")
  anchors.append(e)
 if len(anchors)!=88:raise RuntimeError("Expected 88 reused anchor files")
 references=[
  OLD/"final_manifest.json",OLD/"native_anchor_manifest.json",OLD/"extract_spectrum_v7.py",OLD/"wavelength_solution.json",OLD/"extraction_calibration_phys_v2step001_geometryonly.npz",OLD/"pixel_bin_transfer_phys_v2step002g64_geometryonly_finalv12.npz",OLD/"flat_ccd_frame_phys_v2step002g64.npz",OLD/"science_ccd_frame_phys_v2step001.npz"]
 inputs=[entry(ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv")]+[entry(p) for p in references]
 code_names=["render_uniform_ccd.py","extract_uniform_spectrum.py","validate_uniform_results.py","make_uniform_figures.py","finalize_uniform_manifest.py"]
 outputs=[
  "input_spectrum_uniform.csv","science_ccd_uniform_step005.npz","science_ccd_uniform_step0025.npz","energy_budget_uniform_step005.json","energy_budget_uniform_step0025.json",
  "recovered_uniform_step005.csv","recovered_uniform_step0025.csv","flat_response_reused_uniform.csv","extraction_uniform_step005.json","extraction_uniform_step0025.json",
  "uniform_validation_summary.json","uniform_metrics_by_order.csv","uniform_fsr_edge_metrics.csv","uniform_residuals.csv",
  "science_ccd_uniform_step0025.png","uniform_recovered_fullband.png","uniform_raw_electrons_and_flat.png","uniform_fsr_joins.png",
  "render_uniform_step005_stdout.log","render_uniform_step0025_stdout.log","extract_uniform_stdout.log","validate_uniform_stdout.log","make_figures_stdout.log","final_config.json","REPRODUCE.md"]
 outputs=[entry(OUT/n) for n in outputs]
 refs={"old_project_manifest_sha256":expected,"old_native_anchor_manifest_sha256":sha(OLD/"native_anchor_manifest.json"),"old_reused_inputs":[entry(p) for p in references[2:]],"native_anchor_files":anchors}
 review=ROOT/"wiki/01_Projects/Optiland_Uniform_Spectrum_20261106/INDEPENDENT_UNIFORM_REVIEW_v2.md"
 manifest={"task_id":"TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01","status":summary["status"],"generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"manifest_note":"Manifest intentionally does not hash itself. Large reused upstream files remain in place; their references and hashes are recorded here, not copied.","environment":{"python":platform.python_version(),"numpy":importlib.metadata.version("numpy"),"scipy":importlib.metadata.version("scipy"),"matplotlib":importlib.metadata.version("matplotlib")},"code":[entry(OUT/n) for n in code_names],"inputs":inputs,"outputs":outputs,"reused_inputs":refs,"independent_review":entry(review),"summary_path":"work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/uniform_validation_summary.json"}
 path=OUT/"final_manifest.json";path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 for sec in ("code","inputs","outputs"):
  for e in manifest[sec]:
   q=ROOT/e["path"]
   if q.stat().st_size!=e["bytes"] or sha(q)!=e["sha256"]:raise RuntimeError(f"Manifest integrity failure: {e['path']}")
 for e in anchors:
  q=ROOT/e["path"]
  if q.stat().st_size!=e["bytes"] or sha(q)!=e["sha256"]:raise RuntimeError(f"Anchor hash mismatch: {e['path']}")
 if sha(oldm)!=expected:raise RuntimeError("Previous closed-loop manifest changed during this run")
 print(json.dumps({"status":manifest["status"],"code_files":len(manifest["code"]),"inputs":len(inputs),"outputs":len(outputs),"reused_anchor_files":len(anchors),"old_manifest_unchanged":True,"manifest_sha256":sha(path)},indent=2))
if __name__=="__main__":main()
