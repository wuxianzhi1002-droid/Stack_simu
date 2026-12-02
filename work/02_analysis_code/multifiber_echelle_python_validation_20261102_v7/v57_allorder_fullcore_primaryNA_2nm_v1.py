\
from __future__ import annotations
import json, hashlib, time, sys, os, math, argparse
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7"; RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SCHED=RES/"v57_fullband_lsf_candidate_schedule_20261103.json"
TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
COARSE=RES/"v57_fullband_geometry_coarse_2nm.json"
SEED=RES/"v57_fullband_core_na_candidate_grid_v1/order_samples.jsonl"
DET=w.SURF["Fixed_8192_detector"]; HALF=36.864; PITCH=.009; PRIMARY=.00625; FIBERS=range(1,6); ORDERS=range(37,112)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest().upper()
def margin_ap(local,s):
 a=s["aperture"]; v=np.asarray(local[:2],float)-np.array([a.get("dx",0),a.get("dy",0)])
 if a["type"]=="circle": return float(a["radius"]-np.linalg.norm(v))
 return float(np.min(np.asarray(a["half"],float)-np.abs(v)))
def trace(origin,d,lam,m):
 try:q=w.trace_path(origin,d,lam/1000.,m)
 except Exception:return "exception",None,None,"exception"
 if q["status"]!="ok":
  mar=margin_ap(q["local"],w.SURF[q["at"]]) if q.get("at") in w.SURF and q.get("local") is not None else None
  return str(q["status"]),None,mar,str(q.get("at"))
 den=float(DET["R"][:,2]@q["direction"])
 if abs(den)<1e-12:return "parallel_detector",None,None,"detector_plane"
 t=float((DET["P"]-q["p"])@DET["R"][:,2]/den)
 if t<=0:return "behind_detector",None,None,"detector_plane"
 xy=(DET["R"].T@(q["p"]+t*q["direction"]-DET["P"]))[:2]; em=HALF-max(abs(xy[0]),abs(xy[1]))
 ap=[margin_ap(h["local"],w.SURF[h["surface"]]) for h in q["hits"]]
 return ("in_array" if em>=0 else "outside_array"),float(em*1000/PITCH),min(ap),("active_detector_edge" if em<0 else "")
S=json.loads(SCHED.read_text(encoding="utf-8")); NODES=json.loads(TAB.read_text(encoding="utf-8"))["nodes"]
BYF={f:sorted([x for x in NODES if int(x["fiber"])==f],key=lambda x:int(x["node"])) for f in FIBERS}
LAM=[float(x) for x in np.arange(200.,600.0001,2.)]
parser=argparse.ArgumentParser(); parser.add_argument('--fibers',default='1,2,3,4,5'); parser.add_argument('--lambda-min',type=float,default=200.); parser.add_argument('--lambda-max',type=float,default=600.); parser.add_argument('--limit',type=int,default=0); parser.add_argument('--run-id',default='full')
args=parser.parse_args(); selected_fibers=[int(x) for x in args.fibers.split(',') if x]
TASKS=[(f,lam,m) for f in selected_fibers for lam in LAM if args.lambda_min-1e-9<=lam<=args.lambda_max+1e-9 for m in ORDERS]
if args.limit>0: TASKS=TASKS[:args.limit]
OUT=RES/("v57_allorder_fullcore_primaryNA_2nm_v1" if args.run_id=='full' else "v57_allorder_fullcore_primaryNA_2nm_v1_"+args.run_id); OUT.mkdir(parents=True,exist_ok=True)
TASK_SET=set(TASKS)
DIRS,DW=w.angle_rule(2,8,PRIMARY); ND=len(DIRS)
CP=OUT/"checkpoint.json"; ROWS=OUT/"order_samples.jsonl"; COV=OUT/"coverage_by_fiber_wavelength.jsonl"
meta={"identity":"v57 all-order full-core 2nm finite-grid geometry scan; not P4 A/B","task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","schedule_sha256":sha(SCHED),"source_table_sha256":sha(TAB),"trace_code_sha256":sha(CODE/"wavefront_huygens_pilot.py"),"runner_sha256":sha(__file__),"coarse_geometry_sha256":sha(COARSE),"seed_candidate_rows_sha256":sha(SEED),"wavelength_grid_nm":LAM,"orders":list(ORDERS),"fibers":list(FIBERS),"primary_na":PRIMARY,"source_nodes":"v60 full 37-node fiber core with area weights","angular_rule":"angle_rule nr2 nphi8; 16 equal-solid-angle direction-cosine cells, interior points","detector_active_square_half_width_mm":HALF,"pixel_pitch_mm":PITCH,"margin_formula_px":"(36.864 - max(abs(x_mm),abs(y_mm))) / 0.009","geometry_scope":"all 75 orders × 201 wavelengths × 5 fibers; sequential v57 clear apertures and detector mask","mechanical_bodies":"BODIES={} in trace model; no housing/holder/package solids","efficiency":"not modeled; union means any geometrically reachable sampled order","limitations":"finite 2nm wavelengths, 37 core nodes, 16 NA directions; no continuous-domain bound, no physical order efficiency, no diffraction/LSF, no solid-body obstruction","run_id":args.run_id,"selected_fibers":selected_fibers,"lambda_min_nm":args.lambda_min,"lambda_max_nm":args.lambda_max,"task_limit":args.limit}
# Seed prior complete candidate rows without recomputing. Keys are validated by exact fiber/lambda/order tuple.
rows=[]; done=set()
if ROWS.exists():
 with ROWS.open('r',encoding='utf-8') as fh:
  for line in fh:
   try:
    r=json.loads(line); key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
    if key in TASK_SET: rows.append(r); done.add(key)
   except Exception: continue
elif SEED.exists():
 with SEED.open('r',encoding='utf-8') as src, ROWS.open('w',encoding='utf-8') as dst:
  for line in src:
   r=json.loads(line); key=(int(r['fiber']),float(r['wavelength_nm']),int(r['order']))
   if key in TASK_SET: dst.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n'); done.add(key)
if CP.exists():
 old=json.loads(CP.read_text(encoding='utf-8'))
 if old.get('metadata',{}).get('runner_sha256')!=sha(__file__): raise RuntimeError('checkpoint runner hash mismatch; use new output')
else:
 tmp=CP.with_suffix('.json.tmp'); tmp.write_text(json.dumps({"metadata":meta,"stage":"initialized","completed_order_samples":len(done),"total_order_samples":len(TASKS),"seeded_candidate_rows":len(done)},indent=2)+'\n',encoding='utf-8'); os.replace(tmp,CP)
# Correct any older checkpoint count from persistent row source; append only missing samples.
t0=time.time(); completed=len(done)
for ix,(f,lam,m) in enumerate(TASKS):
 key=(f,lam,m)
 if key in done: continue
 node_rows=[]
 for src in BYF[f]:
  origin=np.array([float(src['field_x_mm']),float(src['field_y_mm']),0.]); mask=0; edge=[]; loss={}
  for j,d in enumerate(DIRS):
   state,mm,apm,where=trace(origin,d,lam,m)
   if state=='in_array': mask|=(1<<j)
   if mm is not None: edge.append(mm)
   loss[where]=loss.get(where,0)+1
  node_rows.append({"node":int(src['node']),"area_weight":float(src['area_weight']),"accepted_direction_mask_hex":format(mask,'04X'),"accepted_directions":mask.bit_count(),"n_directions":ND,"min_edge_margin_px":min(edge) if edge else None,"first_loss_counts":loss})
 row={"fiber":f,"wavelength_nm":lam,"order":m,"candidate_schedule_order":m in {int(q['order']) for q in S['branch_segment_minima'] if int(q['fiber'])==f and float(q['segment_nm'][0])-1e-8<=lam<=float(q['segment_nm'][1])+1e-8},"nodes":node_rows}
 with ROWS.open('a',encoding='utf-8') as fh: fh.write(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n'); fh.flush()
 rows.append(row); done.add(key); completed+=1
 if completed%25==0 or completed==len(TASKS):
  tmp=CP.with_suffix('.json.tmp'); tmp.write_text(json.dumps({"metadata":meta,"stage":"all_order_fullcore_scan","completed_order_samples":completed,"total_order_samples":len(TASKS),"completed_ray_traces":completed*37*ND,"estimated_ray_traces":len(TASKS)*37*ND,"reused_seed_candidate_rows":sum(1 for k in done if k in TASK_SET),"current":{"fiber":f,"wavelength_nm":lam,"order":m},"order_samples_sha256":sha(ROWS),"elapsed_s":time.time()-t0},indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); os.replace(tmp,CP)
  print(json.dumps({"completed":completed,"total":len(TASKS),"rays":completed*37*ND,"current":[f,lam,m],"elapsed_s":round(time.time()-t0,1)},ensure_ascii=False),flush=True)
# Aggregate full all-order union by fiber/wavelength using integer accepted counts; normalize only once.
byfl={}
with ROWS.open('r',encoding='utf-8') as fh:
 for line in fh:
  r=json.loads(line); byfl.setdefault((int(r['fiber']),float(r['wavelength_nm'])),[]).append(r)
with COV.open('w',encoding='utf-8') as out:
 for (f,lam),rr in sorted(byfl.items()):
  nd={int(n['node']):{"weight":float(n['area_weight']),"masks":[]} for n in rr[0]['nodes']}
  for r in rr:
   for n in r['nodes']: nd[int(n['node'])]['masks'].append((int(r['order']),int(n['accepted_direction_mask_hex'],16)))
  accepted_weighted=0.; total_weighted=0.; min_margin=None
  node_out=[]
  for nid,x in sorted(nd.items()):
   union=0
   for order,mask in x['masks']: union |= mask
   wgt=x['weight']; count=union.bit_count(); accepted_weighted+=wgt*count; total_weighted+=wgt*ND
   margins=[n['min_edge_margin_px'] for r in rr for n in r['nodes'] if int(n['node'])==nid and n['min_edge_margin_px'] is not None]
   if margins: min_margin=min(margins) if min_margin is None else min(min_margin,min(margins))
   node_out.append({"node":nid,"area_weight":wgt,"accepted_direction_count_union":count,"n_directions":ND})
  fraction=accepted_weighted/total_weighted if total_weighted else None
  out.write(json.dumps({"fiber":f,"wavelength_nm":lam,"candidate_schedule_orders":[r['order'] for r in rr if r['candidate_schedule_order']],"all_orders_tested":list(ORDERS),"n_source_nodes":len(nd),"accepted_integer_weight_units":round(accepted_weighted*ND),"total_integer_weight_units":round(total_weighted),"area_weighted_joint_union_fraction":fraction,"all_sampled_core_na_directions_inside_any_order":bool(fraction is not None and abs(fraction-1.)<1e-12),"minimum_edge_margin_px_over_orders":min_margin,"node_union_counts":node_out},separators=(',',':'),ensure_ascii=False)+'\n')
# Summary from rows/counts with exact integer union units.
count=0; ray_count=0; seen_fl=set(); gaps=0; minfrac=1.0
with COV.open('r',encoding='utf-8') as fh:
 for line in fh:
  x=json.loads(line); seen_fl.add((x['fiber'],x['wavelength_nm'])); count+=len(x['all_orders_tested']); gaps+=not x['all_sampled_core_na_directions_inside_any_order']; minfrac=min(minfrac,x['area_weighted_joint_union_fraction'])
summary={"metadata":meta,"order_sample_count":len(done),"expected_order_sample_count":len(TASKS),"ray_trace_count":len(done)*37*ND,"fiber_wavelength_points":len(seen_fl),"sampled_fiber_wavelength_union_gaps":gaps,"minimum_all_order_union_fraction":minfrac,"status":"FINITE 2nm all-order full-core/16-NA geometry screen only; not continuous fullband proof, no efficiencies, diffraction, extraction, or physical solid-body obstruction","order_samples_sha256":sha(ROWS),"coverage_sha256":sha(COV)}
SUM=OUT/'summary.json'; SUM.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
raw={"metadata":meta,"order_sample_count":len(done),"ray_trace_count":len(done)*37*ND,"per_order_results_jsonl":str(ROWS.relative_to(ROOT)),"per_order_results_sha256":sha(ROWS),"coverage_by_fiber_wavelength_jsonl":str(COV.relative_to(ROOT)),"coverage_sha256":sha(COV),"status":summary['status']}
(OUT/'all_order_summary.json').write_text(json.dumps(raw,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
tmp=CP.with_suffix('.json.tmp'); tmp.write_text(json.dumps({"metadata":meta,"stage":"complete","completed_order_samples":len(done),"total_order_samples":len(TASKS),"completed_ray_traces":len(done)*37*ND,"order_samples_sha256":sha(ROWS),"coverage_sha256":sha(COV),"summary_sha256":sha(SUM),"elapsed_s":time.time()-t0},indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); os.replace(tmp,CP)
print(json.dumps({"output":str(OUT),"order_samples":len(done),"ray_traces":len(done)*37*ND,"fiber_wavelength_points":len(seen_fl),"gaps":gaps,"sha256":sha(SUM)},ensure_ascii=False),flush=True)
