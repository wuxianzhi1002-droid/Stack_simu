from pathlib import Path
import json, hashlib, math
ROOT=Path.cwd()
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
SCHED=RES/"v57_fullband_lsf_candidate_schedule_20261103.json"
PILOT=RES/"v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4"
OUT=RES/"v57_f1_1nm_adaptive_refinement_plan_v1"
OUT.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest().upper()
s=json.loads(SCHED.read_text(encoding="utf-8")); summ=json.loads((PILOT/"summary.json").read_text(encoding="utf-8")); cp=json.loads((PILOT/"checkpoint.json").read_text(encoding="utf-8"))
coverage=[json.loads(x) for x in (PILOT/"coverage_by_fiber_wavelength.jsonl").read_text(encoding="utf-8").splitlines()]
if len(coverage)!=401 or [r["wavelength_nm"] for r in coverage]!=[float(x) for x in range(200,601)]:raise SystemExit("pilot coverage grid is not the verified 401-cell sequence")
if cp.get("stage")!="complete" or summ.get("completed_order_samples")!=summ.get("expected_order_samples"):raise SystemExit("pilot is not complete")
if sha(PILOT/"summary.json")!=cp.get("summary_sha256") or sha(PILOT/"coverage_by_fiber_wavelength.jsonl")!=cp.get("coverage_sha256"):raise SystemExit("pilot checkpoint hash binding mismatch")
# Rank transition brackets by the closest directly traced endpoint to the detector boundary.
handoffs=[h for h in s["handoff_transition_probes"] if int(h["fiber"])==1]
def endpoint_margin(h):
 v=[abs(float(p["detector_edge_margin_mm"])) for p in h.get("probes",[]) if p.get("detector_edge_margin_mm") is not None and math.isfinite(float(p["detector_edge_margin_mm"]))]
 return min(v) if v else math.inf
handoffs.sort(key=lambda h:(endpoint_margin(h),float(h["bracket_nm"][0]),int(h["order"])))
priority=handoffs[:24]
# Branch minima use detector coordinates and mm-to-pixel conversion; do not trust legacy margin_px fields.
minima=[r for r in s["lowest_centerline_margins_px"] if int(r["fiber"])==1 and r.get("detector_xy_mm") is not None]
for r in minima:
 xy=r["detector_xy_mm"]
 r["margin_px_recomputed"]=(36.864-max(abs(float(xy[0])),abs(float(xy[1]))))/0.009
minima.sort(key=lambda r:(float(r["margin_px_recomputed"]),int(r["order"]),float(r["wavelength_nm"])))
minima=minima[:15]
selected_keys={}; tasks={}
def add(f,lam,m,reason,bracket=None):
 if not 200<=lam<=600 or not 37<=m<=111:return
 k=(int(f),round(float(lam),6),int(m))
 rec=tasks.setdefault(k,{"fiber":int(f),"wavelength_nm":round(float(lam),6),"order":int(m),"reasons":[],"core_nodes":37,"na_directions":16,"source_mode":"full37","grid_status":"planned_not_executed"})
 if reason not in rec["reasons"]:rec["reasons"].append(reason)
 if bracket is not None:rec.setdefault("brackets_nm",[]).append(list(map(float,bracket)))
# For selected handoffs, refine each 0.25nm bracket to 0.0625nm (5 direct wavelengths), trace assigned transition order and its neighbors.
for h in priority:
 lo,hi=map(float,h["bracket_nm"]); m=int(h["order"]); n=max(1,round((hi-lo)/0.0625))
 for i in range(n+1):
  lam=round(lo+(hi-lo)*i/n,6)
  for order in (m-1,m,m+1):add(1,lam,order,"priority_handoff_0p0625nm",(lo,hi))
# Refine the fifteen smallest schedule branch minima in +/-0.25nm at 0.0625nm, including adjacent orders.
for r in minima:
 lam0=float(r["wavelength_nm"]);m=int(r["order"]);lo=max(200.,lam0-.25);hi=min(600.,lam0+.25);n=round((hi-lo)/.0625)
 for i in range(n+1):
  lam=round(lo+(hi-lo)*i/n,6)
  for order in (m-1,m,m+1):add(1,lam,order,"top15_corrected_centerline_margin_0p0625nm",(lo,hi))
# Explicit spectral endpoints and their schedule-assigned orders plus adjacent orders.
for lam in (200.,600.):
 r=next(x for x in coverage if float(x["wavelength_nm"])==lam)
 for m in r["assigned_orders"]:
  for order in (int(m)-1,int(m),int(m)+1):add(1,lam,order,"band_endpoint_anchor")
ordered=sorted(tasks.values(),key=lambda x:(x["wavelength_nm"],x["order"]))
plan={"status":"f1_adaptive_geometry_refinement_plan_ready_not_run","purpose":"Refine selected f1 band/order transition and edge-risk points after verified 1nm finite-grid pilot; no full five-fiber acceptance claim.","sources":{"schedule_path":str(SCHED.relative_to(ROOT)).replace("\\","/"),"schedule_sha256":sha(SCHED),"pilot_summary_path":str((PILOT/"summary.json").relative_to(ROOT)).replace("\\","/"),"pilot_summary_sha256":sha(PILOT/"summary.json"),"pilot_checkpoint_path":str((PILOT/"checkpoint.json").relative_to(ROOT)).replace("\\","/"),"pilot_checkpoint_sha256":sha(PILOT/"checkpoint.json"),"pilot_coverage_path":str((PILOT/"coverage_by_fiber_wavelength.jsonl").relative_to(ROOT)).replace("\\","/"),"pilot_coverage_sha256":sha(PILOT/"coverage_by_fiber_wavelength.jsonl")},"pilot_scope":{"fiber":1,"wavelength_nm":[200,600,1],"core_nodes":37,"angular_directions":16,"assigned_and_expanded_min_union_fraction":1.0,"interpretation":"Finite geometry screen only; candidate/risk order union; no continuous angular/wavelength bound, no mechanical bodies or diffraction efficiencies."},"selection":{"f1_handoff_brackets_available":len(handoffs),"priority_handoff_brackets":len(priority),"ranking":"ascending minimum absolute directly sampled endpoint detector_edge_margin_mm; no legacy edge_margin_px used","top15_branch_minima":[{"fiber":1,"order":int(r["order"]),"wavelength_nm":float(r["wavelength_nm"]),"recomputed_margin_px":float(r["margin_px_recomputed"]),"detector_xy_mm":r.get("detector_xy_mm"),"detector_edge_margin_mm":r.get("detector_edge_margin_mm")} for r in minima],"refinement_grid":"0.0625nm direct wavelength spacing across selected 0.25nm handoff brackets and +/-0.25nm around top 15 branch minima; add each target order and m±1; 37 full-core nodes ×16 directions."},"counts":{"priority_handoffs":len(priority),"planned_unique_fiber_lambda_order_tasks":len(ordered),"all_f1_handoff_brackets_deferred":len(handoffs)-len(priority)},"priority_handoff_list":[{"order":int(h["order"]),"bracket_nm":h["bracket_nm"],"closest_endpoint_abs_margin_mm":endpoint_margin(h),"left_right":[{"wavelength_nm":p["wavelength_nm"],"inside":p.get("inside_active_array"),"edge_margin_mm":p.get("detector_edge_margin_mm")} for p in h["probes"] if p.get("role") in ("left","right")]} for h in priority],"tasks":ordered,"limitations":["Plan only; no adaptive traces executed yet.","f1 only, based on 1nm pilot and schedule centerline geometry; must be promoted into five-fiber full37 adaptive verification.","Selection uses corrected detector XY edge margin in mm converted by 0.009 mm/pixel where XY exists; it is not a continuous-domain error bound.","Geometry acceptance remains conditional on assigned-order efficiency and missing mechanical bodies; FWHM/W90 extraction is separate."]}
out=OUT/"selection_manifest.json";out.write_text(json.dumps(plan,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps({"manifest":str(out.relative_to(ROOT)).replace("\\","/"),"sha256":sha(out),"counts":plan["counts"],"top_minima":plan["selection"]["top15_branch_minima"][:3]},ensure_ascii=False,indent=2))
