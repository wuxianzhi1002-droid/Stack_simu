"""P1 v2 read-only introspection of a self-owned empty Zemax sequential system."""
from __future__ import annotations
import json, subprocess, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v2"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")

def names(obj):
    try: return sorted(str(m.Name) for m in obj.GetType().GetMethods())
    except Exception: return []

def main():
    app=None
    result={"scope":"P1 API introspection on own empty sequential system; no trace", "preexisting_processes":[]}
    rows=subprocess.run(["tasklist.exe","/FO","CSV","/NH"],capture_output=True,text=True,check=True)
    result["preexisting_processes"]=[x for x in rows.stdout.splitlines() if any(t in x.lower() for t in ("opticstudio","zemax","zosapi"))]
    if result["preexisting_processes"]: raise RuntimeError("Refusing to launch beside another OpticStudio process")
    try:
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(INSTALL/"ZOSAPI_NetHelper.dll")); import ZOSAPI_NetHelper
        result["initialized"]=bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)))
        if not result["initialized"]: raise RuntimeError("ZOSAPI initializer failed")
        clr.AddReference(str(INSTALL/"ZOSAPI_Interfaces.dll")); clr.AddReference(str(INSTALL/"ZOSAPI.dll")); import ZOSAPI
        app=ZOSAPI.ZOSAPI_Connection().CreateNewApplication()
        result["license_valid"]=bool(app.IsValidLicenseForAPI);result["license_status"]=str(app.LicenseStatus)
        s=app.PrimarySystem;s.New(False);lde=s.LDE
        result["mode"]=str(s.Mode);result["surface_count"]=int(lde.NumberOfSurfaces)
        result["system_methods"]=[m for m in names(s) if any(k in m for k in ("Ray","Save","Load","Update","New"))]
        result["lde_methods"]=[m for m in names(lde) if any(k in m for k in ("Surface","Global","Insert"))]
        surf=lde.GetSurfaceAt(0)
        result["surface_methods"]=[m for m in names(surf) if any(k in m for k in ("Surface","Cell","Aperture","Type"))]
        result["surface_type"] = str(surf.Type)
        result["raytrace_methods"]=sorted(str(m.Name) for m in s.Tools.GetType().GetMethods() if "RayTrace" in str(m.Name) or "Batch" in str(m.Name))
        result["inspection_complete"]=True
    except Exception:
        result["inspection_complete"]=False;result["error"]=traceback.format_exc()
    finally:
        if app is not None:
            try:app.CloseApplication();result["own_application_closed"]=True
            except Exception:result["close_error"]=traceback.format_exc()
        (OUT/"p1_api_inspection.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result.get("inspection_complete") and result.get("own_application_closed") else 1
if __name__=="__main__":raise SystemExit(main())
