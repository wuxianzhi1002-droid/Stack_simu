"""Owned no-trace OpticStudio/ZOS-API availability check for multifiber Echelle P0."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1"
INSTALL_CANDIDATES = [
    Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00"),
    Path(r"D:\Program Files\Zemax2024R1"),
    Path(r"D:\Program Files\Ansys Zemax OpticStudio 2025 R1.00"),
]


def process_snapshot() -> list[dict[str, str]]:
    result = subprocess.run(
        ["tasklist.exe", "/FO", "CSV", "/NH"],
        capture_output=True, text=True, check=True,
    )
    rows = []
    for row in csv.reader(result.stdout.splitlines()):
        if row and any(key in row[0].lower() for key in ("opticstudio", "zemax", "zosapi")):
            rows.append({"image_name": row[0], "pid": row[1] if len(row) > 1 else ""})
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict[str, object] = {
        "task_id": "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
        "report_id": "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
        "phase": "P0",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "python_executable": sys.executable,
        "scope": "Read-only installation/API license check in a newly owned empty system; no model load, edits, save, ray trace, PSF, POP, or existing-instance interaction.",
        "own_application_created": False,
        "own_application_closed": False,
        "api_license_valid": False,
    }
    app = None
    try:
        pre = process_snapshot()
        report["prelaunch_opticstudio_processes"] = pre
        if pre:
            raise RuntimeError("Pre-existing OpticStudio/Zemax process detected; refusing to start API probe")
        install = next((p for p in INSTALL_CANDIDATES if (p / "ZOSAPI.dll").is_file()), None)
        report["install_candidates"] = [
            {"path": str(p), "exists": p.exists(), "zosapi_exists": (p / "ZOSAPI.dll").is_file(),
             "exe_exists": (p / "OpticStudio.exe").is_file()}
            for p in INSTALL_CANDIDATES
        ]
        if install is None:
            raise FileNotFoundError("No candidate OpticStudio install contains ZOSAPI.dll")
        report["install_root"] = str(install)
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(install / "ZOSAPI_NetHelper.dll"))
        import ZOSAPI_NetHelper
        initialized = bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(install)))
        report["zosapi_initializer"] = initialized
        if not initialized:
            raise RuntimeError("ZOSAPI initializer returned false")
        clr.AddReference(str(install / "ZOSAPI_Interfaces.dll"))
        clr.AddReference(str(install / "ZOSAPI.dll"))
        import ZOSAPI
        connection = ZOSAPI.ZOSAPI_Connection()
        app = connection.CreateNewApplication()
        if app is None:
            raise RuntimeError("CreateNewApplication returned None")
        report["own_application_created"] = True
        report["opticstudio_version"] = str(app.OpticStudioVersion)
        report["api_license_valid"] = bool(app.IsValidLicenseForAPI)
        report["license_status"] = str(app.LicenseStatus)
        report["primary_system_mode"] = str(app.PrimarySystem.Mode)
        report["probe_passed"] = report["api_license_valid"] is True
    except Exception:
        report["probe_passed"] = False
        report["error_traceback"] = traceback.format_exc()
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report["own_application_closed"] = True
            except Exception:
                report["close_error"] = traceback.format_exc()
        try:
            report["post_probe_opticstudio_processes"] = process_snapshot()
        except Exception:
            report["post_probe_process_snapshot_error"] = traceback.format_exc()
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        out = OUT / "p0_api_probe.json"
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report.get("probe_passed") and report.get("own_application_closed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
