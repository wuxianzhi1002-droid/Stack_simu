"""Read OpticStudio API surface enums and known local material catalog roots; no trace."""
from __future__ import annotations
import csv, json, subprocess, traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1"
INSTALL=Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
CATALOG_CANDIDATES=[
    Path(r"C:\Users\Public\Documents\Zemax\Glasscat"),
    Path(r"C:\Users\Public\Documents\Ansys Zemax\Glasscat"),
    INSTALL/"ZemaxData"/"Glasscat",
    INSTALL/"Glasscat",
]

def existing_zemax_processes():
    p=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True)
    return [{"name":r[0],"pid":r[1] if len(r)>1 else ""} for r in csv.reader(p.stdout.splitlines()) if r and any(x in r[0].lower() for x in ("opticstudio","zemax","zosapi"))]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    r={"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","phase":"P0","started_utc":datetime.now(timezone.utc).isoformat(),"scope":"API enum introspection and local catalog path existence only; no system edits, traces, PSF or POP","preexisting_processes":existing_zemax_processes(),"owned_application_created":False,"owned_application_closed":False,"surface_type_members":[],"catalog_roots":[]}
    app=None
    try:
        if r["preexisting_processes"]: raise RuntimeError("Pre-existing OpticStudio process; refusing to start")
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(INSTALL/"ZOSAPI_NetHelper.dll")); import ZOSAPI_NetHelper
        if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)): raise RuntimeError("ZOSAPI initializer false")
        clr.AddReference(str(INSTALL/"ZOSAPI_Interfaces.dll")); clr.AddReference(str(INSTALL/"ZOSAPI.dll")); import ZOSAPI
        con=ZOSAPI.ZOSAPI_Connection(); app=con.CreateNewApplication()
        if app is None or not app.IsValidLicenseForAPI: raise RuntimeError("No valid owned API application/license")
        r["owned_application_created"]=True; r["version"]=str(app.OpticStudioVersion); r["license_status"]=str(app.LicenseStatus)
        enum=ZOSAPI.Editors.LDE.SurfaceType
        r["surface_type_members"]=[n for n in dir(enum) if not n.startswith("_")]
        r["surface_type_members"]=[x for x in r["surface_type_members"] if any(k in x.lower() for k in ("grating","prism","coordinate","standard","toric","conic","paraxial","even"))]
    except Exception: r["error"]=traceback.format_exc()
    finally:
        if app is not None:
            try: app.CloseApplication(); r["owned_application_closed"]=True
            except Exception: r["close_error"]=traceback.format_exc()
        for p in CATALOG_CANDIDATES:
            r["catalog_roots"].append({"path":str(p),"exists":p.exists(),"file_count":sum(1 for _ in p.glob("*.AGF")) if p.is_dir() else 0})
        r["finished_utc"]=datetime.now(timezone.utc).isoformat()
        (OUT/"p0_native_surface_catalog.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(r,ensure_ascii=False))
    return 0 if r.get("owned_application_created") and not r.get("error") and r.get("owned_application_closed") else 1
if __name__=="__main__": raise SystemExit(main())
