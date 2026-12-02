"""P0 native reflective grating test with fail-closed task identity gate."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from task_identity import TaskIdentityError, validate_identity

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
DEFAULT_CONFIG = CODE / "config_p0.json"
OUT = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v5"
MODEL_DIR = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v5"
MODEL = MODEL_DIR / "p0_native_reflective_grating_79lpm.zmx"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
TOL_RAD = 1.0e-7


def frame(system, index: int) -> tuple[np.ndarray, np.ndarray]:
    """Return local-to-global rotation and origin for a sequential surface."""
    raw = system.LDE.GetGlobalMatrix(index, *([0.0] * 12))
    if not raw[0]:
        raise RuntimeError(f"GetGlobalMatrix failed at surface {index}: {raw!r}")
    values = np.asarray([float(v) for v in raw[1:]], dtype=float)
    if values.size != 12:
        raise RuntimeError(f"Unexpected global matrix payload length={values.size}")
    return values[:9].reshape(3, 3), values[9:12]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def process_snapshot() -> list[dict[str, str]]:
    result = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True, check=True)
    return [{"image_name": r[0], "pid": r[1] if len(r) > 1 else ""}
            for r in csv.reader(result.stdout.splitlines())
            if r and any(k in r[0].lower() for k in ("opticstudio", "zemax", "zosapi"))]


def vector_reference(alpha_deg: float, wavelength_um: float, order: int, density_lines_per_um: float) -> dict:
    alpha = math.radians(alpha_deg)
    # Signed in-plane convention for this test: sin(alpha)+sin(beta)=m*lambda/d.
    sin_beta = math.sin(alpha) + order * wavelength_um * density_lines_per_um
    if abs(sin_beta) > 1.0:
        return {"propagating": False, "sin_beta": sin_beta}
    beta = math.asin(sin_beta)
    return {"propagating": True, "sin_beta": sin_beta, "beta_deg": math.degrees(beta),
            "direction_in_test_frame": [0.0, math.sin(beta), -math.cos(beta)]}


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
        raise RuntimeError("Owned OpticStudio API license invalid")
    return ZOSAPI, app


def trace_one(Z, system, order: int, alpha_deg: float, wavelength_um: float, density: float) -> dict:
    grating = system.LDE.GetSurfaceAt(1)
    # OpticStudio 2024 exposes native DiffractionGrating Par2 as a Double cell.
    grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = float(order)
    alpha = math.radians(alpha_deg)
    # Grooves are local-x parallel, so both incidence and dispersion are in local y-z.
    y0 = -100.0 * math.tan(alpha)
    tool = system.Tools.OpenBatchRayTrace()
    if tool is None:
        raise RuntimeError("OpenBatchRayTrace returned None")
    try:
        data = tool.CreateDirectUnpol(1, Z.Tools.RayTrace.RaysType.Real, 0, 2)
        data.AddRay(1, 0.0, float(y0), 0.0, 0.0, math.sin(alpha), math.cos(alpha))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():
            raise RuntimeError("StartReadingResults returned false")
        vals = data.ReadNextResult(0, 0, 0, *([0.0] * 10))
        values = [float(x) for x in vals[4:14]]
        direction_local = np.asarray(values[3:6], dtype=float)
        normal_local = np.asarray(values[6:9], dtype=float)
        norm = float(np.linalg.norm(direction_local))
        if not math.isfinite(norm) or norm == 0.0:
            raise RuntimeError(f"Invalid native direction cosines: {direction_local.tolist()}")
        direction_local /= norm
        end_R, end_origin = frame(system, 2)
        direction_global = end_R @ direction_local
        direction_global /= np.linalg.norm(direction_global)
        position_global = end_R @ np.asarray(values[:3], dtype=float) + end_origin
        reference = vector_reference(alpha_deg, wavelength_um, order, density)
        input_tangent = math.sin(math.radians(alpha_deg))
        output_tangent = float(direction_global[1])
        tangent_delta = output_tangent - input_tangent
        grating_term = float(order * wavelength_um * density)
        residual = tangent_delta - grating_term
        expected_direction = np.asarray(reference["direction_in_test_frame"], dtype=float) if reference["propagating"] else None
        direction_angle_error = (math.acos(float(np.clip(np.dot(direction_global, expected_direction), -1.0, 1.0)))
                                 if expected_direction is not None else None)
        return {"order": order, "alpha_deg": alpha_deg, "wavelength_um": wavelength_um,
                "success": bool(vals[0]), "ray_number": int(vals[1]), "error_code": int(vals[2]),
                "vignette_code": int(vals[3]), "position_local_mm": values[:3],
                "position_global_mm": position_global.tolist(), "direction_local": direction_local.tolist(),
                "direction_global": direction_global.tolist(), "surface_normal_local": normal_local.tolist(),
                "opd_mm": values[9], "vector_reference": reference,
                "input_tangent_y": input_tangent, "output_tangent_y": output_tangent,
                "tangential_delta": tangent_delta, "signed_grating_term": grating_term,
                "equation_residual": residual, "direction_angle_error_rad": direction_angle_error,
                "direction_check_pass": bool(vals[0] and int(vals[2]) == 0 and int(vals[3]) == 0
                                              and expected_direction is not None and abs(residual) <= TOL_RAD
                                              and direction_angle_error is not None and direction_angle_error <= TOL_RAD),
                "target_tolerance_rad": TOL_RAD}
    finally:
        tool.Close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--identity-check-only", action="store_true",
                        help="validate identity and namespace without opening OpticStudio")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        identity = validate_identity(config, args.config, OUT, ROOT)
    except (OSError, json.JSONDecodeError, TaskIdentityError) as exc:
        print(json.dumps({"identity_pass": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    if args.identity_check_only:
        print(json.dumps(identity, ensure_ascii=False))
        return 0

    # The task-ID gate is deliberately complete before process checks, ZOSAPI imports,
    # application launch or any scientific-output write.
    report = {"task_id": identity["task_id"], "report_id": identity["report_id"], "phase": "P0",
              "version": "v5", "started_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "Native reflective DGRATING direction check only; no PSF/POP/fullband/detector model",
              "config_sha256": sha(args.config), "entry_sha256": sha(Path(__file__)),
              "identity": identity, "input_processes": [], "cases": [], "errors": []}
    app = None
    try:
        if MODEL.exists():
            raise FileExistsError(f"Preserve existing native model; increment version: {MODEL}")
        processes = process_snapshot()
        report["input_processes"] = processes
        if processes:
            raise RuntimeError("Pre-existing OpticStudio/Zemax process; refusing to start")
        Z, app = connect()
        report["owned_application_created"] = True
        report["opticstudio_version"] = str(app.OpticStudioVersion)
        report["license_status"] = str(app.LicenseStatus)
        system = app.PrimarySystem
        system.New(False)
        density = float(config["echelle_seed"]["line_density_lines_per_um"])
        wavelength = 0.4
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = wavelength
        system.LDE.GetSurfaceAt(0).Thickness = 100.0
        system.LDE.InsertNewSurfaceAt(1)
        grating = system.LDE.GetSurfaceAt(1)
        grating.ChangeType(grating.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.DiffractionGrating))
        grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue = density
        grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = 1.0
        grating.Material = "MIRROR"
        grating.SemiDiameter = 90.0
        grating.Comment = "P0 v4 native reflective grating direction check; 79 lines/mm = 0.079 lines/um"
        grating.Thickness = -100.0
        system.UpdateStatus()
        for alpha_deg, orders in ((30.0, (0, -1, 1)), (63.435, (-56, -57, -58))):
            for order in orders:
                report["cases"].append(trace_one(Z, system, order, alpha_deg, wavelength, density))
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        save_result = system.SaveAs(str(MODEL))
        report["native_save_return"] = str(save_result)
        report["model_path"] = str(MODEL)
        report["model_saved"] = MODEL.is_file()
        report["model_sha256"] = sha(MODEL) if MODEL.is_file() else None
        report["surface_readback"] = {"type": str(grating.Type),
                                      "density_lines_per_um": float(grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue),
                                      "order_last": float(grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue),
                                      "material": str(grating.Material), "semi_diameter_mm": float(grating.SemiDiameter),
                                      "following_thickness_mm": float(grating.Thickness)}
        report["all_case_direction_checks_pass"] = bool(len(report["cases"]) == 6 and all(c["direction_check_pass"] for c in report["cases"]))
    except Exception:
        report["errors"].append(traceback.format_exc())
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report["owned_application_closed"] = True
            except Exception:
                report["close_error"] = traceback.format_exc()
        try:
            report["post_close_processes"] = process_snapshot()
        except Exception:
            report["post_close_process_snapshot_error"] = traceback.format_exc()
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "p0_native_grating_trace.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report.get("model_saved") and report.get("all_case_direction_checks_pass") and not report["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
