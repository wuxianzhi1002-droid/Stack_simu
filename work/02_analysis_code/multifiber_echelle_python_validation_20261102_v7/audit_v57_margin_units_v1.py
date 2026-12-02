from __future__ import annotations
from pathlib import Path
import json,hashlib,math
ROOT=Path.cwd(); RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"; CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"
INPUTS={"v1":RES/"v57_primary_na_handoff_angular_refine_v1/groups.jsonl","v2":RES/"v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl","v3_pilot":RES/"v57_primary_na_local_nested_v3/groups.jsonl"}
OUT=RES/"v57_margin_units_audit_v1";OUT.mkdir(parents=True,exist_ok=True); HALF=36.864;PITCH_MM=.009

def sha_bytes(b):return hashlib.sha256(b).hexdigest().upper()
def edge(r):
 xy=r.get("detector_xy_mm")
 if not xy:return None
 mm=HALF-max(abs(float(xy[0])),abs(float(xy[1])))
 return {"margin_mm":mm,"margin_px_correct":mm/PITCH_MM,"state_from_xy":"in_array" if mm>=0 else "outside_array","old_px":r.get("edge_margin_px"),"old_over_correct":(r.get("edge_margin_px")/(mm/PITCH_MM)) if mm else None}
def snapshot_lines(path):
 size=path.stat().st_size; h=hashlib.sha256(); count=0
 with path.open("rb") as f:
  while f.tell()<size:
   raw=f.readline()
   if not raw:break
   if f.tell()>size:break
   h.update(raw);count+=1
   yield raw.decode("utf-8")
 return

def audit_v1v2(name,path):
 if not path.exists():return {"scan":name,"exists":False}
 input_size=path.stat().st_size; groupout=OUT/f"{name}_corrected_groups.jsonl"; totals={"groups":0,"rays":0,"no_detector_xy":0,"state_xy_mismatches":0,"old_scale_ratio_count":0,"old_scale_ratio_bad":0,"union_gaps_interior":0,"union_gaps_rho1":0}; global_mins=[]; union_fracs=[]
 # Capture a fixed prefix so active writers cannot make the audited input ambiguous.
 digest=hashlib.sha256(); rows=0
 with path.open("rb") as f,groupout.open("w",encoding="utf-8") as o:
  while f.tell()<input_size:
   raw=f.readline()
   if not raw or f.tell()>input_size:break
   digest.update(raw); d=json.loads(raw); rows+=1; total={"key":d.get("key"),"role":d.get("roles"),"grids":{}}
   assigned=[q for q in d["nodes"][0]["orders"] if q.get("assigned_schedule_order")]
   for field in ("interior_results","boundary_results"):
    n=len(assigned[0][field]) if assigned else 0; union=[]; margin_best=[]; raw_ratios=[]; mism=0; noxy=0
    for i in range(n):
     ray=[];best=None;hit=False
     for order in assigned:
      r=order[field][i];e=edge(r)
      if e:
       hit=True;state_ok=(r["state"]==e["state_from_xy"]);mism+=not state_ok
       val=e["margin_px_correct"];best=val if best is None else max(best,val)
       if e["old_px"] is not None and e["margin_mm"]!=0:
        raw_ratios.append(e["old_over_correct"])
      ray.append(r["state"]=="in_array")
     if not hit:noxy+=1
     union.append(any(ray));margin_best.append(best)
    frac=sum(union)/len(union) if union else None; valid=[x for x in margin_best if x is not None]
    fieldname="interior" if field=="interior_results" else "rho1_boundary"
    total["grids"][fieldname]={"sample_count":n,"candidate_union_fraction":frac,"min_best_order_margin_px_correct":min(valid) if valid else None,"max_best_order_margin_px_correct":max(valid) if valid else None,"rays_without_detector_intersection":noxy,"state_vs_xy_mismatches":mism,"old_to_correct_scale_median":sorted(raw_ratios)[len(raw_ratios)//2] if raw_ratios else None}
    totals["rays"]+=n;totals["no_detector_xy"]+=noxy;totals["state_xy_mismatches"]+=mism;totals["old_scale_ratio_count"]+=len(raw_ratios);totals["old_scale_ratio_bad"]+=sum(abs(x-1000)>1e-6 for x in raw_ratios)
    if valid:global_mins.extend(valid)
    if frac is not None:
     union_fracs.append(frac)
     if frac<1 and fieldname=="interior":totals["union_gaps_interior"]+=1
     if frac<1 and fieldname=="rho1_boundary":totals["union_gaps_rho1"]+=1
   totals["groups"]+=1;o.write(json.dumps(total,separators=(",",":"))+"\n")
 return {"scan":name,"input_path":str(path.relative_to(ROOT)),"input_bytes_snapshot":input_size,"input_prefix_sha256":digest.hexdigest().upper(),"groups_read":rows,"groups_output":str(groupout.relative_to(ROOT)),"summary":totals,"min_corrected_best_order_margin_px":min(global_mins) if global_mins else None,"min_union_fraction":min(union_fracs) if union_fracs else None}

def audit_v3(path):
 if not path.exists():return {"scan":"v3_pilot","exists":False}
 points=json.loads((RES/"v57_primary_na_local_nested_v3/sampling_points.json").read_text(encoding="utf-8"));data=[];prefix_size=path.stat().st_size;digest=hashlib.sha256();groups=0;state_mismatch=0;rat=[];pair_totals={k:{"n":0,"state_changes":0,"delta_px_min":None,"delta_px_max":None,"max_abs_delta_px":0.0} for k in ("v1_parent","v2_parent","rho1_v1_parent","rho1_v2_parent")}
 with path.open("rb") as f:
  while f.tell()<prefix_size:
   raw=f.readline()
   if not raw or f.tell()>prefix_size:break
   digest.update(raw);r=json.loads(raw);groups+=1;summary={"key":r["key"],"selection_reason":r.get("selection_reason"),"grids":{}}
   for n in r["node_results"]:
    for o in n["orders"]:
     if not o["assigned_schedule_order"]:continue
     # Recompute parent/child delta directly from common detector coordinates (ignore old px fields).
     cmap={(round(q["u"],12),round(q["phi_deg"]%360,8)):x for q,x in zip(points["nested_child"],o["samples"]["nested_child"])}
     bmap={round(q["phi_deg"]%360,8):x for q,x in zip(points["rho1_child"],o["samples"]["rho1_child"])}
     for parent_grid,child_grid in (("v1_parent","nested_child"),("v2_parent","nested_child"),("rho1_v1_parent","rho1_child"),("rho1_v2_parent","rho1_child")):
      for q,x in zip(points[parent_grid],o["samples"][parent_grid]):
       cx=bmap[round(q["phi_deg"]%360,8)] if parent_grid.startswith("rho1_") else cmap[(round(q["u"],12),round(q["phi_deg"]%360,8))]
       ex=edge(x);ec=edge(cx)
       if ex and ec:
        dd=ec["margin_px_correct"]-ex["margin_px_correct"];z=pair_totals[parent_grid];z["n"]+=1;z["state_changes"]+=x["state"]!=cx["state"];z["delta_px_min"]=dd if z["delta_px_min"] is None else min(z["delta_px_min"],dd);z["delta_px_max"]=dd if z["delta_px_max"] is None else max(z["delta_px_max"],dd);z["max_abs_delta_px"]=max(z["max_abs_delta_px"],abs(dd))
     for grid in ("v1_parent","v2_parent","nested_child","independent_holdout","rho1_v1_parent","rho1_v2_parent","rho1_child"):
      entries=o["samples"][grid]; margins=[];accepted=0;mis=0
      for q,x in zip(points[grid],entries):
       e=edge(x)
       if e:
        margins.append(e["margin_px_correct"]);mis+=(x["state"]!=e["state_from_xy"])
        if e["old_px"] is not None and e["margin_mm"]!=0:rat.append(e["old_over_correct"])
       accepted+=x["state"]=="in_array"
      g=summary["grids"].setdefault(grid,{"rays":0,"accepted":0,"weight_total":0.0,"weight_accepted":0.0,"min_margin_px_correct":None,"max_margin_px_correct":None,"state_xy_mismatches":0})
      g["rays"]+=len(entries);g["accepted"]+=accepted;g["state_xy_mismatches"]+=mis
      for q,x in zip(points[grid],entries):
       wt=float(q.get("area_weight",0.0));g["weight_total"]+=wt;g["weight_accepted"]+=wt*(x["state"]=="in_array")
      if margins:
       lo=min(margins);hi=max(margins);g["min_margin_px_correct"]=lo if g["min_margin_px_correct"] is None else min(g["min_margin_px_correct"],lo);g["max_margin_px_correct"]=hi if g["max_margin_px_correct"] is None else max(g["max_margin_px_correct"],hi)

   summary["grids"]={k:{**v,"accept_fraction":v["accepted"]/v["rays"] if v["rays"] else None,"weighted_accept_fraction":v["weight_accepted"]/v["weight_total"] if v["weight_total"] else None} for k,v in summary["grids"].items()};data.append(summary)
 return {"scan":"v3_pilot","input_path":str(path.relative_to(ROOT)),"input_bytes_snapshot":prefix_size,"input_prefix_sha256":digest.hexdigest().upper(),"groups_read":groups,"group_summaries":data,"parent_child_recomputed_from_xy":pair_totals,"old_to_correct_scale_median":sorted(rat)[len(rat)//2] if rat else None}

def main():
 reports=[]
 for n in ("v1","v2"):reports.append(audit_v1v2(n,INPUTS[n]))
 v3=audit_v3(INPUTS["v3_pilot"]);reports.append(v3)
 out={"identity":"derive detector-edge margin from saved detector_xy_mm and reaggregate independently","pixel_pitch_mm":PITCH_MM,"detector_half_width_mm":HALF,"formula":"margin_mm=36.864-max(abs(x_mm),abs(y_mm)); margin_px=margin_mm/0.009mm","old_formula":"margin_mm*1000/0.009mm (1000x error)","coordinate_scale_review":{"trace_lambda_nm_to_um":"lam_nm/1000 is intentional; trace_path expects micrometres","sensor_xy_mm":"reported in local mm; half-width is mm","pixel_pitch":"9um=0.009mm","finding":"in the scanned v1/v2/v3 code, only edge_margin_px had the extra x1000; optical ray states/signs are unchanged"},"reports":reports}
 p=OUT/"summary.json";p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"summary":str(p.relative_to(ROOT)),"sha256":hashlib.sha256(p.read_bytes()).hexdigest().upper(),"reports":[(x.get("scan"),x.get("groups_read"),x.get("summary")) for x in reports]},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
