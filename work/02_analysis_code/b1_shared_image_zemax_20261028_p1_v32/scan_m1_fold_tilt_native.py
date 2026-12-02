"""P1 v32: native no-save diagnostic sweep of the first OAP fold tilt."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v27/b1_shared_image_nominal_two_oap_v27.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v32"
ANGLES=list(np.arange(-65.,66.,1.))
spec=importlib.util.spec_from_file_location("b1_helper_v31",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def processes():
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in rows if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
def trace9(Z,s):
    pupils=h.make_pupils(); tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(pupils),Z.Tools.RayTrace.RaysType.Real,0,3)
        for p in pupils:data.AddRay(1,0.,0.,0.,float(p["l"]),float(p["m"]),float(p["n"]))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():raise RuntimeError("StartReadingResults false")
        a=[]
        for _ in pupils:
            v=data.ReadNextResult(0,0,0,*([0.]*10));a.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(a,float)
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v31 output exists; preserve and increment")
    existing=processes(); report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v32","model_path":str(MODEL),"model_sha256":sha(MODEL),"preexisting_processes":existing,"tilt_parameter":"surface 2 CBreak Par3 (Tilt About X)","angles_deg":ANGLES,"cases":[],"errors":[]}
    app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile false")
        row=s.LDE.GetSurfaceAt(2);cell=row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3)
        m2R,m2o=h.frame(s,6)
        for angle in ANGLES:
            cell.DoubleValue=float(angle);s.UpdateStatus();r=trace9(Z,s)
            good=(r[:,0]==1)&(r[:,2]==0)&(r[:,3]==0)
            if not good.all():
                report["cases"].append({"tilt_x_deg":float(angle),"valid":int(good.sum()),"total":len(r)});continue
            R1,o1=h.frame(s,3);pos=r[:,4:7]@R1.T+o1;d=r[:,7:10]@R1.T
            delta=m2o-pos;candidates=np.stack([d,-d],axis=1)
            dot=np.sum(candidates*delta[:,None,:],axis=2);chosen=candidates[np.arange(len(r)),np.argmax(dot,axis=1)]
            chosen/=np.linalg.norm(chosen,axis=1)[:,None]
            mean=chosen.sum(axis=0);mean/=np.linalg.norm(mean)
            ang=np.degrees(np.arccos(np.clip(chosen@mean,-1,1)))
            xy=pos[:,:2];ctr=xy.mean(axis=0);rad=np.linalg.norm(xy-ctr,axis=1)
            report["cases"].append({"tilt_x_deg":float(angle),"valid":int(good.sum()),"total":len(r),"m1_vertex_global_mm":o1.tolist(),"mean_outgoing_global_direction":mean.tolist(),"rms_angular_deviation_deg":float(np.sqrt(np.mean(ang**2))),"max_angular_deviation_deg":float(ang.max()),"m1_pupil_hit_radius_rms_mm":float(np.sqrt(np.mean(rad**2))),"m1_pupil_hit_radius_max_mm":float(rad.max())})
        valid=[c for c in report["cases"] if c.get("valid")==c.get("total") and c.get("rms_angular_deviation_deg") is not None]
        report["best_by_rms_collimation"]=min(valid,key=lambda x:x["rms_angular_deviation_deg"]) if valid else None
        report["opticstudio_version"]=str(app.OpticStudioVersion);report["api_license_valid"]=bool(app.IsValidLicenseForAPI)
    except Exception:report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_closed"]=True
            except Exception:report["close_error"]=traceback.format_exc()
        (OUT/"m1_fold_tilt_sweep.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if report.get("best_by_rms_collimation"):
        with (OUT/"m1_fold_tilt_sweep.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(report["cases"][0]));w.writeheader();w.writerows(report["cases"])
    return 0 if report.get("best_by_rms_collimation") and not report["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
