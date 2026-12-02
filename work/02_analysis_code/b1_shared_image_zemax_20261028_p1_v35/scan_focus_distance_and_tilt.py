"""P1 v35: native M1 scan scored for both collimation and pointing at M2."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v27/b1_shared_image_nominal_two_oap_v27.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v35"
TILTS=np.arange(40.,50.01,.5)
OBJ_GAP=np.arange(356.4,416.41,2.)
spec=importlib.util.spec_from_file_location("b1_helper_v33",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def processes():
    a=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in a if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
def trace9(Z,s):
    pupils=h.make_pupils();tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(pupils),Z.Tools.RayTrace.RaysType.Real,0,3)
        for p in pupils:d.AddRay(1,0.,0.,0.,float(p["l"]),float(p["m"]),float(p["n"]))
        tool.RunAndWaitForCompletion()
        if not d.StartReadingResults():raise RuntimeError("StartReadingResults false")
        out=[]
        for _ in pupils:
            v=d.ReadNextResult(0,0,0,*([0.]*10));out.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(out,float)
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v33 results exist; preserve and increment")
    rep={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v35","scope":"native M1 collimation/pointing diagnostic only; no accepted model is changed","base_model":str(MODEL),"base_sha256":sha(MODEL),"preexisting_processes":processes(),"surface0_thickness_mm_grid":OBJ_GAP.tolist(),"surface2_tilt_x_deg_grid":TILTS.tolist(),"derived_nominal_object_to_M1_distance_mm":406.4,"derived_surface0_thickness_target_mm":386.4,"cases":[],"errors":[]}
    app=None
    try:
        if rep["preexisting_processes"]:raise RuntimeError("OpticStudio occupied before scan")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile false")
        tcell=s.LDE.GetSurfaceAt(2).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3)
        gaprow=s.LDE.GetSurfaceAt(0)
        for gap in OBJ_GAP:
            gaprow.Thickness=float(gap)
            for tilt in TILTS:
                tcell.DoubleValue=float(tilt);s.UpdateStatus();r=trace9(Z,s)
                good=(r[:,0]==1)&(r[:,2]==0)&(r[:,3]==0)
                item={"surface0_thickness_mm":float(gap),"surface2_tilt_x_deg":float(tilt),"valid":int(good.sum()),"total":len(r)}
                if good.all():
                    R,o=h.frame(s,3);p=r[:,4:7]@R.T+o;d=r[:,7:10]@R.T;_,m2=h.frame(s,6);delta=m2-p
                    cand=np.stack([d,-d],axis=1);dots=np.sum(cand*delta[:,None,:],axis=2);d=cand[np.arange(len(r)),np.argmax(dots,axis=1)];d/=np.linalg.norm(d,axis=1)[:,None]
                    mean=d.sum(axis=0);mean/=np.linalg.norm(mean);ang=np.degrees(np.arccos(np.clip(d@mean,-1,1)))
                    target=m2-o;target/=np.linalg.norm(target);pointing=float(np.degrees(np.arccos(np.clip(np.dot(mean,target),-1,1))))
                    _,obj0=h.frame(s,0);dist=float(np.linalg.norm(o-obj0))
                    item.update({"rms_angular_deviation_deg":float(np.sqrt(np.mean(ang**2))),"max_angular_deviation_deg":float(ang.max()),"pointing_error_to_actual_m2_vertex_deg":pointing,"combined_collimation_pointing_score_deg":float(np.hypot(np.sqrt(np.mean(ang**2)),pointing)),"object_to_m1_vertex_distance_mm":dist,"m1_vertex_global_mm":o.tolist(),"m2_vertex_global_mm":m2.tolist(),"mean_outgoing_global_direction":mean.tolist(),"target_direction_to_m2":target.tolist()})
                rep["cases"].append(item)
        rep["best_by_combined_collimation_and_pointing"]=min((x for x in rep["cases"] if x.get("valid")==9),key=lambda x:x["combined_collimation_pointing_score_deg"],default=None)
        rep["opticstudio_version"]=str(app.OpticStudioVersion);rep["api_license_valid"]=bool(app.IsValidLicenseForAPI)
    except Exception:rep["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();rep["owned_instance_closed"]=True
            except Exception:rep["close_error"]=traceback.format_exc()
        (OUT/"m1_object_distance_tilt_sweep.json").write_text(json.dumps(rep,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if rep["cases"]:
        with (OUT/"m1_object_distance_tilt_sweep.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rep["cases"][0]));w.writeheader();w.writerows(rep["cases"])
    return 0 if rep.get("best_by_combined_collimation_and_pointing") and not rep["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
