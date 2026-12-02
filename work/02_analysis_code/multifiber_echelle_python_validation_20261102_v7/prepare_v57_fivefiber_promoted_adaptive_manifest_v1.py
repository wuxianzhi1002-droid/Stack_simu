from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path.cwd()
BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
SOURCE=BASE/"v57_primary_na_v3_stratified_selector_v5/candidate_selection_manifest.json"
SCHEDULE=BASE/"v57_fullband_lsf_candidate_schedule_20261103.json"
OUT=BASE/"v57_fivefiber_promoted_adaptive_manifest_prep_v1"
def sha(path:Path)->str:
 h=hashlib.sha256()
 with path.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest().upper()
def main()->None:
 source=json.loads(SOURCE.read_text(encoding="utf-8")); schedule=json.loads(SCHEDULE.read_text(encoding="utf-8"))
 groups=source["selected_groups"]
 byfiber={f:[g for g in groups if int(g["fiber"])==f] for f in range(1,6)}
 if len(groups)!=35 or any(len(byfiber[f])!=7 for f in range(1,6)):
  raise RuntimeError("source v5 selector changed: expected 35 keys, seven per fiber")
 if source.get("missing_edge_coverage") or not source.get("complete_five_fiber_two_edge_coverage"):
  raise RuntimeError("source selector does not include both band edges for all five fibers")
 tasks={}
 for g in groups:
  f=int(g["fiber"]); lam=float(g["wavelength_nm"])
  assigned=sorted(set(int(m) for m in g.get("assigned_orders",[])))
  expanded=sorted({m+d for m in assigned for d in (-1,0,1) if 37<=m+d<=111})
  for m in expanded:
   key=(f,round(lam,9),m)
   row=tasks.setdefault(key,{"fiber":f,"wavelength_nm":key[1],"order":m,"roles":[],"selection_reasons":[],"source_selector_keys":[]})
   for r in g.get("roles",[]):
    if r not in row["roles"]:row["roles"].append(r)
   for r in g.get("selection_reasons",[]):
    if r not in row["selection_reasons"]:row["selection_reasons"].append(r)
   if key not in row["source_selector_keys"]:row["source_selector_keys"].append([f,lam,assigned])
 ordered=sorted(tasks.values(),key=lambda x:(x["fiber"],x["wavelength_nm"],x["order"]))
 source_counts={str(f):{"selected_keys":len(byfiber[f]),"full37_in_source":sum(g["source_mode"]=="full37" for g in byfiber[f]),"sentinel5_promoted_to_full37":sum(g["source_mode"]=="sentinel5" for g in byfiber[f]),"has_200nm":any(float(g["wavelength_nm"])==200.0 for g in byfiber[f]),"has_600nm":any(float(g["wavelength_nm"])==600.0 for g in byfiber[f])} for f in range(1,6)}
 data={"identity":"v57 five-fiber adaptive full-core preparation; no ray tracing executed","task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","source_selector_manifest":str(SOURCE.relative_to(ROOT)).replace("\\","/"),"source_selector_sha256":sha(SOURCE),"schedule_path":str(SCHEDULE.relative_to(ROOT)).replace("\\","/"),"schedule_sha256":sha(SCHEDULE),"source_selector_counts":source_counts,"promoted_source_groups": [{**g,"source_mode":"full37_required","promoted_from":g["source_mode"],"promotion_reason":"sentinel5 is screening-only; all selected handoff keys must use the full 37-node source-area rule"} for g in sorted(groups,key=lambda x:(int(x["fiber"]),float(x["wavelength_nm"])))],"expanded_order_tasks":ordered,"expanded_order_task_count":len(ordered),"refinement_policy":{"core":"37 area-weighted nodes for all tasks; no sentinel accepted as validation","orders":"selected assigned orders plus m-1 and m+1, clipped to 37..111; after full all-order scan, union with any actually in-array orders at the same fiber/wavelength and their neighbors","wavelengths":"preserve v5 endpoint/handoff/low-margin wavelengths; after full all-order completion, add all branch handoff left/mid/right probes and per-fiber lowest corrected-margin points; directly trace independent lambda midpoints for selected critical intervals","angular":"use true nested child direction grid and independent holdout from v4; recompute active-array margins from detector_xy_mm, never read legacy min_edge_margin_px","scope":"finite sampled geometry only; no continuous lambda/NA guarantee, diffraction/efficiencies, fixed extraction FWHM, or physical body occlusion"},"after_full_scan_required":{"input":"new checkpoint-bound immutable snapshot for all 75,375 order samples; bind row prefix SHA, checkpoint SHA, runner/model/source-table/schedule hashes","steps":["verify all five fibers each have 201 wavelength points and all 75 orders per point; classify nonpropagating-order separately from unclassified exceptions","derive any-order masks from per-order/core/direction rows; do not use invalid stored edge-margin fields","join each wavelength to the frozen assigned branch and adjacent assigned orders","select critical handoff, state-change, lowest correct-margin, and independent holdout keys for every fiber","promote every selected key to 37-node direct nested-child and rho=1 boundary/holdout traces"],"unfinished_fibers_in_current_live_scan":"f5 at the observed checkpoint was only through 302 nm; do not represent this preparation manifest as a full-band result"},"status":"PREPARED_ONLY; awaiting completed full 75,375-row all-order scan before final adaptive selection and execution"}
 OUT.mkdir(parents=True,exist_ok=True)
 dest=OUT/"selection_manifest_prep.json"
 if dest.exists():raise RuntimeError(f"refusing to overwrite existing output: {dest}")
 dest.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
 print(json.dumps({"output":str(dest.relative_to(ROOT)).replace("\\","/"),"sha256":sha(dest),"expanded_order_task_count":len(ordered),"source_keys":len(groups),"fibers":source_counts,"status":data["status"]},ensure_ascii=False))
if __name__=="__main__":main()
