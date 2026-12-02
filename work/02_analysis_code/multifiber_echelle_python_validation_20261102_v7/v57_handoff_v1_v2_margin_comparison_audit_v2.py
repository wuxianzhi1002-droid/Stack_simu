from __future__ import annotations
import json,hashlib,math
from pathlib import Path
ROOT=Path.cwd(); CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"; RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
V1=RES/"v57_primary_na_handoff_angular_refine_v1/groups.jsonl"; V2=RES/"v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl"; OUT=RES/"v57_handoff_v1_v2_margin_comparison_audit_v2"; OUT.mkdir(parents=True,exist_ok=True)
HALF_MM=36.864; PITCH_MM=.009; SENT={1,19,21,22,37}
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(8*1024*1024),b""):h.update(b)
 return h.hexdigest().upper()
def key(r):return (int(r["fiber"]),round(float(r["wavelength_nm"]),9))
def mpx(x):
 xy=x.get("detector_xy_mm")
 return None if xy is None else (HALF_MM-max(abs(float(xy[0])),abs(float(xy[1]))))/PITCH_MM
def assigned(row):return [int(m) for m,v in row["candidate_order_assignments"].items() if v]
def metrics(row,only_sentinels=False):
 orders=assigned(row);nodes=[n for n in row["nodes"] if not only_sentinels or int(n["node"]) in SENT];per={};unions={}
 for grid,n in [("interior",int(row["interior_direction_count"])),("rho1",int(row["boundary_direction_count"]))]:
  rk="interior_results" if grid=="interior" else "boundary_results";acc=tot=nohit=0;bestm=[];pergrid={}
  for m in orders:
   aa=tt=nh=0;mm=[]
   for node in nodes:
    o=next((z for z in node["orders"] if int(z["order"])==m),None)
    if o is None:continue
    for r in o[rk]:
     tt+=1;v=mpx(r);aa+=int(r.get("state")=="in_array")
     if v is None:nh+=1
     else:mm.append(v)
   pergrid[m]={"accepted":aa,"total":tt,"fraction":aa/tt if tt else None,"min_margin_px":min(mm) if mm else None,"no_detector_intersection":nh}
  for node in nodes:
   rows={int(o["order"]):o[rk] for o in node["orders"] if int(o["order"]) in orders}
   if not rows:continue
   for i in range(n):
    tot+=1;rs=[rows[m][i] for m in orders if m in rows];acc+=int(any(x.get("state")=="in_array" for x in rs));vals=[mpx(x) for x in rs];vals=[v for v in vals if v is not None]
    if vals:bestm.append(max(vals))
    else:nohit+=1
  unions[grid]={"accepted":acc,"total":tot,"fraction":acc/tot if tot else None,"min_best_order_margin_px":min(bestm) if bestm else None,"no_detector_intersection":nohit};per[grid]=pergrid
 return {"fiber":int(row["fiber"]),"wavelength_nm":float(row["wavelength_nm"]),"source_mode":row["source_mode"],"assigned_orders":orders,"n_nodes_compared":len(nodes),"candidate_union":unions,"per_order":per}
def boundary(row):
 out={}
 for node in row["nodes"]:
  nid=int(node["node"])
  if nid not in SENT:continue
  out[nid]={}
  for o in node["orders"]:
   m=int(o["order"])
   if m in assigned(row):out[nid][m]=[{"state":x.get("state"),"margin_px_corrected":mpx(x),"xy":x.get("detector_xy_mm")} for x in o["boundary_results"]]
 return out
v2={};v2list=[];n2=0
with V2.open("r",encoding="utf-8") as f:
 for line in f:
  if line.strip():
   r=json.loads(line);k=key(r);n2+=1;v2[k]={"row":r,"metrics":metrics(r,True),"boundary":boundary(r)};v2list.append(v2[k]["metrics"])
v1best={};n1=0
with V1.open("r",encoding="utf-8") as f:
 for line in f:
  if line.strip():
   r=json.loads(line);n1+=1;k=key(r)
   if k in v2:
    score=0 if r.get("source_mode")=="sentinel5" else 1 if r.get("source_mode")=="full37" else 2
    if k not in v1best or score<v1best[k][0]:v1best[k]=(score,r)
comparisons=[];flips=0;mdelta=xydelta=0.;shared=0
for k,(_,r1) in v1best.items():
 r2=v2[k]["row"];a=metrics(r1,True);b=v2[k]["metrics"];ba=boundary(r1);bb=v2[k]["boundary"];lf=0;lmd=lxy=0.;ns=0
 for nid,orders in ba.items():
  if nid not in bb:continue
  for m,arr in orders.items():
   if m not in bb[nid]:continue
   child=bb[nid][m]
   for i,x in enumerate(arr):
    y=child[2*i];ns+=1;lf+=int(x["state"]!=y["state"])
    if x["margin_px_corrected"] is not None and y["margin_px_corrected"] is not None:lmd=max(lmd,abs(x["margin_px_corrected"]-y["margin_px_corrected"]))
    if x["xy"] is not None and y["xy"] is not None:lxy=max(lxy,max(abs(float(x["xy"][q])-float(y["xy"][q])) for q in (0,1)))
 flips+=lf;mdelta=max(mdelta,lmd);xydelta=max(xydelta,lxy);shared+=ns
 comparisons.append({"fiber":k[0],"wavelength_nm":k[1],"v1_mode":r1["source_mode"],"v1":a,"v2":b,"rho1_shared_exact_ray_audit":{"matched_ray_count":ns,"state_flips":lf,"max_abs_correct_margin_delta_px":lmd,"max_abs_xy_delta_mm":lxy}})
rank=sorted(v2list,key=lambda x:(x["candidate_union"]["interior"]["fraction"] if x["candidate_union"]["interior"]["fraction"] is not None else -1,x["candidate_union"]["interior"]["min_best_order_margin_px"] if x["candidate_union"]["interior"]["min_best_order_margin_px"] is not None else -math.inf))
summary={"identity":"corrected handoff midpoint margin audit v2; margins recomputed from detector_xy_mm","input_sha256":{"v1_groups":sha(V1),"v2_groups":sha(V2)},"counts":{"v1_groups":n1,"v2_groups":n2,"same_fiber_wavelength_keys":len(v1best)},"correct_margin_formula":"(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009mm_per_pixel","raw_edge_margin_px_usage":"NONE; legacy stored field invalid due 1000x scale error","v1_v2_grid_relation":{"interior":"NOT_NESTED: v1 4 equal-area radial rings x16 azimuth; v2 8 rings x32; radial nodes differ","rho1":"nested angular subset: v1 boundary index k matches v2 index 2k at rho=1"},"rho1_exact_shared_ray_audit":{"matched_rays":shared,"state_flips":flips,"max_abs_correct_margin_delta_px":mdelta,"max_abs_xy_delta_mm":xydelta,"scope":"same ray recomputation consistency only; not angular convergence or continuous NA bound"},"v2_global_finite_grid":{"min_joint_candidate_union_fraction_interior":min((x["candidate_union"]["interior"]["fraction"] for x in v2list),default=None),"min_joint_candidate_union_margin_px_interior":min((x["candidate_union"]["interior"]["min_best_order_margin_px"] for x in v2list if x["candidate_union"]["interior"]["min_best_order_margin_px"] is not None),default=None),"min_joint_candidate_union_fraction_rho1":min((x["candidate_union"]["rho1"]["fraction"] for x in v2list),default=None),"min_joint_candidate_union_margin_px_rho1":min((x["candidate_union"]["rho1"]["min_best_order_margin_px"] for x in v2list if x["candidate_union"]["rho1"]["min_best_order_margin_px"] is not None),default=None),"worst_50_by_margin":[{"fiber":x["fiber"],"wavelength_nm":x["wavelength_nm"],"union_fraction":x["candidate_union"]["interior"]["fraction"],"min_best_margin_px":x["candidate_union"]["interior"]["min_best_order_margin_px"]} for x in rank[:50]]},"matched_same_wavelength_level_comparisons":comparisons,"continuous_bound":"NOT ESTABLISHED: nonnested interior meshes; handoff midpoints lack a proven wavelength derivative bound; discrete NA samples do not bound unsampled angles; BODIES={} and no order efficiency."}
out=OUT/"summary.json";out.write_text(json.dumps(summary,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
print(json.dumps({"output":str(out),"summary_sha256":sha(out),"v1_groups":n1,"v2_groups":n2,"same_fiber_wavelength_keys":len(v1best),"shared_rho1_rays":shared,"state_flips":flips,"max_margin_delta_px":mdelta,"max_xy_delta_mm":xydelta,"v2_global_finite_grid":summary["v2_global_finite_grid"]},ensure_ascii=False))
