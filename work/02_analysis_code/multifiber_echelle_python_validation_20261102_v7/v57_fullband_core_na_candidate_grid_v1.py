from __future__ import annotations
import json,hashlib,time,sys,os
from pathlib import Path
import numpy as np
ROOT=Path.cwd();CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7";RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7";sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
SCHED=RES/"v57_fullband_lsf_candidate_schedule_20261103.json";TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json";S=json.loads(SCHED.read_text(encoding="utf-8"));NODES=json.loads(TAB.read_text(encoding="utf-8"))["nodes"];OUT=RES/"v57_fullband_core_na_candidate_grid_v1";OUT.mkdir(parents=True,exist_ok=True)
DET=w.SURF["Fixed_8192_detector"];HALF=36.864;PITCH=.009;PRIMARY=.00625;FIBERS=range(1,6);ORDERS=set(range(37,112));BYF={f:sorted([x for x in NODES if int(x["fiber"])==f],key=lambda x:int(x["node"])) for f in FIBERS};SEG={f:[x for x in S["branch_segment_minima"] if int(x["fiber"])==f] for f in FIBERS}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def candidates(f,lam):return sorted({int(x["order"]) for x in SEG[f] if float(x["segment_nm"][0])-1e-8<=lam<=float(x["segment_nm"][1])+1e-8})
def margin_ap(local,s):
 a=s["aperture"];v=np.asarray(local[:2],float)-np.array([a.get("dx",0),a.get("dy",0)])
 if a["type"]=="circle":return float(a["radius"]-np.linalg.norm(v))
 return float(np.min(np.asarray(a["half"],float)-np.abs(v)))
def trace(origin,d,lam,m):
 try:q=w.trace_path(origin,d,lam/1000.,m)
 except Exception as e:return "exception",None,None,"exception"
 if q["status"]!="ok":
  mar=margin_ap(q["local"],w.SURF[q["at"]]) if q.get("at") in w.SURF and q.get("local") is not None else None
  return str(q["status"]),None,mar,str(q.get("at"))
 den=float(DET["R"][:,2]@q["direction"])
 if abs(den)<1e-12:return "parallel_detector",None,None,"detector_plane"
 t=float((DET["P"]-q["p"])@DET["R"][:,2]/den)
 if t<=0:return "behind_detector",None,None,"detector_plane"
 xy=(DET["R"].T@(q["p"]+t*q["direction"]-DET["P"]))[:2];em=HALF-max(abs(xy[0]),abs(xy[1]));ap=[margin_ap(h["local"],w.SURF[h["surface"]]) for h in q["hits"]]
 return ("in_array" if em>=0 else "outside_array"),float(em*1000/PITCH),min(ap),("active_detector_edge" if em<0 else "")
# 201-point 2 nm full-band grid. Candidate orders are read only from the stored schedule branch intervals.
lamgrid=[float(x) for x in np.arange(200.,600.0001,2.)];tasks=[]
for f in FIBERS:
 for lam in lamgrid:
  for m in candidates(f,lam):tasks.append((f,lam,m))
DIRS,DW=w.angle_rule(2,8,PRIMARY);N=16;CP=OUT/"checkpoint.json";ROWS=OUT/"order_samples.jsonl";rows=[];done=set();meta={"identity":"200-600nm 2nm grid full-core plus NA branch-candidate geometric screen; not P4 condition A or B","candidate_schedule_sha256":sha(SCHED),"source_table_sha256":sha(TAB),"trace_code_sha256":sha(CODE/"wavefront_huygens_pilot.py"),"runner_sha256":sha(__file__),"wavelength_grid_nm":lamgrid,"primary_na":PRIMARY,"angular_rule":"angle_rule nr2 nphi8, 16 equal-solid-angle direction-cosine cells, interior points","source_nodes":"v60 complete 37-node fiber core with table area weights","order_rule":"all branch-segment candidate orders whose interval contains lambda; geometric candidate union only, not a physical ideal-order assignment or P4 condition A","mechanical_bodies":"BODIES={} in trace model; clear apertures plus 8192x9um detector only","p4_condition_a_or_b":"not implemented: no frozen independent-calibration ideal-order assignment, and no all-reachable-order nonzero efficiency/weight map"}
if CP.exists():
 old=json.loads(CP.read_text(encoding="utf-8"))
 if old.get("metadata",{}).get("runner_sha256")!=meta["runner_sha256"]:raise RuntimeError("checkpoint runner hash mismatch; use a new output directory")
 if ROWS.exists():
  with ROWS.open("r",encoding="utf-8") as fh:
   for line in fh:
    try:rows.append(json.loads(line))
    except json.JSONDecodeError:continue
  done={(int(r["fiber"]),float(r["wavelength_nm"]),int(r["order"])) for r in rows}
else:
 tmp=CP.with_suffix(".json.tmp");tmp.write_text(json.dumps({"metadata":meta,"stage":"initialized","completed_order_samples":0,"total_order_samples":len(tasks),"completed_ray_traces":0},indent=2,ensure_ascii=False)+"\n",encoding="utf-8");os.replace(tmp,CP)
t0=time.time()
for ix,key in enumerate(tasks):
 f,lam,m=key
 if key in done:continue
 node_rows=[]
 for src in BYF[f]:
  origin=np.array([float(src["field_x_mm"]),float(src["field_y_mm"]),0.]);mask=0;edge=[];loss={}
  for j,d in enumerate(DIRS):
   state,margin,apm,loss_at=trace(origin,d,lam,m)
   if state=="in_array":mask|=(1<<j)
   if margin is not None:edge.append(margin)
   loss[loss_at]=loss.get(loss_at,0)+1
  node_rows.append({"node":int(src["node"]),"area_weight":float(src["area_weight"]),"accepted_direction_mask_hex":format(mask,"04X"),"accepted_directions":int(mask.bit_count()),"n_directions":N,"min_edge_margin_px":min(edge) if edge else None,"first_loss_counts":loss})
 row={"fiber":f,"wavelength_nm":lam,"order":m,"candidate_schedule_order":True,"nodes":node_rows};rows.append(row)
 with ROWS.open("a",encoding="utf-8") as fh:fh.write(json.dumps(row,ensure_ascii=False)+"\n");fh.flush()
 if len(rows)%10==0:
  tmp=CP.with_suffix(".json.tmp");tmp.write_text(json.dumps({"metadata":meta,"stage":"fullband_core_na_grid","completed_order_samples":len(rows),"total_order_samples":len(tasks),"completed_ray_traces":len(rows)*37*N,"estimated_ray_traces":len(tasks)*37*N,"order_samples_sha256":sha(ROWS),"elapsed_s":time.time()-t0},indent=2,ensure_ascii=False)+"\n",encoding="utf-8");os.replace(tmp,CP)
  print(json.dumps({"samples":len(rows),"total":len(tasks),"rays":len(rows)*37*N,"current":{"fiber":f,"lambda":lam,"order":m}},ensure_ascii=False),flush=True)
# Combine scheduled orders only as a best-case geometric union for the same source node and sampled NA direction.
byfl={}
for r in rows:byfl.setdefault((r["fiber"],r["wavelength_nm"]),[]).append(r)
coverage=[]
for (f,lam),rr in sorted(byfl.items()):
 node_maps={}
 for r in rr:
  for nr in r["nodes"]:node_maps.setdefault(nr["node"],{"weight":nr["area_weight"],"order_masks":[]})["order_masks"].append((r["order"],int(nr["accepted_direction_mask_hex"],16)))
 den=sum(x["weight"] for x in node_maps.values())*N;got=0.;minmargin=None;nodecov=[]
 for node,x in sorted(node_maps.items()):
  mask=0
  for order,om in x["order_masks"]:mask|=om
  c=mask.bit_count();got+=x["weight"]*c;nodecov.append({"node":node,"weight":x["weight"],"union_mask_hex":format(mask,"04X"),"accepted_directions":c,"n_directions":N})
  mm=[nr["min_edge_margin_px"] for r in rr for nr in r["nodes"] if nr["node"]==node and nr["min_edge_margin_px"] is not None]
  if mm:minmargin=min(mm) if minmargin is None else min(minmargin,min(mm))
 coverage.append({"fiber":f,"wavelength_nm":lam,"candidate_orders":sorted(r["order"] for r in rr),"n_source_nodes":len(node_maps),"area_weighted_joint_order_accept_fraction":got/den if den else None,"all_sampled_core_na_directions_inside_any_candidate_order":bool(den and abs(got/den-1.)<1e-12),"minimum_edge_margin_px_over_orders":minmargin,"node_coverage":nodecov})
raw={"metadata":meta,"order_sample_count":len(rows),"ray_trace_count":len(rows)*37*N,"per_order_core_na_jsonl":str(ROWS.relative_to(ROOT)),"per_order_core_na_jsonl_sha256":sha(ROWS),"scheduled_order_geometry_union":coverage,"status":"FINITE 2nm BRANCH-CANDIDATE GEOMETRY SCREEN ONLY; not P4 condition A or condition B; exact fullcore area stencil but only 16 sampled NA directions; no efficiency, physical order coupling, diffraction, extraction, or housing solids"}
(OUT/"fullband_core_na.json").write_text(json.dumps(raw,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");summary={"metadata":meta,"order_sample_count":len(rows),"ray_trace_count":raw["ray_trace_count"],"fiber_wavelength_points":len(coverage),"sampled_coverage_gaps":sum(not x["all_sampled_core_na_directions_inside_any_candidate_order"] for x in coverage),"minimum_candidate_union_fraction":min((x["area_weighted_joint_order_accept_fraction"] for x in coverage if x["area_weighted_joint_order_accept_fraction"] is not None),default=None),"status":raw["status"]};(OUT/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");tmp=CP.with_suffix(".json.tmp");tmp.write_text(json.dumps({"metadata":meta,"stage":"complete","completed_order_samples":len(rows),"total_order_samples":len(tasks),"completed_ray_traces":raw["ray_trace_count"],"order_samples_sha256":sha(ROWS),"summary_sha256":sha(OUT/"summary.json"),"elapsed_s":time.time()-t0},indent=2,ensure_ascii=False)+"\n",encoding="utf-8");os.replace(tmp,CP);print(json.dumps({"output":str(OUT),"order_samples":len(rows),"rays":raw["ray_trace_count"],"fiber_lambda_points":len(coverage),"sampled_gaps":summary["sampled_coverage_gaps"],"summary_sha256":sha(OUT/"summary.json")},ensure_ascii=False),flush=True)
