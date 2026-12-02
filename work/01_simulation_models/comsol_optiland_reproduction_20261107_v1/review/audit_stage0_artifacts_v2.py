"""Independent audit of stage-0 manifests and frozen prescription."""
from pathlib import Path
import csv, hashlib, json, sys
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
TASK=ROOT/"work/01_simulation_models/comsol_optiland_reproduction_20261107_v1"
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def main():
 checks={};details={}
 m=load(TASK/"stage0_manifest.json");f=load(TASK/"frozen_inputs_manifest.json")
 for group,items in [("output",m["outputs"]),("input",f["files"])]:
  for name,r in items.items():
   p=(ROOT/r["path"]).resolve()
   if ROOT.resolve() not in p.parents: raise ValueError("manifest path escaped repository")
   checks[group+":"+name]=p.stat().st_size==r["bytes"] and hashlib.sha256(p.read_bytes()).hexdigest()==r["sha256"]
 p=load(TASK/"frozen_prescription.json")
 g=load(ROOT/f["files"]["geometry"]["path"]);system=load(ROOT/f["files"]["system"]["path"])
 cfg=load(ROOT/f["files"]["uniform_config"]["path"]);mapping=load(ROOT/f["files"]["mapping"]["path"])
 checks["camera_exact"]=p["camera"]["native_geometry"]==g["camera"]
 checks["detector_exact"]=p["detector"]["geometry"]==g["detector"]
 checks["readout_exact"]=p["detector"]["readout_settings"]==cfg["detector"]
 checks["uniform_source_exact"]=p["sources"]["uniform"]==cfg["source"]
 s=p["source"]
 checks["active_slit_rotation_col"]=s["slit_um"]==[20,30] and s["slit_rotation_deg_once"]==-15 and s["f_col_mm"]==300
 H=np.array(mapping["optiland_to_design_rotation"])
 checks["coordinate_H_exact"]=np.array_equal(H,np.array(p["coordinates"]["optiland_to_design_rotation_H"]))
 checks["H_orthonormal"]=np.max(np.abs(H.T@H-np.eye(3)))<1e-12
 q,w=np.polynomial.legendre.leggauss(7);raw=np.array([(a,b) for a in q*.010 for b in q*.015])
 weights=np.array([a*b for a in w for b in w]);weights/=weights.sum()
 t=np.deg2rad(-15);rot=np.column_stack([raw[:,0]*np.cos(t)-raw[:,1]*np.sin(t),raw[:,0]*np.sin(t)+raw[:,1]*np.cos(t)])
 ai=unit([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);si=np.array(system["collimated_incident_direction"]);ci=unit(np.cross(si,ai))
 dirs=unit(si+rot[:,0,None]/300*ai+rot[:,1,None]/300*ci)
 checks["slit_GL7_nodes"]=np.allclose(raw,s["slit_raw_nodes_mm"],rtol=0,atol=1e-15)
 checks["slit_GL7_weights"]=np.allclose(weights,s["slit_weights"],rtol=0,atol=1e-15)
 checks["slit_rotation_once"]=np.allclose(rot,s["slit_rotated_nodes_mm"],rtol=0,atol=1e-15)
 checks["initial_directions_recomputed"]=np.allclose(dirs,s["directions_design_per_slit"],rtol=0,atol=1e-14)
 r,rw=np.polynomial.legendre.leggauss(4);ss=(r+1)/2;theta=np.arange(24)*2*np.pi/24
 xy=np.array([[12.5*np.sqrt(x)*np.cos(a),12.5*np.sqrt(x)*np.sin(a)] for x in ss for a in theta])
 wp=np.repeat((rw/2)/24,24);wp/=wp.sum()
 pos=np.column_stack([xy,np.full(96,-20)])@H.T
 checks["pupil_GL4x24_xy"]=np.allclose(xy,s["pupil_xy_opt_mm"],rtol=0,atol=1e-13)
 checks["pupil_initial_positions"]=np.allclose(pos,s["pupil_positions_design_mm"],rtol=0,atol=1e-13)
 checks["pupil_GL4x24_weights"]=np.allclose(wp,s["pupil_weights"],rtol=0,atol=1e-15)
 checks["combined_4704_weight_sum"]=len(weights)*len(wp)==4704 and abs(weights.sum()*wp.sum()-1)<1e-14
 mat=load(ROOT/f["files"]["material"]["path"])
 checks["material_exact"]=p["caf2"]["material"]==mat
 n=np.sqrt(1+sum(a*.4**2/(.4**2-b) for a,b in zip(mat["A"],mat["B_um2"])))
 checks["CaF2_n400_recomputed"]=abs(n-p["caf2"]["n_400nm"])<1e-14
 sg=np.asarray(system["reference_grating_out"]);h=np.asarray(system["prism_forward_normals"][0]);z=sg-np.dot(sg,h)*h
 v=z/n;internal=v+np.sqrt(1-np.dot(v,v))*h;c1=80*sg;c2=c1+45*internal
 checks["prism_entry_position"]=np.allclose(c1,p["prism"]["entry"]["center_design_mm"],rtol=0,atol=1e-12)
 checks["prism_exit_position"]=np.allclose(c2,p["prism"]["exit"]["center_design_mm"],rtol=0,atol=1e-12)
 with (ROOT/f["files"]["intervals"]["path"]).open(encoding="utf-8-sig",newline="") as fp: intervals=list(csv.DictReader(fp))
 with (ROOT/f["files"]["line_truth"]["path"]).open(encoding="utf-8-sig",newline="") as fp: truth=list(csv.DictReader(fp))
 checks["88_intervals_exact"]=len(intervals)==88 and intervals==p["routing"]["intervals"]
 checks["21_lines_exact"]=len(truth)==21 and truth==p["sources"]["line21"]["truth"]
 checks["corrected_reload_marker"]="REOPEN_AUDIT_OK" in (TASK/"stage0_reopen_v2_stdout.log").read_text(errors="replace")
 checks["historical_failed_audit_retained"]="nonfinite" in (TASK/"stage0_reopen_stdout.log").read_text(errors="replace")
 checks["minimum_mph_hash_bound"]=m["outputs"]["stage0_minimal_solved.mph"]["sha256"]==hashlib.sha256((TASK/"stage0_minimal_solved.mph").read_bytes()).hexdigest()
 checks={k:bool(v) for k,v in checks.items()}
 report={"task_id":m["task_id"],"stage":0,"status":"PASS_STAGE0_ARTIFACT_AND_PRESCRIPTION_CHECKS" if all(checks.values()) else "FAIL_STAGE0_ARTIFACT_AND_PRESCRIPTION_CHECKS","checks":checks,"scope":"Frozen source and artifact consistency only. Independent native reload is a separate required gate.",
         "stage0_manifest_sha256":hashlib.sha256((TASK/"stage0_manifest.json").read_bytes()).hexdigest()}
 out=Path(__file__).resolve().parent/"stage0_artifact_audit_v2.json"
 if out.exists(): raise FileExistsError(str(out))
 out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps({"status":report["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"output":str(out)},ensure_ascii=False))
 sys.exit(0 if all(checks.values()) else 1)
if __name__=="__main__":main()
