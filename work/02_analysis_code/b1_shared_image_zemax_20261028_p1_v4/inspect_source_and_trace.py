"""Inspect the approved OAP source file and trace a small native baseline set.

This is a new, non-destructive P1 diagnostic. It writes only to the paired
v4 result folder and closes only the OpticStudio standalone instance it owns.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
SOURCE = ROOT / "work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v4"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def connect():
    from pythonnet import load
    load("netfx")
    import clr
    clr.AddReference(str(INSTALL / "ZOSAPI_NetHelper.dll"))
    import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):
        raise RuntimeError("ZOSAPI initializer returned false")
    clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll"))
    clr.AddReference(str(INSTALL / "ZOSAPI.dll"))
    import ZOSAPI
    connection = ZOSAPI.ZOSAPI_Connection()
    app = connection.CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI:
        raise RuntimeError("Standalone API application/license unavailable")
    return ZOSAPI, connection, app


def frame(system, index):
    raw = system.LDE.GetGlobalMatrix(index, *([0.0] * 12))
    if not raw[0]:
        raise RuntimeError(f"GetGlobalMatrix failed at surface {index}")
    vals = [float(v) for v in raw[1:]]
    import numpy as np
    return np.asarray(vals[:9]).reshape(3, 3), np.asarray(vals[9:12])


def trace(Z, system, surface, xy):
    import numpy as np
    tool = system.Tools.OpenBatchRayTrace()
    if tool is None:
        raise RuntimeError("OpenBatchRayTrace returned None")
    try:
        data = tool.CreateNormUnpol(len(xy), Z.Tools.RayTrace.RaysType.Real, surface)
        mode = __import__("System").Enum.Parse(Z.Tools.RayTrace.OPDMode, "None")
        for x, y in xy:
            data.AddRay(1, 0.0, 0.0, float(x), float(y), mode)
        tool.RunAndWaitForCompletion()
        data.StartReadingResults()
        return np.asarray([[float(v) for v in data.ReadNextResult(0, 0, 0, *([0.0] * 11))]
                           for _ in xy], dtype=float)
    finally:
        tool.Close()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {
        "scope": "Read source OAP model, global frames, and minimal native ray baseline; no source edits.",
        "source": str(SOURCE), "source_sha256_before": sha(SOURCE),
        "python": sys.version, "executable": sys.executable,
        "optics_installation": str(INSTALL), "preexisting_processes": [],
        "wavelengths_nm": [200.0, 400.0, 600.0], "cases": [],
    }
    ps = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=True)
    report["preexisting_processes"] = [line for line in ps.stdout.splitlines()
        if any(k in line.lower() for k in ("opticstudio", "zemax", "zosapi"))]
    if report["preexisting_processes"]:
        raise RuntimeError("Pre-existing OpticStudio process found; refusing to launch")
    app = None
    try:
        import numpy as np
        Z, connection, app = connect()
        system = app.PrimarySystem
        if not system.LoadFile(str(SOURCE), False):
            raise RuntimeError("LoadFile returned false")
        report.update({"license_valid": bool(app.IsValidLicenseForAPI),
                       "license_status": str(app.LicenseStatus),
                       "system_mode": str(system.Mode),
                       "surface_count": int(system.LDE.NumberOfSurfaces)})
        surface_rows = []
        for i in range(system.LDE.NumberOfSurfaces):
            row = system.LDE.GetSurfaceAt(i)
            R, o = frame(system, i)
            surface_rows.append({"index": i, "type": str(row.TypeName), "comment": str(row.Comment),
                "radius_mm": float(row.Radius), "conic": float(row.Conic),
                "thickness_mm": float(row.Thickness), "material": str(row.Material),
                "semi_diameter_mm": float(row.SemiDiameter), "global_rotation_row_major": R.ravel().tolist(),
                "global_origin_mm": o.tolist()})
        report["surfaces"] = surface_rows
        sample = [(0.0, 0.0), (-0.01, 0.0), (0.01, 0.0), (0.0, -0.01), (0.0, 0.01)]
        with (OUT / "source_native_trace.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["wavelength_nm", "end_surface", "ray", "status", "error", "vigcode",
                             "x_local", "y_local", "z_local", "l_local", "m_local", "n_local",
                             "normal_x_local", "normal_y_local", "normal_z_local", "opl_mm"])
            for wave_nm in report["wavelengths_nm"]:
                system.SystemData.Wavelengths.GetWavelength(1).Wavelength = wave_nm / 1000.0
                system.UpdateStatus()
                for end_surface in (1, 2, 3, 4, 5):
                    rays = trace(Z, system, end_surface, sample)
                    R, o = frame(system, end_surface)
                    global_pos = rays[:, 4:7] @ R.T + o
                    global_dir = rays[:, 7:10] @ R.T
                    global_norm = rays[:, 10:13] @ R.T
                    report["cases"].append({"wavelength_nm": wave_nm, "end_surface": end_surface,
                        "status": rays[:, 0].astype(int).tolist(), "error": rays[:, 2].astype(int).tolist(),
                        "vigcode": rays[:, 3].astype(int).tolist(), "global_position_mm": global_pos.tolist(),
                        "global_direction": global_dir.tolist(), "global_normal": global_norm.tolist(),
                        "opl_mm": rays[:, 13].tolist()})
                    for ir, ray in enumerate(rays):
                        writer.writerow([wave_nm, end_surface, ir, *ray.tolist()[:14]])
        report["source_sha256_after"] = sha(SOURCE)
        report["source_unchanged"] = report["source_sha256_before"] == report["source_sha256_after"]
        report["trace_rows"] = sum(len(c["status"]) for c in report["cases"])
        report["success"] = report["source_unchanged"] and all(
            all(s == 1 for s in c["status"]) and all(e == 0 for e in c["error"])
            for c in report["cases"])
    except Exception:
        report["success"] = False
        report["error"] = traceback.format_exc()
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report["owned_application_closed"] = True
            except Exception:
                report["owned_application_close_error"] = traceback.format_exc()
        (OUT / "source_native_inspection.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("success", "license_valid", "license_status",
        "surface_count", "trace_rows", "source_unchanged", "error", "owned_application_closed")},
        ensure_ascii=False, indent=2))
    return 0 if report.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
