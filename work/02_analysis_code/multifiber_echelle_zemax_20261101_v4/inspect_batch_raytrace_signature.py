"""Inspect installed sequential direct-unpolarized batch-trace method signatures; no app launch."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from pythonnet import load

INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
load("netfx")
import clr
clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll"))
import ZOSAPI

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v4"

interface_type = clr.GetClrType(ZOSAPI.Tools.RayTrace.IRayTraceDirectUnpolData)
methods = [str(method) for method in interface_type.GetMethods()
           if method.Name in {"ReadNextResult", "AddRay"}]
report = {
    "task_id": "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
    "report_id": "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01",
    "phase": "P0",
    "opticstudio_install": str(INSTALL),
    "interface": str(interface_type.FullName),
    "methods": methods,
    "scope": "Assembly reflection only; no OpticStudio application, model, or ray trace created",
    "python": sys.version,
    "python_executable": sys.executable,
}
OUT.mkdir(parents=True, exist_ok=True)
out_path = OUT / "p0_batch_raytrace_signature.json"
out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
