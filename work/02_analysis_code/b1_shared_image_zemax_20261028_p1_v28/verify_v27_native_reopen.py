"""P1 v28: fresh OpticStudio reopen/readback for the preserved v27 OAP model."""
from __future__ import annotations
import hashlib,importlib.util,json,subprocess,time,traceback
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HELPER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v13/trace_shared_image.py"
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v27/b1_shared_image_nominal_two_oap_v27.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v28"
EXPECTED={3:(-406.4,-406.4),6:(812.8,812.8)}
spec=importlib.util.spec_from_file_location("b1_helper_v28",HELPER);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def processes():
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True).stdout.splitlines()
    return [x for x in rows if any(k in x.lower() for k in ("opticstudio","zemax","zosapi"))]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError("v28 results exist; preserve and increment")
    report={"task_id":"TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01","phase":"P1","version":"v28",
            "purpose":"independent fresh-instance reopen/readback of v27; no ray tracing",
            "model_path":str(MODEL),"model_sha256":sha(MODEL) if MODEL.is_file() else None,
            "preexisting_processes":processes(),"checks":{},"errors":[]}
    app=None
    try:
        if not MODEL.is_file():raise FileNotFoundError(MODEL)
        if report["preexisting_processes"]:raise RuntimeError("OpticStudio process existed before this probe; refusing")
        Z,con,app=h.connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError("LoadFile returned false")
        report["checks"]["version"]=str(app.OpticStudioVersion)
        report["checks"]["api_license_valid"]=bool(app.IsValidLicenseForAPI)
        report["checks"]["reopen_surface_readback"]=[]
        for idx,(radius,y0) in EXPECTED.items():
            row=s.LDE.GetSurfaceAt(idx)
            R,o=h.frame(s,idx)
            got={"surface_index":idx,"radius_mm":float(row.Radius),"conic":float(row.Conic),
                 "OACF_Y0_mm":float(row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue),
                 "global_vertex_mm":o.tolist(),"global_rotation":R.tolist()}
            got["pass"]=abs(got["radius_mm"]-radius)<1e-9 and abs(got["OACF_Y0_mm"]-y0)<1e-9 and abs(got["conic"]+1)<1e-12
            report["checks"]["reopen_surface_readback"].append(got)
        R8,o8=h.frame(s,8);report["checks"]["image_frame"]={"origin_mm":o8.tolist(),"rotation":R8.tolist()}
    except Exception:report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:app.CloseApplication();report["owned_instance_close_returned"]=True
            except Exception:report["close_error"]=traceback.format_exc()
    # CloseApplication can take a short interval to release its process. Only wait on
    # processes created after the empty pre-check; never terminate a process here.
    before=set(report["preexisting_processes"])
    for _ in range(40):
        now=processes();new=[x for x in now if x not in before]
        if not new:break
        time.sleep(.5)
    report["post_close_processes"]=processes()
    report["reopen_pass"]=bool(not report["errors"] and report["checks"].get("api_license_valid") and all(x["pass"] for x in report["checks"].get("reopen_surface_readback",[])) and len(report["checks"].get("reopen_surface_readback",[]))==2 and not report["post_close_processes"])
    report["model_sha256_after"]=sha(MODEL) if MODEL.is_file() else None
    report["model_unchanged"]=report["model_sha256"]==report["model_sha256_after"]
    (OUT/"v27_reopen_verification.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False),flush=True)
    return 0 if report["reopen_pass"] and report["model_unchanged"] else 1

if __name__=="__main__":raise SystemExit(main())
