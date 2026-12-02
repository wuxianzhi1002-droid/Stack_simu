from __future__ import annotations
from pathlib import Path
import json,hashlib,math,time,sys,collections
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"; RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SCHED=RES/"v57_fullband_lsf_candidate_schedule_20261103.json"; TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"; S=json.loads(SCHED.read_text(encoding="utf-8")); NODES=json.loads(TAB.read_text(encoding="utf-8"))["nodes"]
OUT=RES/"v57_primary_na_handoff_angular_refine_v1"; OUT.mkdir(parents=True,exist_ok=True); JSONL=OUT/"groups.jsonl"; CP=OUT/"checkpoint.json"
PRIMARY=.00625; ORDERS=set(range(37,112)); BYF={f:sorted([x for x in NODES if int(x["fiber"])==f],key=lambda x:int(x["node"])) for f in range(1,6)}; SEG={f:[x for x in S["branch_segment_minima"] if int(x["fiber"])==f] for f in range(1,6)}; DET=w.SURF["Fixed_8192_detector"]; HALF=36.864; PITCH=.009
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def candidates(f,lam):return sorted({int(x["order"]) for x in SEG[f] if float(x["segment_nm"][0])-1e-8<=lam<=float(x["segment_nm"][1])+1e-8})
# Four equal-area radial annuli x16 azimuths, plus an independent 32-azimuth rho=1 boundary set.
NPHI=16; NR=4; phi0=math.pi/NPHI; rhos=[math.sqrt((i+.5)/NR) for i in range(NR)]; interior=[{"id":i* NPHI+k,"rho":r,"phi_deg":float((k+.5)*360/NPHI),"d":[PRIMARY*r*math.cos(phi0+2*math.pi*k/NPHI),PRIMARY*r*math.sin(phi0+2*math.pi*k/NPHI),0.]} for i,r in enumerate(rhos) for k in range(NPHI)]
for x in interior:x["d"][2]=math.sqrt(1-x["d"][0]**2-x["d"][1]**2)
boundary=[{"id":k,"rho":1.,"phi_deg":float((k+.5)*360/32),"d":[PRIMARY*math.cos(2*math.pi*(k+.5)/32),PRIMARY*math.sin(2*math.pi*(k+.5)/32),0.]} for k in range(32)]
for x in boundary:x["d"][2]=math.sqrt(1-x["d"][0]**2-x["d"][1]**2)
# Source coverage: every saved transition is sampled on both bracket sides using five core sentinels; full core on band edges and all 50 worst centerline margins.
SENT={f:[1,19,21,22,37] for f in range(1,6)}; tasks={}
def add(f,lam,role,mode,extra_orders=()):
 f=int(f);lam=round(float(lam),9);cs=set(candidates(f,lam));orders=cs|{int(q) for q in extra_orders if int(q) in ORDERS};orders={m for m in orders if m in ORDERS}
 if not orders:return
 key=(f,lam,mode);t=tasks.setdefault(key,{"orders":{},"roles":set()});t["roles"].add(role)
 for m in orders:t["orders"][m]=bool(m in cs)
for h in S["handoff_transition_probes"]:
 f=int(h["fiber"]);m=int(h["order"]);a,b=map(float,h["bracket_nm"])
 for role,lam in (("handoff_left",a),("handoff_right",b)):
  add(f,lam,role,"sentinel5",(m-1,m,m+1))
for f in range(1,6):
 for lam in (200.,200.125,200.25,599.75,599.875,600.):add(f,lam,"band_edge","full37")
for rank,x in enumerate(S["lowest_centerline_margins_px"]):
 f=int(x["fiber"]);m=int(x["order"]);lam=float(x["wavelength_nm"]);add(f,lam,"top50_minimum","full37",(m-1,m,m+1))
ordered=sorted(tasks);META={"identity":"v57 main-NA joint wavelength and angular refinement at endpoints, all handoff sides and 50 centerline minima","task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","schedule_sha256":sha(SCHED),"source_table_sha256":sha(TAB),"trace_code_sha256":sha(CODE/"wavefront_huygens_pilot.py"),"runner_sha256":sha(__file__),"primary_na":PRIMARY,"interior_rule":"four equal-area annuli in direction-cosine disk x 16 azimuths (64 equally weighted samples); rho=sqrt((i+0.5)/4), phi=(k+0.5)*22.5 deg","boundary_rule":"separate rho=1 circle with 32 azimuths, phi=(k+0.5)*11.25 deg; boundary rates reported separately, not mixed into area weights","handoff_source_nodes":SENT,"band_edge_source_nodes":"full 37 equal-area source nodes","minimum_margin_source_nodes":"full 37 equal-area source nodes at all 50 saved minima","units":"wavelength nm, NA direction cosines dimensionless, detector xy mm, edge margin pixel","detector":"fixed 8192x8192, 9um pixel, half-width 36.864mm; clear-aperture only, BODIES={}"}
completed=set()
if JSONL.exists():
 with JSONL.open("r",encoding="utf-8") as f:
  for line in f:
   if line.strip():
    r=json.loads(line);completed.add(tuple(r["key"]))
def trace(origin,lam,m,d):
 try:q=w.trace_path(origin,d,lam/1000.,m)
 except Exception as e:return {"state":"exception","first_loss":"exception","error":repr(e)}
 if q["status"]!="ok":return {"state":q["status"],"first_loss":q.get("at")}
 den=float(DET["R"][:,2]@q["direction"])
 if abs(den)<1e-12:return {"state":"parallel_detector","first_loss":"detector_plane"}
 t=float((DET["P"]-q["p"])@DET["R"][:,2]/den)
 if t<=0:return {"state":"behind_detector","first_loss":"detector_plane"}
 xy=(DET["R"].T@(q["p"]+t*q["direction"]-DET["P"]))[:2];margin=HALF-max(abs(float(xy[0])),abs(float(xy[1])))
 return {"state":"in_array" if margin>=0 else "outside_array","first_loss":None if margin>=0 else "active_detector_edge","detector_xy_mm":[float(xy[0]),float(xy[1])],"edge_margin_px":float(margin*1000/PITCH)}
def compute(key,t):
 f,lam,mode=key;node_ids=SENT[f] if mode=="sentinel5" else [int(x["node"]) for x in BYF[f]];srcmap={int(x["node"]):x for x in BYF[f]}; orders=sorted(t["orders"]);nodes=[]
 for n in node_ids:
  src=srcmap[n];origin=np.array([float(src["field_x_mm"]),float(src["field_y_mm"]),0.]);order_rows=[]
  for m in orders:
   vals=[]
   for d in interior:vals.append(trace(origin,lam,m,d["d"]))
   bvals=[]
   for d in boundary:bvals.append(trace(origin,lam,m,d["d"]))
   order_rows.append({"order":m,"assigned_schedule_order":bool(t["orders"][m]),"interior_results":vals,"boundary_results":bvals,"interior_accept_fraction":sum(x["state"]=="in_array" for x in vals)/len(vals),"boundary_accept_fraction":sum(x["state"]=="in_array" for x in bvals)/len(bvals),"minimum_margin_px":min([x["edge_margin_px"] for x in vals+bvals if "edge_margin_px" in x],default=None)})
  nodes.append({"node":n,"area_weight":float(src["area_weight"]),"orders":order_rows})
 def union(kind):
  rays="interior_results" if kind=="interior" else "boundary_results";acc=tot=0
  for nr in nodes:
   for i in range(len(interior) if kind=="interior" else len(boundary)):
    tot+=1;acc+=any(orow[rays][i]["state"]=="in_array" for orow in nr["orders"] if orow["assigned_schedule_order"])
  return {"accepted":acc,"total":tot,"fraction":acc/tot if tot else None}
 return {"key":[f,lam,mode],"fiber":f,"wavelength_nm":lam,"source_mode":mode,"roles":sorted(t["roles"]),"candidate_order_assignments":{str(m):bool(v) for m,v in sorted(t["orders"].items())},"orders_tested":orders,"n_nodes":len(nodes),"interior_direction_count":len(interior),"boundary_direction_count":len(boundary),"nodes":nodes,"candidate_order_union_interior":union("interior"),"candidate_order_union_rho1":union("boundary"),"status":"GEOMETRY SCREEN ONLY; no efficiencies, diffraction, physical solids or frozen extraction"}
t0=time.time();total=len(ordered)
with JSONL.open("a",encoding="utf-8") as out:
 for ix,key in enumerate(ordered,1):
  if key in completed:continue
  row=compute(key,tasks[key]);out.write(json.dumps(row,separators=(",",":"))+"\n");out.flush();completed.add(key)
  if len(completed)%10==0:
   CP.write_text(json.dumps({"metadata":META,"completed_groups":len(completed),"total_groups":total,"last_key":row["key"],"elapsed_s":time.time()-t0,"jsonl_sha256_current":sha(JSONL)},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
   print(json.dumps({"completed":len(completed),"total":total,"last_key":row["key"],"union_interior":row["candidate_order_union_interior"],"union_rho1":row["candidate_order_union_rho1"],"elapsed_s":round(time.time()-t0,1)}),flush=True)
# Summarize exact stored rows without re-tracing.
rows=[json.loads(s) for s in JSONL.read_text(encoding="utf-8").splitlines() if s.strip()];summary={"metadata":META,"groups":len(rows),"expected_groups":total,"primary_na_sample_grid":{"interior":interior,"rho1":boundary},"min_candidate_union_interior_fraction":min((r["candidate_order_union_interior"]["fraction"] for r in rows),default=None),"groups_with_interior_union_gaps":sum(r["candidate_order_union_interior"]["fraction"]<1 for r in rows),"min_candidate_union_rho1_fraction":min((r["candidate_order_union_rho1"]["fraction"] for r in rows),default=None),"groups_with_rho1_boundary_gaps":sum(r["candidate_order_union_rho1"]["fraction"]<1 for r in rows),"status":"PRIMARY-NA FINITE ANGULAR GRID ONLY; no continuous-angle proof, no physical solids or efficiency"};(OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");CP.write_text(json.dumps({"metadata":META,"completed_groups":len(rows),"total_groups":total,"status":"complete","summary_sha256":sha(OUT/"summary.json"),"jsonl_sha256":sha(JSONL),"elapsed_s":time.time()-t0},ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps({"groups":len(rows),"summary_sha256":sha(OUT/"summary.json"),"jsonl_sha256":sha(JSONL),"elapsed_s":round(time.time()-t0,1)},ensure_ascii=False),flush=True)
