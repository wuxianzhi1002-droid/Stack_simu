"""Create a dated, local-only B1 P0 recheck package; no optical trace or model."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import socket
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2"
CODE = ROOT / "work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2"
TASK = "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
CENTERS = {"C": (0.0, 0.0), "Xm": (-250.0, 0.0), "Xp": (250.0, 0.0),
           "Ym": (0.0, -250.0), "Yp": (0.0, 250.0)}
CANDIDATES = {
    "G1_primary": {"magnification_abs": 2.0, "core_um": 400.0, "bare_cladding_od_um": 440.0,
                   "dimension_basis": "user-approved nominal design assumptions; not a vendor-identified product"},
    "G0_backup": {"magnification_abs": 0.25, "core_um": 50.0, "bare_cladding_od_um": 125.0,
                  "dimension_basis": "50 um backup core retained; 125 um OD is an unverified prior-note assumption"},
}
SOURCE_PATHS = [
    "AGENTS.md",
    "wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md",
    "wiki/01_Projects/B1_Shared_Image_Zemax_TASK_STATE.md",
    "wiki/04_Experiments/Receiver_ROI_Design_20261027.md",
    "wiki/组会汇报/notes_1028.md",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def opticstudio_processes() -> list[dict[str, str]]:
    result = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True,
                            text=True, check=False)
    if result.returncode:
        return [{"error": result.stderr.strip(), "returncode": str(result.returncode)}]
    rows = []
    for row in csv.reader(result.stdout.splitlines()):
        if row and any(t in row[0].lower() for t in ("opticstudio", "zemax", "zosapi")):
            rows.append({"image_name": row[0], "pid": row[1] if len(row) > 1 else ""})
    return rows


def api_license_probe() -> dict[str, object]:
    record: dict[str, object] = {
        "task_id": TASK, "phase": "P0", "started_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version, "python_executable": sys.executable,
        "opticstudio_install": str(INSTALL),
        "probe_scope": "owned standalone API application; read license and empty-system mode only; no model, trace, analysis, PSF, POP, or save",
        "own_application_created": False, "own_application_closed": False,
    }
    app = None
    try:
        prior = opticstudio_processes()
        record["prelaunch_opticstudio_processes"] = prior
        if prior:
            raise RuntimeError("OpticStudio-like process exists; refusing to create another API instance")
        if not (INSTALL / "OpticStudio.exe").is_file():
            raise FileNotFoundError(f"OpticStudio.exe missing: {INSTALL}")
        for assembly in ("ZOSAPI.dll", "ZOSAPI_Interfaces.dll", "ZOSAPI_NetHelper.dll"):
            if not (INSTALL / assembly).is_file():
                raise FileNotFoundError(f"{assembly} missing from {INSTALL}")
        from pythonnet import load
        load("netfx")
        import clr
        clr.AddReference(str(INSTALL / "ZOSAPI_NetHelper.dll"))
        import ZOSAPI_NetHelper
        initialized = bool(ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)))
        record["zosapi_initializer"] = initialized
        if not initialized:
            raise RuntimeError("ZOSAPI initializer returned false")
        clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll"))
        clr.AddReference(str(INSTALL / "ZOSAPI.dll"))
        import ZOSAPI
        app = ZOSAPI.ZOSAPI_Connection().CreateNewApplication()
        if app is None:
            raise RuntimeError("CreateNewApplication returned None")
        record["own_application_created"] = True
        record["application_type"] = str(app.GetType().FullName)
        record["api_license_valid"] = bool(app.IsValidLicenseForAPI)
        record["license_status"] = str(app.LicenseStatus)
        record["primary_system_mode"] = str(app.PrimarySystem.Mode)
        record["probe_passed"] = bool(record["api_license_valid"])
    except Exception:
        record["probe_passed"] = False
        record["error"] = traceback.format_exc()
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                record["own_application_closed"] = True
            except Exception:
                record["close_error"] = traceback.format_exc()
        record["finished_utc"] = datetime.now(timezone.utc).isoformat()
    return record


def geometry_rows() -> list[dict[str, object]]:
    names = list(CENTERS)
    pairs = [(names[i], names[j]) for i in range(5) for j in range(i + 1, 5)]
    rows = []
    for candidate, spec in CANDIDATES.items():
        m = spec["magnification_abs"]
        for a, b in pairs:
            ax, ay = CENTERS[a]
            bx, by = CENTERS[b]
            d_obj = math.hypot(ax - bx, ay - by)
            d_img = d_obj * m
            core = spec["core_um"]
            clad = spec["bare_cladding_od_um"]
            rows.append({
                "candidate": candidate, "pair": f"{a}-{b}",
                "object_center_distance_um": d_obj, "image_center_distance_um": d_img,
                "image_core_diameter_um": core, "image_bare_cladding_od_um": clad,
                "core_signed_clearance_um": d_img - core,
                "bare_cladding_signed_clearance_um": d_img - clad,
                "object_side_na": 0.0125, "paraxial_image_na": 0.0125 / m,
                "full_5roi_image_envelope_um": m * 700.0,
                "minimum_pitch_outer_diameter_limit_um": min(250.0 * m, 250.0 * m, math.sqrt(125000.0) * m),
                "outer_diameter_basis": spec["dimension_basis"],
                "coating_seat_adhesive_fanout_status": "not dimensioned; excluded; no assembly claim",
            })
    return rows


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"Refusing to overwrite existing result directory: {OUT}")
    OUT.mkdir(parents=True)
    created = datetime.now(timezone.utc).isoformat()
    source_info = []
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        source_info.append({"path": rel, "exists": path.is_file(),
                            "sha256": sha256(path) if path.is_file() else None})

    inputs = {
        "task_id": TASK, "phase": "P0", "created_utc": created,
        "current_user_decision": "2026-11-01: G1 400 um core/440 um nominal bare cladding, |M| approximately 2 primary; G0 50 um core retained as backup",
        "roi_centers_um": CENTERS, "roi_diameter_um": 200.0, "object_side_na_nominal": 0.0125,
        "candidates": CANDIDATES,
        "source_files": source_info,
        "limits": [
            "All image positions are scale-only nominal geometry, not a Zemax optical result.",
            "G1 440 um bare-cladding OD is a user-approved assumption; no vendor/product identity was provided.",
            "G0 125 um OD is an unverified prior-note assumption; the backup core itself remains 50 um.",
            "Coating, seat/groove/holder, adhesive, stripped length, fanout and bend radius remain unknown.",
            "A positive nominal bare-fiber gap does not establish real assembly clearance or feasibility.",
            "No optical model, ray trace, PSF/POP, cloud, GPU, spectrum or inversion is included.",
        ],
    }
    write_json(OUT / "p0_inputs.json", inputs)

    dimensions = [
        ["ROI diameter", "200 um", "approved project geometry", "taskbook §3; Receiver_ROI_Design_20261027.md", "known nominal task input"],
        ["ROI centers", "C=(0,0), Xm=(-250,0), Xp=(250,0), Ym=(0,-250), Yp=(0,250) um", "approved project geometry", "taskbook §3", "known nominal task input"],
        ["object-side NA", "0.0125", "approved nominal input", "taskbook §3; Receiver_ROI_Design_20261027.md", "not illumination NA or fiber NA"],
        ["G1 core diameter", "400 um", "current user-approved design assumption", "current user authorization; taskbook §8", "no vendor product identity/datasheet"],
        ["G1 bare-cladding OD", "440 um", "current user-approved design assumption", "current user authorization; taskbook §8", "not actual product measurement"],
        ["G1 absolute magnification", "about 2", "current user-approved nominal assumption", "current user authorization; taskbook §8", "not verified by an optical model"],
        ["G0 backup core diameter", "50 um", "backup design value", "Receiver_ROI_Design_20261027.md", "fiber product identity unconfirmed"],
        ["G0 bare-cladding OD", "125 um", "prior-note nominal assumption", "Receiver_ROI_Design_20261027.md", "not confirmed as an actual product"],
        ["G0 absolute magnification", "0.25", "prior design comparison", "Receiver_ROI_Design_20261027.md", "backup geometry only"],
        ["coating diameter/material", "unknown", "not supplied", "not available in approved source set", "not inferred from cladding OD"],
        ["seat/groove/ferrule/holder envelope", "unknown", "not supplied", "not available in approved source set", "mechanical clearance not verified"],
        ["adhesive and stripped length", "unknown", "not supplied", "not available in approved source set", "assembly and exposed length not verified"],
        ["fanout route and minimum bend radius", "unknown", "not supplied", "not available in approved source set", "downstream routing not verified"],
    ]
    with (OUT / "dimension_sources.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["item", "value", "source_class", "evidence_source", "qualification"])
        writer.writerows(dimensions)

    rows = geometry_rows()
    with (OUT / "geometry_and_clearance.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # The API check is deliberately last among the preflight checks. It refuses
    # to launch if another OpticStudio-like process appeared after the outer check.
    before = opticstudio_processes()
    api = api_license_probe()
    write_json(OUT / "p0_api_probe.json", api)
    try:
        with socket.create_connection(("127.0.0.1", 1055), timeout=1.5):
            port = {"host": "127.0.0.1", "port": 1055, "tcp_connect": True}
    except OSError as exc:
        port = {"host": "127.0.0.1", "port": 1055, "tcp_connect": False, "error": repr(exc)}
    env = {
        "task_id": TASK, "phase": "P0", "checked_utc": datetime.now(timezone.utc).isoformat(),
        "host": os.environ.get("COMPUTERNAME"), "python": sys.version, "python_executable": sys.executable,
        "registered_install_candidate": str(INSTALL), "opticstudio_exe_exists": (INSTALL / "OpticStudio.exe").is_file(),
        "zosapi_assemblies": {name: (INSTALL / name).is_file() for name in ("ZOSAPI.dll", "ZOSAPI_Interfaces.dll", "ZOSAPI_NetHelper.dll")},
        "pre_probe_processes": before, "post_probe_processes": opticstudio_processes(),
        "license_service_port": port, "api_probe_file": "p0_api_probe.json", "api_probe": api,
        "interpretation": "API entitlement is supported only by the owned-instance probe; port availability alone is insufficient. Any post-probe process is recorded and never forcibly terminated.",
    }
    write_json(OUT / "p0_environment.json", env)

    min_g1 = min(r["bare_cladding_signed_clearance_um"] for r in rows if r["candidate"] == "G1_primary")
    min_g0 = min(r["bare_cladding_signed_clearance_um"] for r in rows if r["candidate"] == "G0_backup")
    summary = {
        "task_id": TASK, "phase": "P0", "checked_utc": datetime.now(timezone.utc).isoformat(),
        "status": "P0 evidence package complete; awaiting Research review",
        "geometry_rows": len(rows), "pairs_per_candidate": 10,
        "G1_min_nominal_bare_cladding_gap_um": min_g1,
        "G0_min_assumed_bare_cladding_gap_um": min_g0,
        "G1_nominal_bare_cladding_clearance_positive": min_g1 > 0,
        "G0_assumed_125um_od_has_overlap_and_tangent": min_g0 < 0 and any(abs(r["bare_cladding_signed_clearance_um"]) < 1e-9 for r in rows if r["candidate"] == "G0_backup"),
        "actual_product_dimensions_confirmed": False,
        "coating_seat_adhesive_stripped_length_fanout_bend_confirmed": False,
        "real_assembly_feasibility_confirmed": False,
        "opticstudio_api_probe_passed": bool(api.get("probe_passed") and api.get("own_application_closed")),
        "no_optical_model_or_trace_run": True,
        "stop_point": "P0 only; waiting for Research review; no automatic P1 transition",
    }
    write_json(OUT / "p0_summary.json", summary)
    (OUT / "execution.log").write_text(
        "Local B1 P0 recheck; no cloud/GPU/optical model/ray trace/PSF/POP/spectrum/inversion.\n"
        f"task_id={TASK}\nphase=P0\nstarted_utc={created}\nfinished_utc={datetime.now(timezone.utc).isoformat()}\n"
        f"cwd={ROOT}\ncommand={sys.executable} work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py\n"
        f"pair_rows={len(rows)}\napi_probe_passed={summary['opticstudio_api_probe_passed']}\n",
        encoding="utf-8",
    )

    manifest_paths = SOURCE_PATHS + [
        "work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py",
        "work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/REPRODUCTION.md",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/p0_inputs.json",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/dimension_sources.csv",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/geometry_and_clearance.csv",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/p0_api_probe.json",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/p0_environment.json",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/p0_summary.json",
        "work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/execution.log",
    ]
    manifest = {
        "task_id": TASK, "phase": "P0", "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "p0_recheck_delivered_waiting_research_review",
        "scope": "local nominal geometry/provenance and current OpticStudio/API availability; no optical model or trace",
        "files": [{"path": rel, "exists": (ROOT / rel).is_file(),
                   "size_bytes": (ROOT / rel).stat().st_size if (ROOT / rel).is_file() else None,
                   "sha256": sha256(ROOT / rel) if (ROOT / rel).is_file() else None}
                  for rel in manifest_paths],
        "self_hash": "excluded",
        "excluded_qualifications": ["actual product/coat/fixture fit", "optical image mapping", "ray/PSF/POP", "spectral/inverse performance"],
    }
    write_json(OUT / "delivery_manifest.json", manifest)
    print(json.dumps({"task_id": TASK, "phase": "P0", "output": str(OUT),
                      "rows": len(rows), "api_probe_passed": summary["opticstudio_api_probe_passed"],
                      "manifest_sha256": sha256(OUT / "delivery_manifest.json")}, ensure_ascii=False))
    return 0 if summary["opticstudio_api_probe_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
