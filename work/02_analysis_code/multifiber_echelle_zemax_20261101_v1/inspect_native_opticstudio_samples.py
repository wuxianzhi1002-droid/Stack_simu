"""Read installed OpticStudio grating/prism examples without modifying them."""
from __future__ import annotations
import csv, hashlib, json, subprocess, traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1"
INSTALL=Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
SAMPLES=Path(r"D:\Users\wuxianzhi\Documents\Zemax\Samples\Sequential")
FILES={"grating":SAMPLES/"Diffractive components"/"Grating.zmx","prism":SAMPLES/"Miscellaneous"/"Apochromat_prism.zmx"}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def processes():
    p=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True)
    return [{"name":r[0],"pid":r[1] if len(r)>1 else ""} for r in csv.reader(p.stdout.splitlines()) if r and any(k in r[0].lower() for k in ("opticstudio","zemax","zosapi"))]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    r={"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","phase":"P0","started_utc":datetime.now(timezone.utc).isoformat(),"scope":"Read-only audit of installed native sample prescriptions via owned ZOS-API; no edits, saves or traces","samples":{},"preexisting_processes":processes(),"owned_application_created":False,"owned_application_closed":False}
    app=None
    try:
        if r["preexisting_processes"]: raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        from pythonnet import load
        load("netfx"); import clr
        clr.AddReference(str(INSTALL/"ZOSAPI_NetHelper.dll")); import ZOSAPI_NetHelper
        if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)): raise RuntimeError("ZOSAPI initialization failed")
        clr.AddReference(str(INSTALL/"ZOSAPI_Interfaces.dll")); clr.AddReference(str(INSTALL/"ZOSAPI.dll")); import ZOSAPI
        con=ZOSAPI.ZOSAPI_Connection(); app=con.CreateNewApplication()
        if app is None or not app.IsValidLicenseForAPI: raise RuntimeError("No valid API license")
        r["owned_application_created"]=True; r["opticstudio_version"]=str(app.OpticStudioVersion); r["license_status"]=str(app.LicenseStatus)
        for label,path in FILES.items():
            if not path.is_file():
                r["samples"][label]={"path":str(path),"exists":False}; continue
            s=app.PrimarySystem
            if not s.LoadFile(str(path),False): raise RuntimeError(f"LoadFile returned false: {path}")
            surfaces=[]
            for i in range(s.LDE.NumberOfSurfaces):
                row=s.LDE.GetSurfaceAt(i)
                surfaces.append({"index":i,"comment":str(row.Comment),"type":str(row.Type),"radius_mm":float(row.Radius),"thickness_mm":str(row.Thickness),"material":str(row.Material),"semi_diameter_mm":float(row.SemiDiameter),"parameters":{f"Par{j}":str(row.GetSurfaceCell(getattr(ZOSAPI.Editors.LDE.SurfaceColumn,f"Par{j}")).Value) for j in range(1,16)}})
            r["samples"][label]={"path":str(path),"sha256":sha(path),"surface_count":len(surfaces),"surfaces":surfaces}
        r["inspection_passed"]=bool(r["owned_application_created"] and all(v.get("exists") is not False for v in r["samples"].values()))
    except Exception: r["error"]=traceback.format_exc()
    finally:
        if app is not None:
            try: app.CloseApplication(); r["owned_application_closed"]=True
            except Exception: r["close_error"]=traceback.format_exc()
        try:r["post_close_processes"]=processes()
        except Exception:r["post_close_process_error"]=traceback.format_exc()
        r["finished_utc"]=datetime.now(timezone.utc).isoformat()
        (OUT/"p0_native_sample_audit.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(r,ensure_ascii=False))
    return 0 if r.get("inspection_passed") and r.get("owned_application_closed") else 1
if __name__=="__main__": raise SystemExit(main())
