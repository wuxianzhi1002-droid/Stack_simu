"""Saved P1 API introspection; own standalone instance only, no model or ray trace."""
from __future__ import annotations
import json, subprocess, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v1"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")

def main():
    app = None
    result = {"scope": "P1 API introspection only; no model, analysis or ray trace", "preexisting_processes": []}
    rows = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=True)
    result["preexisting_processes"] = [x for x in rows.stdout.splitlines() if "opticstudio" in x.lower() or "zemax" in x.lower() or "zosapi" in x.lower()]
    if result["preexisting_processes"]:
        raise RuntimeError("Refusing to connect/launch while an OpticStudio-related process exists")
    try:
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(INSTALL / "ZOSAPI_NetHelper.dll"))
        import ZOSAPI_NetHelper
        result["initialized"] = bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)))
        if not result["initialized"]: raise RuntimeError("ZOSAPI initializer failed")
        clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll")); clr.AddReference(str(INSTALL / "ZOSAPI.dll"))
        import ZOSAPI
        app = ZOSAPI.ZOSAPI_Connection().CreateNewApplication()
        result["license_valid"] = bool(app.IsValidLicenseForAPI)
        result["license_status"] = str(app.LicenseStatus)
        s = app.PrimarySystem
        result["system_mode"] = str(s.Mode)
        result["surface_type_enum"] = [str(v) for v in dir(ZOSAPI.Editors.LDE.SurfaceType) if not v.startswith("_")]
        result["coordinate_break_columns"] = [str(v) for v in dir(ZOSAPI.Editors.LDE.SurfaceColumn) if not v.startswith("_") and ("Par" in str(v) or "Thickness" in str(v))]
        result["batch_trace_methods"] = [str(m.Name) for m in s.Tools.OpenBatchRayTrace().GetType().GetMethods()]
        tool=s.Tools.OpenBatchRayTrace(); tool.Close()
        result["application_type"] = str(app.GetType().FullName)
        result["inspection_complete"] = True
    except Exception:
        result["inspection_complete"] = False; result["error"] = traceback.format_exc()
    finally:
        if app is not None:
            try: app.CloseApplication(); result["own_application_closed"] = True
            except Exception: result["close_error"] = traceback.format_exc()
        (OUT / "p1_api_inspection.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("inspection_complete") and result.get("own_application_closed") else 1

if __name__ == "__main__":
    raise SystemExit(main())
