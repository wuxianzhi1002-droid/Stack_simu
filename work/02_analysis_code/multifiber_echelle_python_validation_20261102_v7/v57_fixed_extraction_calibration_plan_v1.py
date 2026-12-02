from pathlib import Path
import json, hashlib
ROOT=Path.cwd(); BASE=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
SCHED=BASE/"v57_fullband_lsf_candidate_schedule_20261103.json"; OUT=BASE/"v57_fixed_extraction_calibration_plan_v1"; OUT.mkdir(parents=True,exist_ok=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
d=json.loads(SCHED.read_text(encoding="utf-8")); segments=d["branch_segment_minima"]; handoffs=d["coalesced_handoff_windows"]
nominal=[]
for f in range(1,6):
 for lam in (200.,300.,400.,500.,600.):
  orders=sorted({int(x["order"]) for x in segments if int(x["fiber"])==f and float(x["segment_nm"][0])-1e-9<=lam<=float(x["segment_nm"][1])+1e-9})
  nominal.append({"fiber":f,"wavelength_nm":lam,"active_segment_orders":orders,"role":"nominal_calibration","needs_resolution":not bool(orders)})
cal=[];hold=[]
for i,h in enumerate(handoffs):
 f=int(h["fiber"]); lo,hi=map(float,h["bracket_nm"]); orders=sorted(map(int,h.get("orders_changing",[])))
 for m in orders:
  cal.append({"fiber":f,"order":m,"wavelength_nm":lo,"role":"handoff_left_calibration","handoff_id":i,"bracket_nm":[lo,hi]})
  cal.append({"fiber":f,"order":m,"wavelength_nm":hi,"role":"handoff_right_calibration","handoff_id":i,"bracket_nm":[lo,hi]})
  hold.append({"fiber":f,"order":m,"wavelength_nm":(lo+hi)/2,"role":"handoff_midpoint_holdout","handoff_id":i,"bracket_nm":[lo,hi]})
for f in range(1,6):
 for lo,hi in ((200.,300.),(300.,400.),(400.,500.),(500.,600.)):
  lam=(lo+hi)/2
  orders=sorted({int(x["order"]) for x in segments if int(x["fiber"])==f and float(x["segment_nm"][0])-1e-9<=lam<=float(x["segment_nm"][1])+1e-9})
  for m in orders: hold.append({"fiber":f,"order":m,"wavelength_nm":lam,"role":"nominal_interval_midpoint_holdout","nominal_interval_nm":[lo,hi]})
manifest={"identity":"v57 fixed rectangular cross-dispersion extraction calibration/holdout plan; geometry-only target list","task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","schedule_path":str(SCHED.relative_to(ROOT)).replace("\\","/"),"schedule_sha256":sha(SCHED),"schedule_embedded_input_sha256":d.get("input_sha256"),"taskbook_rule":"candidate engineering rule from physics_and_signal_definition.md: fixed per-fiber/order cross-dispersion stripe, W from calibration-set 90% enclosed energy, frozen map/window; held-out midpoints and transition boundaries","nominal_calibration_points":nominal,"nominal_points_count":len(nominal),"handoff_side_calibration_points":cal,"handoff_side_points_count":len(cal),"independent_holdouts":hold,"holdout_count":len(hold),"response_sampling_batches":{"screening":"37 equal-area core nodes; pixel-integrated 2D response; pupil/phase and ROI at coarse level; used only to identify capture/window and worst candidates","convergence":"repeat fixed same points with independent pupil radial/azimuth refinement, pixel subpixel refinement, and increasing fixed ROI until propagated width W and extracted FWHM satisfy taskbook tolerance; do not normalize away cropped power","validation":"freeze per-branch W and pixel-to-wavelength map from calibration set only; evaluate independent nominal interval midpoints and every handoff midpoint without retuning; then refine worst width/residual/coverage point"},"limitations":["plan only; no response data synthesized by this file","coalesced handoff samples are the schedule's finite 0.25nm brackets, not a continuous wavelength/angle proof","efficiency, diffraction-order weighting and physical-body obstruction remain external/unknown"]}
out=OUT/"manifest.json";out.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"output":str(out.relative_to(ROOT)),"sha256":sha(out),"nominal":len(nominal),"handoff_sides":len(cal),"holdouts":len(hold)}))

