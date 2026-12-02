"""Independent low-ray-count geometric trace bound to the frozen v57 12-surface prescription."""
from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
CODE=Path(__file__).resolve().parent
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
sys.path.insert(0,str(ROOT/"work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6"))
import trace_source_to_detector as g
MODEL=ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"
TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json"
MATERIAL=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json"
GEOM=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/biconic_physics_and_dispersion.json"
NODES=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
SURFACES=["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_OAP","Fixed_8192_detector"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def trace_v57(origin,direction,surf,material,lam,order):
 p=np.asarray(origin,float);d=g.unit(direction);hits=[];losses=[]
 for name in SURFACES:
  hit,n,local,t=g.intersect(p,d,surf[name]); ok=g.clear_aperture(surf[name]["aperture"],local[:2])
  hits.append({"surface":name,"position_global_mm":hit.tolist(),"position_local_mm":local.tolist(),"incident_direction_global":d.tolist(),"normal_global":n.tolist(),"inside_clear_aperture":bool(ok)})
  if not ok: losses.append({"surface":name,"cause":"clear_aperture_clip"})
  if name in ("R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Camera_OAP"): d=g.mirror(d,n)
  elif name=="Echelle_79lpm": d=g.grating(d,surf[name],order,lam)
  elif name.endswith("_entry"): d=g.refract(d,n,1.,g.material_index(material,lam))
  elif name.endswith("_exit"): d=g.refract(d,n,g.material_index(material,lam),1.)
  p=hit
 return {"hits":hits,"aperture_losses":losses,"detector_local_mm":(surf["Fixed_8192_detector"]["R"].T@(np.asarray(hits[-1]["position_global_mm"])-surf["Fixed_8192_detector"]["P"])).tolist()}
def main():
 raw,named=g.parse_zmx(MODEL);tab={x["name"]:x for x in json.loads(TABLE.read_text(encoding="utf-8-sig"))};surf={}
 for name in SURFACES:
  s=named[name].copy();t=tab[name];s["aperture"]=t["aperture"]
  s["radius_x"]=t.get("XRadius",t.get("radius"));s["radius_y"]=t.get("YRadius",t.get("radius"));s["conic_x"]=t.get("XConic",t.get("conic",0));s["conic_y"]=t.get("YConic",t.get("conic",0));surf[name]=s
 g.SURFACE_NAMES=SURFACES
 mat=json.loads(MATERIAL.read_text(encoding="utf-8-sig"))["geometry"]["material"];rep=json.loads(GEOM.read_text(encoding="utf-8-sig"));bodies={}
 nd=json.loads(NODES.read_text(encoding="utf-8-sig"))["nodes"]; anchors=[]
 for w,m in [(200,111),(400,56),(600,37)]:
  for fiber in (1,3,5):
   # Exact source-plane fiber center from taskbook; on-axis chief ray, independent of the v20/R1-R2 seed.
   y=(-1.6,-0.8,0,0.8,1.6)[fiber-1]; node=next((x for x in nd if x["fiber"]==fiber and x["node"]==21),None) if w==400 else None; origin=np.array([node["field_x_mm"],node["field_y_mm"],0.]) if node else np.array([0.,y,0.]); d=np.array([0.,0.,1.])
   try:
    result=trace_v57(origin,d,surf,mat,w/1000.,m)
    hit=np.asarray(result["hits"][-1]["position_global_mm"]);detxy=np.asarray(result["detector_local_mm"][:2]);native=None
    if w==400:
     native=node["chief_detector_local_mm"][:2]
    anchors.append({"wavelength_nm":w,"order":m,"fiber":fiber,"source_mm":origin.tolist(),"trace_status":"reached_detector_plane","python_detector_local_mm":detxy.tolist(),"native_400nm_node21_detector_local_mm":native,"difference_vs_native_mm":None if native is None else float(np.linalg.norm(detxy-np.asarray(native))),"first_geometric_loss":result["aperture_losses"][0] if result["aperture_losses"] else None,"per_surface_global_hit_mm":{h["surface"]:h["position_global_mm"] for h in result["hits"]},"aperture_losses":result["aperture_losses"],"prism_hull_check":"not performed; final-candidate hull coordinates are not yet bound"})
   except Exception as e:anchors.append({"wavelength_nm":w,"order":m,"fiber":fiber,"source_mm":origin.tolist(),"trace_status":"exception","error":repr(e)})
 result={"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","report_id":"REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","version":"v7-v57-anchors","scope":"nine on-axis fiber-center chief rays at 200/400/600 nm; fixed orders 111/56/37 from task order band; no coverage or FWHM claim","input_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (MODEL,TABLE,MATERIAL,GEOM,NODES)},"surface_order":SURFACES,"material":"SUPRASIL_1_2A coefficients from archived refractive-index record; ZMX labels checked on v57 P1/P2/P3 entry surfaces","results":anchors}
 (OUT/"v57_geometric_anchor_traces.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps([{k:v for k,v in a.items() if k in ("wavelength_nm","order","fiber","trace_status","python_detector_local_mm","native_400nm_node21_detector_local_mm","difference_vs_native_mm","error")} for a in anchors],ensure_ascii=False,indent=2))
if __name__=="__main__":main()

