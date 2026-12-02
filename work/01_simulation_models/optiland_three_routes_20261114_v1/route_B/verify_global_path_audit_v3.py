from __future__ import annotations
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4]; HERE=ROOT/"work/01_simulation_models/optiland_three_routes_20261114_v1/route_B"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 summary=json.loads((HERE/"results/global_path_audit_summary_v2.json").read_text(encoding="utf-8")); overlay_dir=HERE/"results/collision_overlays_v2"; files=sorted((HERE/"raw").glob("routeB_wide_*_m*_wl*_v2.npz")); result={"task_id":"TASK_OPTILAND_THREE_ROUTES_20261114_01_B","source_audit":"global_path_audit_summary_v2.json","raw_file_count":len(files),"overlay_file_count":0,"raw_hash_mismatches":[],"overlay_raw_mismatches":[],"overlay_stage_errors":0,"overlay_previous_column_errors":0,"overlay_raw_weight_errors":0,"zero_loss_raws":0,"first_loss_ray_condition_by_stage":{},"first_loss_reasons_from_overlay":{},"ccd_after_overlay_weight_by_channel_fiber":{ch:[0.0]*5 for ch in ("UV","MID","RED")},"d1_d2_weight_identity_max_abs":0.0,"d2_legacy_field_mismatches":0,"method_limitations":["The v2 per-object unique_ray_condition_hits_by_obstruction is invalid: its mask accumulator was reset per raw and only the last raw was aggregated.","The v2 first_loss_reasons labels are not a reliable nearest-object attribution within a segment because hit objects were visited in a fixed enumeration order; use only stage-level unique first-loss counts.","surface_hit_events are segment/ray hit events, not unique ray histories; they include separate front/back splitter-plane hits where applicable."]}
 if len(files)!=1628: raise RuntimeError(f"expected 1628 native v2 raws; got {len(files)}")
 for path in files:
  z=np.load(path,allow_pickle=False); ch=str(z["channel"].item());fid=np.asarray(z["fiber_id"]);wg=np.asarray(z["weight_by_surface"],float);ins=np.asarray(z["ccd_inside"],bool);n=len(fid);maskpath=overlay_dir/(path.stem+"_overlay_v2.npz")
  if not maskpath.exists():
   result["zero_loss_raws"]+=1;stage=np.full(n,99,np.int8);wc=wg
  else:
   result["overlay_file_count"]+=1;q=np.load(maskpath,allow_pickle=False);stage=np.asarray(q["first_loss_stage"],np.int8);before=np.asarray(q["weight_by_surface_before"],float);wc=np.asarray(q["weight_by_surface_after"],float)
   if str(q["raw_file"].item())!=path.name or str(q["raw_sha256"].item())!=sha(path): result["overlay_raw_mismatches"].append(path.name)
   if not np.array_equal(before,wg): result["overlay_raw_weight_errors"]+=int(np.count_nonzero(before!=wg))
   for k in range(6):
    sel=stage==k
    if np.any(sel):
     result["overlay_stage_errors"]+=int(np.count_nonzero(wc[sel,k:]!=0))
     result["overlay_previous_column_errors"]+=int(np.count_nonzero(wc[sel,:k]!=wg[sel,:k]))
   if np.any((stage!=99)&((stage<0)|(stage>5))): raise RuntimeError("invalid loss stage")
  for k in np.unique(stage):
   if k<99: result["first_loss_ray_condition_by_stage"][str(int(k))]=result["first_loss_ray_condition_by_stage"].get(str(int(k)),0)+int(np.sum(stage==k))
  for f in range(1,6): result["ccd_after_overlay_weight_by_channel_fiber"][ch][f-1]+=float(np.sum(wc[fid==f,-1]*ins[fid==f]))
  frac=float(z["route_nominal_split_fraction"]);w0=np.asarray(z["route_input_weight_full_NA"],float);d1=np.asarray(z["splitter_D1_alive"],bool);d2=np.asarray(z["splitter_D2_alive"],bool);gate=d2 if ch in ("MID","RED") else np.ones_like(d2);expected=w0*frac*d1*gate;err=float(np.max(np.abs(wg[:,0]-expected)));result["d1_d2_weight_identity_max_abs"]=max(result["d1_d2_weight_identity_max_abs"],err)
  if "weight_after_D2" in z.files and ch=="MID":
   legacy=np.asarray(z["weight_after_D2"],float);proper=w0*frac*d1*d2;result["d2_legacy_field_mismatches"]+=int(np.count_nonzero(legacy!=proper))
 result["all_stage_masks_valid"]=result["overlay_stage_errors"]==0 and result["overlay_previous_column_errors"]==0 and result["overlay_raw_weight_errors"]==0 and not result["overlay_raw_mismatches"]
 result["first_loss_ray_condition_total"]=sum(result["first_loss_ray_condition_by_stage"].values())
 result["audit_event_counts_not_unique"]=summary.get("surface_hit_events",{})
 result["surface_hit_event_total"]=sum(summary.get("surface_hit_events",{}).values())
 result["ccd_outputs_zero_after_overlay"]=all(abs(v)<1e-12 for a in result["ccd_after_overlay_weight_by_channel_fiber"].values() for v in a)
 result["native_surface_controls"]=summary.get("native_surface_controls")
 result["summary_v2_stage_totals_match_readback"]=result["first_loss_ray_condition_by_stage"]==summary.get("first_loss_ray_conditions_by_stage",{})
 result["result_level"]="read-only audit of saved rays and corrected masks; no ray trace rerun"
 out=HERE/"results/global_path_audit_verification_v3.json";out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in result.items() if k not in ("audit_event_counts_not_unique",)},ensure_ascii=False,indent=2))
 if not result["all_stage_masks_valid"] or not result["summary_v2_stage_totals_match_readback"] or result["d1_d2_weight_identity_max_abs"]>1e-12: raise SystemExit(1)
if __name__=="__main__": main()
