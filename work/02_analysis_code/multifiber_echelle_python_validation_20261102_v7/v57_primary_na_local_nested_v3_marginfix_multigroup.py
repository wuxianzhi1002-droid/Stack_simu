from __future__ import annotations
from pathlib import Path
import json,hashlib,math,time,sys,argparse
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"; RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SCHED=RES/"v57_fullband_lsf_candidate_schedule_20261103.json"; TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"; V2=RES/"v57_primary_na_handoff_midpoints_angular_refine_v2/groups.jsonl"; V1=RES/"v57_primary_na_handoff_angular_refine_v1/groups.jsonl"
S=json.loads(SCHED.read_text(encoding="utf-8")); NODES=json.loads(TAB.read_text(encoding="utf-8"))["nodes"]
OUT=RES/"v57_primary_na_local_nested_v3_marginfix_multigroup"; OUT.mkdir(parents=True,exist_ok=True); JSONL=OUT/"groups.jsonl"; CP=OUT/"checkpoint.json"
PRIMARY=.00625; HALF=36.864; PITCH=.009; DET=w.SURF["Fixed_8192_detector"]
BYF={f:{int(x["node"]):x for x in NODES if int(x["fiber"])==f} for f in range(1,6)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def candidate_orders(f,lam):return sorted({int(x["order"]) for x in S["branch_segment_minima"] if int(x["fiber"])==f and float(x["segment_nm"][0])-1e-8<=lam<=float(x["segment_nm"][1])+1e-8})
def make_dirs():
    # Uniform in u=rho^2. Preserve all v1/v2 parent rings, then bisect every cell bounded by parent rings and disk edges.
    u1=[(i+.5)/4 for i in range(4)]; u2=[(i+.5)/8 for i in range(8)]; up=sorted(set(u1+u2)); bounds=[0.0]+up+[1.0]; uc=sorted(set(up+[(a+b)*.5 for a,b in zip(bounds[:-1],bounds[1:])]))
    phi_p=[11.25+11.25*k for k in range(32)] # contains v1 16-point and v2 32-point angular samples
    phi_c=sorted(set(phi_p+[x+5.625 for x in phi_p]))
    def disk(us,phis):
        out=[]
        for ir,u in enumerate(us):
            rho=math.sqrt(u)
            for ip,deg in enumerate(phis):
                q=math.radians(deg); dx=PRIMARY*rho*math.cos(q);dy=PRIMARY*rho*math.sin(q)
                out.append({"id":f"u{u:.12g}_p{deg%360:.9g}","u":u,"rho":rho,"phi_deg":deg%360,"area_weight":0.0,"d":[dx,dy,math.sqrt(1-dx*dx-dy*dy)]})
        return out
    parent1=disk(u1,[11.25+22.5*k for k in range(16)])
    parent2=disk(u2,phi_p)
    child=disk(uc,phi_c)
    # Independent holdout: bisect each child radial cell and angular cell; separate from estimator grid.
    bu=[0.0]+uc+[1.0]; uh=sorted((a+b)*.5 for a,b in zip(bu[:-1],bu[1:]))
    ph=sorted(2.8125+5.625*k for k in range(64))
    hold=disk(uh,ph)
    def weights(seq,us,phis):
        edges=[0.0]+[(a+b)*.5 for a,b in zip(us[:-1],us[1:])]+[1.0]; widths=[b-a for a,b in zip(edges[:-1],edges[1:])]; nphi=len(phis)
        umap={round(u,12):widths[i] for i,u in enumerate(us)}
        for q in seq:q["area_weight"]=umap[round(q["u"],12)]/nphi
    weights(parent1,u1,[11.25+22.5*k for k in range(16)]);weights(parent2,u2,phi_p);weights(child,uc,phi_c);weights(hold,uh,ph)
    b1=[{"id":k,"phi_deg":11.25+11.25*k,"area_weight":1/32,"d":[PRIMARY*math.cos(math.radians(11.25+11.25*k)),PRIMARY*math.sin(math.radians(11.25+11.25*k)),0.]} for k in range(32)]
    b2=[{"id":k,"phi_deg":5.625+5.625*k,"area_weight":1/64,"d":[PRIMARY*math.cos(math.radians(5.625+5.625*k)),PRIMARY*math.sin(math.radians(5.625+5.625*k)),0.]} for k in range(64)]
    b3=[{"id":k,"phi_deg":2.8125+2.8125*k,"area_weight":1/128,"d":[PRIMARY*math.cos(math.radians(2.8125+2.8125*k)),PRIMARY*math.sin(math.radians(2.8125+2.8125*k)),0.]} for k in range(128)]
    for seq in (b1,b2,b3):
        for x in seq:x["d"][2]=math.sqrt(1-x["d"][0]**2-x["d"][1]**2)
    return {"v1_parent":parent1,"v2_parent":parent2,"nested_child":child,"independent_holdout":hold,"rho1_v1_parent":b1,"rho1_v2_parent":b2,"rho1_child":b3,"radial_u_parent":up,"radial_u_child":uc,"phi_parent_deg":phi_p,"phi_child_deg":phi_c}
GRIDS=make_dirs()
def select_groups(limit):
    # Read currently persisted v1 endpoints/edges/minima and v2 handoff midpoints.
    # Selection is a provisional snapshot; metadata records both input hashes.
    rows=[]
    for scan in (V1,V2):
      if not scan.exists():continue
      with scan.open("r",encoding="utf-8") as f:
       for line in f:
        if not line.strip():continue
        r=json.loads(line); assigned={int(k) for k,v in r["candidate_order_assignments"].items() if v}; margins=[]; states=[]
        for node in r["nodes"]:
          for i in range(r["interior_direction_count"]):
            vals=[o["interior_results"][i] for o in node["orders"] if o["order"] in assigned]
            mm=[(HALF-max(abs(float(x["detector_xy_mm"][0])),abs(float(x["detector_xy_mm"][1]))))/PITCH for x in vals if x.get("detector_xy_mm")]
            if mm:margins.append(max(mm));states.append(any(x["state"]=="in_array" for x in vals))
          for i in range(r["boundary_direction_count"]):
            vals=[o["boundary_results"][i] for o in node["orders"] if o["order"] in assigned]
            mm=[(HALF-max(abs(float(x["detector_xy_mm"][0])),abs(float(x["detector_xy_mm"][1]))))/PITCH for x in vals if x.get("detector_xy_mm")]
            if mm:margins.append(max(mm));states.append(any(x["state"]=="in_array" for x in vals))
        margin=min(margins,default=float("inf")); frac=sum(states)/len(states) if states else 0.0
        r["_input_scan"]=str(scan.relative_to(RES));r["_selection_margin_px"]=margin;r["_selection_accept_fraction"]=frac
        rows.append(r)
    # Prioritize role classes: band edges, reported low-margin points, and handoffs.
    chosen=[];seen=set()
    def add_row(r,reason):
      k=tuple(r["key"])
      if k in seen:return
      r["_v3_selection_reason"]=reason;chosen.append(r);seen.add(k)
    role_sets=[("band_edge",lambda r:any("band_edge" in q for q in r.get("roles",[]))),
               ("minimum_margin",lambda r:any("minimum_margin" in q for q in r.get("roles",[]))),
               ("handoff",lambda r:any("handoff" in q for q in r.get("roles",[])))]
    for label,pred in role_sets:
      cand=sorted((r for r in rows if pred(r)),key=lambda r:r["_selection_margin_px"])
      if cand:add_row(cand[0],label+"_lowest_margin")
    # A finite-grid state transition or partial-acceptance row is a separate sensitivity class.
    sens=[r for r in rows if 0.0<r["_selection_accept_fraction"]<1.0]
    if sens:add_row(min(sens,key=lambda r:abs(r["_selection_accept_fraction"]-.5)),"state_sensitive")
    for r in sorted(rows,key=lambda r:r["_selection_margin_px"]):
      if len(chosen)>=limit:break
      add_row(r,"lowest_sampled_union_margin")
    return chosen[:limit]

def trace(origin,lam,m,d):
    try:q=w.trace_path(origin,d,lam/1000.,m)
    except Exception as e:return {"state":"exception","first_loss":"exception","error":repr(e)}
    if q["status"]!="ok":return {"state":q["status"],"first_loss":q.get("at")}
    den=float(DET["R"][:,2]@q["direction"])
    if abs(den)<1e-12:return {"state":"parallel_detector","first_loss":"detector_plane"}
    t=float((DET["P"]-q["p"])@DET["R"][:,2]/den)
    if t<=0:return {"state":"behind_detector","first_loss":"detector_plane"}
    xy=(DET["R"].T@(q["p"]+t*q["direction"]-DET["P"]))[:2]; margin=HALF-max(abs(float(xy[0])),abs(float(xy[1])))
    return {"state":"in_array" if margin>=0 else "outside_array","first_loss":None if margin>=0 else "active_detector_edge","detector_xy_mm":[float(xy[0]),float(xy[1])],"edge_margin_mm":float(margin),"edge_margin_px":float(margin/PITCH)}
def run_group(parent, grids):
    f=int(parent["fiber"]);lam=float(parent["wavelength_nm"]); mode=parent["source_mode"]; assigned=[int(k) for k,v in parent["candidate_order_assignments"].items() if v]; orders=sorted(set(assigned+[m for q in assigned for m in (q-1,q+1) if 37<=m<=111])); nodeids=[int(x["node"]) for x in parent["nodes"]]; outnodes=[]
    for nid in nodeids:
      src=BYF[f][nid];origin=np.array([float(src["field_x_mm"]),float(src["field_y_mm"]),0.]); no=[]
      for m in orders:
        sets={}
        for gname in ("v1_parent","v2_parent","nested_child","independent_holdout","rho1_v1_parent","rho1_v2_parent","rho1_child"):
          vals=[trace(origin,lam,m,x["d"]) for x in grids[gname]];sets[gname]=vals
        def key(q):return (round(q["u"],12),round(q["phi_deg"]%360,8))
        cimap={key(q):v for q,v in zip(grids["nested_child"],sets["nested_child"])}
        bmap={round(q["phi_deg"]%360,8):v for q,v in zip(grids["rho1_child"],sets["rho1_child"])}
        diffs=[]
        for pname in ("v1_parent","v2_parent"):
          for q,v in zip(grids[pname],sets[pname]):
            cv=cimap[key(q)]; diffs.append({"parent_grid":pname,"sample_id":q["id"],"area_weight":q["area_weight"],"parent_state":v["state"],"child_state":cv["state"],"parent_margin_px":v.get("edge_margin_px"),"child_margin_px":cv.get("edge_margin_px"),"delta_margin_px":(cv.get("edge_margin_px")-v.get("edge_margin_px")) if "edge_margin_px" in v and "edge_margin_px" in cv else None,"state_changed":v["state"]!=cv["state"]})
        for pname in ("rho1_v1_parent","rho1_v2_parent"):
          for q,v in zip(grids[pname],sets[pname]):
            cv=bmap[round(q["phi_deg"]%360,8)];diffs.append({"parent_grid":pname,"sample_id":q["id"],"area_weight":q["area_weight"],"parent_state":v["state"],"child_state":cv["state"],"parent_margin_px":v.get("edge_margin_px"),"child_margin_px":cv.get("edge_margin_px"),"delta_margin_px":(cv.get("edge_margin_px")-v.get("edge_margin_px")) if "edge_margin_px" in v and "edge_margin_px" in cv else None,"state_changed":v["state"]!=cv["state"]})
        no.append({"order":m,"assigned_schedule_order":m in assigned,"samples":sets,"parent_child_diagnostics":diffs})
      outnodes.append({"node":nid,"area_weight":float(src["area_weight"]),"orders":no})
    return {"key":parent["key"],"fiber":f,"wavelength_nm":lam,"source_mode":mode,"roles":parent["roles"],"assigned_orders":assigned,"input_scan":parent.get("_input_scan"),"selection_reason":parent.get("_v3_selection_reason"),"selection_margin_px":parent.get("_selection_margin_px"),"selection_accept_fraction":parent.get("_selection_accept_fraction"),"node_results":outnodes,"status":"LOCAL NESTED ANGULAR GEOMETRY ONLY; candidate-order clear-aperture model, no efficiency/diffraction/physical bodies"}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--limit",type=int,default=5);args=ap.parse_args(); parents=select_groups(args.limit);completed=set()
    if JSONL.exists():
      for line in JSONL.open("r",encoding="utf-8"):
       if line.strip():completed.add(tuple(json.loads(line)["key"]))
    meta={"identity":"v57 primary NA local strict nested angular/radial refinement; detector margin unit corrected from xy mm","task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","v1_parent_sha256_at_start":sha(V1) if V1.exists() else None,"v2_parent_sha256_at_start":sha(V2) if V2.exists() else None,"schedule_sha256":sha(SCHED),"source_table_sha256":sha(TAB),"trace_code_sha256":sha(CODE/"wavefront_huygens_pilot.py"),"runner_sha256":sha(__file__),"primary_na":PRIMARY,"sampling_definition":{"v1_parent":"rho^2=(i+0.5)/4, 16 phi at 11.25+22.5k deg","v2_parent":"rho^2=(i+0.5)/8, 32 phi at 11.25+11.25k deg","nested_child":"union of both parent rho^2 nodes plus midpoint of each cell bounded by these nodes and 0,1; 64 phi containing 32 parent angles plus angular bisectors","independent_holdout":"midpoints in rho^2 cells of nested grid, angularly offset half a child step","rho1":"preserve v1/v2 parent angles and add bisectors; separate from area integral"},"detector":"fixed 8192x8192; half-width 36.864mm; clear-aperture only; BODIES={}"}
    (OUT/"sampling_points.json").write_text(json.dumps(GRIDS,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    with JSONL.open("a",encoding="utf-8") as o:
      for ix,r in enumerate(parents,1):
       if tuple(r["key"]) in completed:continue
       z=run_group(r,GRIDS);o.write(json.dumps(z,separators=(",",":"))+"\n");o.flush()
       CP.write_text(json.dumps({"metadata":meta,"selected_groups":len(parents),"completed_groups":ix,"last_key":z["key"],"jsonl_sha256_current":sha(JSONL)},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
       print(json.dumps({"completed":ix,"total":len(parents),"key":z["key"]}),flush=True)
if __name__=="__main__":main()
