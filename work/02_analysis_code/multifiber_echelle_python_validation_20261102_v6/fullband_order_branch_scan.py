"""Low-CPU independent chief-ray scan of all rounded working-order branches."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent
ROOT=CODE.parents[3]
sys.path.insert(0,str(CODE))
import trace_source_to_detector as m
cfg=m.load(m.CONFIG); n41=m.load(m.V41); table={q["name"]:q for q in m.load(m.TABLE)}; _,raw=m.parse_zmx(m.ZMX)
surf={}
for name in m.SURFACE_NAMES:
 s=raw[name].copy();t=table[name];s["aperture"]=t["aperture"]
 if s["type"]=="BICONICX":s.update(radius_y=t["YRadius"],conic_y=t["YConic"],radius_x=t["XRadius"],conic_x=t["XConic"])
 else:s.update(radius_y=t.get("YRadius",t.get("radius")),conic_y=t.get("YConic",t.get("conic",0)),radius_x=t.get("YRadius",t.get("radius")),conic_x=t.get("YConic",t.get("conic",0)))
 surf[name]=s
bodies=m.body_equations(n41);material=n41["geometry"]["material"];factor=float(n41["work_order_factor"]);density=.079;half=36.864
rows=[]
def trace(order,lam_um,fiber):
 y=cfg["fiber_y_mm"][fiber-1]
 try:
  q=m.trace_ray(np.array([0.,y,0.]),np.array([0.,0.,1.]),surf,material,lam_um,order,bodies)
  x,y,z=q["detector_local_mm"]
  return {"status":"detector_plane","detector_xy_mm":[x,y],"inside_8192_square":max(abs(x),abs(y))<=half+1e-9,"unobstructed_python":q["predicted_first_geometric_loss"] is None,"first_loss":q["predicted_first_geometric_loss"]}
 except Exception as e:return {"status":"trace_failure","error":str(e)}
for order in range(37,112):
 lo=max(.2,factor/(density*(order+.5)));hi=min(.6,factor/(density*(order-.5)))
 if lo>hi:continue
 for role,lam in (("low",lo),("mid",(lo+hi)/2),("high",hi)):
  for fiber in range(1,6):rows.append({"type":"branch_sample","order":order,"role":role,"wavelength_nm":lam*1000,"fiber":fiber,**trace(order,lam,fiber)})
for order in range(37,111):
 lam=factor/(density*(order+.5))
 if not .2<=lam<=.6:continue
 for adjacent in (order,order+1):
  for fiber in range(1,6):rows.append({"type":"handoff_pair","order":adjacent,"boundary_order_pair":[order,order+1],"wavelength_nm":lam*1000,"fiber":fiber,**trace(adjacent,lam,fiber)})
counts={}
for r in rows:
 c=counts.setdefault(r["type"],{"n":0,"detector_plane":0,"inside_active_square":0,"unobstructed":0,"trace_failure":0,"first_loss":{}});c["n"]+=1
 c["detector_plane"]+=r.get("status")=="detector_plane";c["inside_active_square"]+=r.get("inside_8192_square",False);c["unobstructed"]+=r.get("unobstructed_python",False);c["trace_failure"]+=r.get("status")!="detector_plane"
 if r.get("first_loss"):
  cause=r["first_loss"]["cause"];c["first_loss"][cause]=c["first_loss"].get(cause,0)+1
for c in counts.values():
 for k in ("detector_plane","inside_active_square","unobstructed","trace_failure"):c[k]=int(c[k])
inputs=[m.CONFIG,m.ZMX,m.V41,m.TABLE,m.V43]
out={"task_id":m.TASK,"report_id":m.REPORT,"version":"python_validation_v6_order_branch_scan","method":"chief-ray geometric trace; low/mid/high per rounded branch and both orders at each handoff","wavelength_range_nm":[200,600],"work_order_factor":factor,"groove_density_per_um":density,"working_orders":list(range(37,112)),"sample_count":len(rows),"counts":counts,"scan_rows":rows,"status":"INCONCLUSIVE for continuous fullband coverage; finite chief-ray grid only","detector_active_half_width_mm":half,"detector_total_width_mm":2*half,"inputs_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
outpath=m.OUT/"order_branch_scan.json";outpath.write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps({"sample_count":len(rows),"counts":counts,"output":str(outpath)},ensure_ascii=False))
