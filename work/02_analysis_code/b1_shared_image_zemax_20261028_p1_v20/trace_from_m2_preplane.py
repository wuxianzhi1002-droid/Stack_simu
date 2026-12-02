"""P1 v20: replay native M1-to-pre-M2 intersections as direct rays from surface 5."""
from __future__ import annotations
import csv,hashlib,importlib.util,json,subprocess,traceback
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
TRACE=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v16/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v20"
spec=importlib.util.spec_from_file_location("b1_helpers_v20",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
ts=importlib.util.spec_from_file_location("b1_trace_v16",TRACE);t=importlib.util.module_from_spec(ts);ts.loader.exec_module(t)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def trace_start5(Z,s,wave,raw5):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(raw5),Z.Tools.RayTrace.RaysType.Real,5,6)
        for a in raw5:
            data.AddRay(1,*[float(x) for x in a[4:10]])
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():raise RuntimeError("StartReadingResults false")
        out=[]
        for _ in raw5:
            v=data.ReadNextResult(0,0,0,*([0.]*10))
            out.append([bool(v[0]),int(v[1]),int(v[2]),int(v[3]),*[float(x) for x in v[4:]]])
        return out
    finally:tool.Close()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v20 output exists; preserve and increment")
    ps=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    existing=[p for p in ps if any(k in p.lower() for k in ("opticstudio","zemax","zosapi"))]
    r={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v20",
      "purpose":"Isolate M2 direct ray intersection by replaying v17's native surface-5 results from startSurface=5",
      "model":str(MODEL),"model_sha256":sha(MODEL),"trace_logic":str(TRACE),"trace_logic_sha256":sha(TRACE),
      "preexisting_processes":existing,"cases":[],"errors":[]}
    app=None
    try:
        if existing:raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile failed")
        r.update({"opticstudio_version":str(app.OpticStudioVersion),"license_valid":bool(app.IsValidLicenseForAPI)})
        fields=[{"name":"C","kind":"roi_center","x_mm":0.,"y_mm":0.}]
        pupils=h.make_pupils()
        fcsv=(OUT/"m2_surface5_replay.csv").open("w",newline="",encoding="utf-8")
        try:
            w=csv.writer(fcsv);w.writerow(["wave_nm","pupil","upstream_success","upstream_error","replay_success","replay_ray_number","replay_error","replay_vignette","x","y","z","l","m","n","l2","m2","n2","intensity"])
            for wave in (200.,400.,600.):
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                rays,vals=h.trace_to(Z,s,5,fields,pupils)
                raw5=np.asarray(vals,float)
                replay=trace_start5(Z,s,wave,raw5)
                valid=0
                for p,v0,v1 in zip(pupils,vals,replay):
                    w.writerow([wave,p["id"],int(v0[0]),v0[2],int(v1[0]),v1[1],v1[2],v1[3],*v1[4:]])
                    valid+=int(v1[0] and v1[2]==0)
                c={"wavelength_nm":wave,"upstream_end_surface5_valid":sum(bool(v[0]) and int(v[2])==0 for v in vals),"replayed_from_surface5_valid":valid,"total":len(vals),
                   "replay_errors":{str(k):sum(1 for v in replay if v[2]==k) for k in sorted(set(v[2] for v in replay))}}
                r["cases"].append(c);print(json.dumps(c),flush=True)
                (OUT/"replay_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        finally:fcsv.close()
    except Exception:r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();r["owned_instance_closed"]=True
            except Exception:r["owned_instance_close_error"]=traceback.format_exc()
        (OUT/"replay_report.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if not r["errors"] else 1

if __name__=="__main__":raise SystemExit(main())
