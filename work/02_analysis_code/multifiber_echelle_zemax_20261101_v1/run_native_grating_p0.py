"""P0 native OpticStudio reflective diffraction-grating equation check."""
from __future__ import annotations
import csv, hashlib, json, math, subprocess, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1"
MODEL_DIR=ROOT/"work/01_simulation_models/multifiber_echelle_zemax_20261101_v1"
MODEL=MODEL_DIR/"p0_native_reflective_grating_79lpm.zmx"
INSTALL=Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
LINES_PER_UM=0.079
WAVELENGTH_UM=0.4
TOL_RAD=1.0e-7

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def processes():
    p=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True)
    return [{"name":r[0],"pid":r[1] if len(r)>1 else ""} for r in csv.reader(p.stdout.splitlines()) if r and any(k in r[0].lower() for k in ("opticstudio","zemax","zosapi"))]
def frame(s,index):
    raw=s.LDE.GetGlobalMatrix(index,*([0.0]*12))
    if not raw[0]: raise RuntimeError(f"GetGlobalMatrix failed at surface {index}")
    a=np.asarray([float(v) for v in raw[1:]],float)
    return a[:9].reshape(3,3),a[9:12]
def connect():
    from pythonnet import load
    load("netfx"); import clr
    clr.AddReference(str(INSTALL/"ZOSAPI_NetHelper.dll")); import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)): raise RuntimeError("ZOSAPI initializer false")
    clr.AddReference(str(INSTALL/"ZOSAPI_Interfaces.dll")); clr.AddReference(str(INSTALL/"ZOSAPI.dll")); import ZOSAPI
    con=ZOSAPI.ZOSAPI_Connection(); app=con.CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI: raise RuntimeError("Owned OpticStudio API license invalid")
    return ZOSAPI,app

def vector_reference(alpha_deg, wavelength_um, order, density_lines_per_um):
    alpha=math.radians(alpha_deg)
    sin_beta=order*wavelength_um*density_lines_per_um-math.sin(alpha)
    if abs(sin_beta)>1: return {"propagating":False,"sin_beta":sin_beta}
    beta=math.asin(sin_beta)
    return {"propagating":True,"sin_beta":sin_beta,"beta_deg":math.degrees(beta),
            "outgoing_global_direction":[math.sin(beta),0.0,-math.cos(beta)]}

def trace_one(Z,system,order,alpha_deg):
    row=system.LDE.GetSurfaceAt(1)
    row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).IntegerValue=int(order)
    alpha=math.radians(alpha_deg); n=math.cos(alpha); l=math.sin(alpha)
    # Object surface is 100 mm upstream; aim the tilted chief ray at the grating vertex.
    x0=-100.0*math.tan(alpha)
    tool=system.Tools.OpenBatchRayTrace()
    if tool is None: raise RuntimeError("OpenBatchRayTrace returned None")
    try:
        data=tool.CreateDirectUnpol(1,Z.Tools.RayTrace.RaysType.Real,0,1)
        data.AddRay(1,float(x0),0.0,0.0,float(l),0.0,float(n))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults(): raise RuntimeError("StartReadingResults false")
        vals=data.ReadNextResult(0,0,0,*([0.0]*10))
        raw=[float(x) for x in vals[4:14]]
        local_R,origin=frame(system,1)
        raw_dir=np.asarray(raw[3:6],float)
        # OpticStudio reports sequential direction cosines in its post-reflection frame;
        # convert one reflective interaction to physical propagation direction.
        physical_local=-raw_dir
        physical_global=local_R@physical_local
        pos_global=local_R@np.asarray(raw[0:3],float)+origin
        reference=vector_reference(alpha_deg,WAVELENGTH_UM,order,LINES_PER_UM)
        reference_global=np.asarray(reference["outgoing_global_direction"],float) if reference["propagating"] else None
        angle_error=None if reference_global is None else math.acos(float(np.clip(np.dot(physical_global,reference_global)/np.linalg.norm(physical_global),-1,1)))
        return {"order":int(order),"alpha_deg":alpha_deg,"success":bool(vals[0]),"error_code":int(vals[1]),"vignette_code":int(vals[2]),
                "raw_values":raw,"position_global_mm":pos_global.tolist(),"direction_raw_local":raw_dir.tolist(),
                "direction_physical_global":physical_global.tolist(),"reference":reference,
                "angle_error_rad":angle_error,"angle_tolerance_rad":TOL_RAD,
                "direction_check_pass":bool(vals[0] and reference["propagating"] and angle_error is not None and angle_error<=TOL_RAD)}
    finally: tool.Close()

def main():
    if MODEL.exists(): raise FileExistsError(f"Preserve existing model; increment version: {MODEL}")
    r={"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","report_id":"REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","phase":"P0","version":"v1","started_utc":datetime.now(timezone.utc).isoformat(),
       "scope":"One native reflective DGRATING surface, direct ray direction only; no optimization, PSF, POP, full-field or detector simulation","install":str(INSTALL),"density_lines_per_um":LINES_PER_UM,"wavelength_um":WAVELENGTH_UM,
       "input_processes":processes(),"cases":[],"owned_application_created":False,"owned_application_closed":False,"errors":[]}
    app=None
    try:
        if r["input_processes"]: raise RuntimeError("Pre-existing OpticStudio/Zemax process; refusing to start")
        Z,app=connect(); r["owned_application_created"]=True; r["opticstudio_version"]=str(app.OpticStudioVersion); r["license_status"]=str(app.LicenseStatus)
        s=app.PrimarySystem; s.New(False)
        s.SystemData.Wavelengths.GetWavelength(1).Wavelength=WAVELENGTH_UM
        s.LDE.GetSurfaceAt(0).Thickness=100.0
        s.LDE.InsertNewSurfaceAt(1)
        g=s.LDE.GetSurfaceAt(1)
        g.ChangeType(g.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.DiffractionGrating))
        g.Material="MIRROR"
        g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=LINES_PER_UM
        g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).IntegerValue=1
        g.SemiDiameter=90.0
        g.Comment="P0 native reflective grating equation test; 79 lines/mm = 0.079 lines/um"
        s.LDE.GetSurfaceAt(2).Thickness=100.0
        s.UpdateStatus()
        for alpha_deg in (30.0,63.435):
            orders=(0,-1,1) if alpha_deg==30.0 else (56,57,58)
            for order in orders:
                r["cases"].append(trace_one(Z,s,order,alpha_deg))
        saved=bool(s.SaveAs(str(MODEL)))
        r["model_saved"]=saved and MODEL.is_file(); r["model_path"]=str(MODEL); r["model_sha256"]=sha(MODEL) if MODEL.exists() else None
        r["surface_readback"]={"type":str(g.Type),"density_lines_per_um":float(g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue),
                               "order_after_cases":int(g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).IntegerValue),"material":str(g.Material),"semi_diameter_mm":float(g.SemiDiameter)}
        r["all_case_direction_checks_pass"]=bool(len(r["cases"])==6 and all(c["direction_check_pass"] for c in r["cases"]))
    except Exception:
        r["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try: app.CloseApplication(); r["owned_application_closed"]=True
            except Exception: r["close_error"]=traceback.format_exc()
        try:r["post_close_processes"]=processes()
        except Exception:r["post_close_process_error"]=traceback.format_exc()
        r["finished_utc"]=datetime.now(timezone.utc).isoformat()
        (OUT/"p0_native_grating_trace.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(r,ensure_ascii=False))
    return 0 if r.get("model_saved") and r.get("all_case_direction_checks_pass") and not r["errors"] else 1
if __name__=="__main__": raise SystemExit(main())
