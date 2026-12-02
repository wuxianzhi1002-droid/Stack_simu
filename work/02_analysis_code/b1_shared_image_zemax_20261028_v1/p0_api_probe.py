"""Minimal no-trace test in a newly created, owned OpticStudio API instance."""
from __future__ import annotations

import json
import csv
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")


def main() -> int:
    report: dict[str, object] = {
        "task_id": "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01",
        "phase": "P0",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "python_executable": sys.executable,
        "opticstudio_install": str(INSTALL),
        "probe_scope": "CreateNewApplication only; read API license and empty PrimarySystem mode; no model, analysis, ray trace, PSF, POP or save",
        "prior_opticstudio_processes": "none observed immediately before probe",
        "own_application_created": False,
        "own_application_closed": False,
    }
    app = None
    try:
        tasklist = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=False)
        if tasklist.returncode != 0:
            raise RuntimeError(f"Could not verify pre-existing OpticStudio processes: {tasklist.stderr.strip()}")
        existing = [row[0] for row in csv.reader(tasklist.stdout.splitlines())
                    if row and any(token in row[0].lower() for token in ("opticstudio", "zemax", "zosapi"))]
        report["prelaunch_opticstudio_processes"] = existing
        if existing:
            raise RuntimeError("Pre-existing OpticStudio process detected; refusing to launch probe")
        if not (INSTALL / "OpticStudio.exe").is_file() or not (INSTALL / "ZOSAPI.dll").is_file():
            raise FileNotFoundError("OpticStudio executable or ZOSAPI.dll missing from registered install directory")
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(INSTALL / "ZOSAPI_NetHelper.dll"))
        import ZOSAPI_NetHelper
        initialized = bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)))
        report["zosapi_initializer"] = initialized
        if not initialized:
            raise RuntimeError("ZOSAPI_Initializer.Initialize returned false")
        clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll"))
        clr.AddReference(str(INSTALL / "ZOSAPI.dll"))
        import ZOSAPI
        connection = ZOSAPI.ZOSAPI_Connection()
        app = connection.CreateNewApplication()
        if app is None:
            raise RuntimeError("CreateNewApplication returned None")
        report["own_application_created"] = True
        report["application_type"] = str(app.GetType().FullName)
        report["api_license_valid"] = bool(app.IsValidLicenseForAPI)
        report["license_status"] = str(app.LicenseStatus)
        try:
            report["opticstudio_version"] = str(app.Version)
        except Exception as exc:
            report["opticstudio_version_read_error"] = repr(exc)
        try:
            report["primary_system_mode"] = str(app.PrimarySystem.Mode)
        except Exception as exc:
            report["primary_system_read_error"] = repr(exc)
        report["probe_passed"] = bool(report["api_license_valid"])
    except Exception:
        report["probe_passed"] = False
        report["error"] = traceback.format_exc()
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report["own_application_closed"] = True
            except Exception:
                report["close_error"] = traceback.format_exc()
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        (OUT / "p0_api_probe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report.get("probe_passed") and report.get("own_application_closed") else 1


if __name__ == "__main__":
    sys.exit(main())
