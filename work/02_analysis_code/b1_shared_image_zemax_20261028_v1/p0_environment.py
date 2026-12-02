"""Record local OpticStudio/API availability for B1 P0 without launching software."""
from __future__ import annotations

import csv
import json
import os
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path

try:
    import winreg
except ImportError:  # pragma: no cover - Windows-only check
    winreg = None

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1"
REG_KEY = r"SOFTWARE\ANSYS, Inc."
REGISTERED_ROOTS = [
    Path(r"C:\Program Files\ANSYS Inc\ANSYS Optics\v232"),
    Path(r"D:\Program Files\ANSYS Inc\ANSYS Optics\v241"),
    Path(r"D:\Program Files\ANSYS Inc\v251\Zemax OpticStudio"),
    Path(r"D:\Program Files\Zemax2024R1"),
    Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00"),
]


def registry_entries() -> list[dict[str, str]]:
    if winreg is None:
        return [{"error": "winreg unavailable"}]
    entries: list[dict[str, str]] = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, REG_KEY) as root:
            i = 0
            while True:
                try:
                    name = winreg.EnumKey(root, i)
                except OSError:
                    break
                i += 1
                if "Optic" not in name and "Zemax" not in name:
                    continue
                try:
                    with winreg.OpenKey(root, name) as key:
                        install, _ = winreg.QueryValueEx(key, "installFolder")
                except OSError:
                    install = ""
                entries.append({"key": name, "installFolder": str(install),
                                "installFolder_exists": str(Path(install).exists()) if install else "false"})
    except OSError as exc:
        entries.append({"error": repr(exc)})
    return entries


def local_processes() -> list[dict[str, str]]:
    result = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=False)
    rows = []
    if result.returncode != 0:
        return [{"error": result.stderr.strip(), "returncode": str(result.returncode)}]
    for row in csv.reader(result.stdout.splitlines()):
        if len(row) >= 2 and any(token in row[0].lower() for token in ("opticstudio", "zemax", "zosapi")):
            rows.append({"image_name": row[0], "pid": row[1]})
    return rows


def probe_local_license_port() -> dict[str, object]:
    host = "127.0.0.1"
    port = 1055
    try:
        with socket.create_connection((host, port), timeout=1.5):
            return {"host": host, "port": port, "tcp_connect": True,
                    "interpretation": "local license endpoint accepts TCP; this does not establish an OpticStudio feature entitlement"}
    except OSError as exc:
        return {"host": host, "port": port, "tcp_connect": False, "error": repr(exc),
                "interpretation": "license endpoint not reachable locally; no product/API entitlement conclusion"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    candidates = []
    for root in REGISTERED_ROOTS:
        candidates.append({"path": str(root), "exists": root.exists(),
                           "OpticStudio.exe": (root / "OpticStudio.exe").exists(),
                           "ZOSAPI.dll": (root / "ZOSAPI.dll").exists(),
                           "ZOSAPI_Interfaces.dll": (root / "ZOSAPI_Interfaces.dll").exists()})
    doc = {
        "task_id": "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01",
        "phase": "P0",
        "checked_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "local-only installation/process/license availability; no trace and no application launch",
        "existing_opticstudio_processes": local_processes(),
        "registry_optics_entries": registry_entries(),
        "registered_install_root_checks": candidates,
        "environment": {k: os.environ.get(k) for k in ("ANSYSLIC_DIR", "ANSYSLMD_LICENSE_FILE", "ZEMAX_ROOT", "ZOSAPI_ROOT")},
        "license_service_port_check": probe_local_license_port(),
        "api_probe": {"result_file": "p0_api_probe.json", "interpretation": "See standalone no-trace API probe result; the probe never opens a user system/model."},
        "interpretation": "Launcher registration/service/port availability alone does not prove OpticStudio is installed, an API license feature is available, or an API connection works.",
    }
    api_report = OUT / "p0_api_probe.json"
    if api_report.is_file():
        doc["api_probe_result"] = json.loads(api_report.read_text(encoding="utf-8"))
    (OUT / "p0_environment.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"task_id": doc["task_id"], "existing_opticstudio_processes": len(doc["existing_opticstudio_processes"]),
                      "api_probe_reference": doc["api_probe"]["result_file"], "output": str(OUT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
