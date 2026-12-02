"""P1 v39: native refined M1 collimation scan at the corrected object distance."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v36/b1_shared_image_nominal_two_oap_v36.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v39"
TILTS=np.arange(-50.,-39.99,.5);GAPS=np.arange(356.4,416.41,2.)
spec=importlib.util.spec_from_file_location("b1_helper_v39",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def processes():
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in rows if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]
def trace9(Z,s):
    pupils=h.make_pupils();tool=s.Tools.OpenBatchRayTrace()
    try:
        d=tool.CreateDirectUnpol(len(pupils),Z.Tools.RayTrace.RaysType.Real,0,3)
        for p in pupils:d.AddRay(1,0.,0.,0.,float(p["l"]),float(p["m"]),float(p["n"]))
        tool.RunAndWaitForCompletion()
        if not d.StartReadingResults():raise RuntimeError("StartReadingResults false")
        a=[]
        for _ in pupils:
            v=d.ReadNextResult(0,0,0,*([0.]*10));a.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return np.asarray(a,float)
    finally:tool.Close()
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v39 results exist; preserve and increment")
    rep={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v39","scope":"M1 native pupil-ray angular spread only","model_path":str(MODEL),"model_sha256":sha(MODEL),"tilt_deg":TILTS.tolist(),"surface0_thickness_mm":GAPS.tolist(),"target_object_to_M1_mm":406.4,"preexisting_processes":processes(),"cases":[],"errors":[]};app=None
    try:
        if rep["preexisting_processes"]:raise RuntimeError("OpticStudio occupied before scan")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile false")
        gaprow=s.LDE.GetSurfaceAt(0);tiltcell=s.LDE.GetSurfaceAt(2).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3)
        for gap in GAPS:
            gaprow.Thickness=float(gap)
            for tilt in TILTS:
                tiltcell.DoubleValue=float(tilt);s.UpdateStatus();r=trace9(Z,s);good=(r[:,0]==1)&(r[:,2]==0)&(r[:,3]==0);item={"surface0_thickness_mm":float(gap),"tilt_x_deg":float(tilt),"valid":int(good.sum()),"total":len(r)}
                if good.all():
                    R,o=h.frame(s,3);objR,obj0=h.frame(s,0);obj=obj0
                    d=r[:,7:10]@R.T;d/=np.linalg.norm(d,axis=1)[:,None];mean=d.sum(axis=0);mean/=np.linalg.norm(mean);angs=np.degrees(np.arccos(np.clip(d@mean,-1,1)))
                    item.update({"object_to_m1_vertex_mm":float(np.linalg.norm(o-obj)),"m1_vertex_global_mm":o.tolist(),"rms_direction_spread_deg":float(np.sqrt(np.mean(angs**2))),"max_direction_spread_deg":float(angs.max()),"mean_outgoing_global_direction":mean.tolist()})
                rep["cases"].append(item)
        valid=[c for c in rep["cases"] if c.get("valid")==9 and c.get("rms_direction_spread_deg") is not None]
        rep["best_by_direction_spread"]=min(valid,key=lambda x:x["rms_direction_spread_deg"],default=None);rep["opticstudio_version"]=str(app.OpticStudioVersion);rep["api_license_valid"]=bool(app.IsValidLicenseForAPI)
    except Exception:rep["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();rep["owned_instance_closed"]=True
            except Exception:rep["close_error"]=traceback.format_exc()
        (OUT/"m1_focus_collimation_sweep.json").write_text(json.dumps(rep,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if rep["cases"]:
        with (OUT/"m1_focus_collimation_sweep.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rep["cases"][0]));w.writeheader();w.writerows(rep["cases"])
    return 0 if rep.get("best_by_direction_spread") and not rep["errors"] else 1
if __name__=="__main__":raise SystemExit(main())
