"""Validate object-space NA and source-plane normalization on the v53 model."""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V31 = CODE.with_name("multifiber_echelle_zemax_20261101_v31")
V53 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53"
MODEL = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v53/native_v49_fixed_structure_replay.zmx"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
NA = 0.00625
Y_CENTERS = (-1.6, -0.8, 0.0, 0.8, 1.6)
PUPILS = np.array([[0., 0.], [1., 0.], [-1., 0.], [0., 1.], [0., -1.],
                   [1/np.sqrt(2), 1/np.sqrt(2)], [-1/np.sqrt(2), -1/np.sqrt(2)]])


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v31 = load_module(V31 / "probe_native_huygens_pupil.py", "frozen_v31_pupil_api")
nc = v31.nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, np.ndarray):
        return clean(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def dump(path: Path, obj):
    path.write_text(json.dumps(clean(obj), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def geometry_hash(system, poses, surface_table):
    fake = type("SavedBuilder", (), {})()
    fake.records = poses
    fake.named = {row["name"]: int(row["surface"]) for row in surface_table}
    return v31.base.base.geometry_hash(system, fake)


def main() -> int:
    if OUT.exists() and any(OUT.iterdir()):
        raise FileExistsError(f"preserve v54 evidence: {OUT}")
    upstream_path = V53 / "native_candidate_replay.json"
    manifest_path = V53 / "delivery_manifest.json"
    for path in (upstream_path, manifest_path, MODEL):
        if not path.is_file():
            raise FileNotFoundError(path)
    upstream = json.loads(upstream_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if upstream.get("task_id") != TASK or upstream.get("report_id") != REPORT:
        raise ValueError("v53 identity mismatch")
    if upstream.get("status") != "completed native replay and physics audit" or not upstream.get("native_geometry_physics_gate_pass"):
        raise ValueError("v53 native geometry gate is not passed")
    if sha(MODEL) != upstream["native_model"]["sha256"]:
        raise ValueError("v53 model hash mismatch")
    OUT.mkdir(parents=True, exist_ok=True)
    result = {
        "task_id": TASK, "report_id": REPORT,
        "phase": "P2 source-pupil mapping gate for v53 fixed geometry",
        "status": "running", "started_utc": datetime.now(timezone.utc).isoformat(),
        "input_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (upstream_path, manifest_path, MODEL)},
        "source_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (Path(__file__), CODE / "REPRODUCTION.md")},
        "expected_source_na": NA, "source_plane": "global object surface 0, plane z=0; object-height fields, radial normalization 1.8 mm",
        "fields": [], "errors": [],
        "limits": ["Pupil gate only; no Huygens PSF has yet been computed.", "25 fields cover five core centers and four cardinal points on each 0.4 mm core boundary; not a full core-area sample."],
    }
    dump(OUT / "continuation.json", result)
    app = None
    try:
        result["prelaunch_processes"] = nc.processes()
        if result["prelaunch_processes"]:
            raise RuntimeError("OpticStudio process exists; refusing to launch")
        Z, app = nc.connect()
        system = app.PrimarySystem
        system.LoadFile(str(MODEL), False)
        named = {row["name"]: int(row["surface"]) for row in upstream["native_model"]["surface_table"]}
        poses = upstream["native_model"]["poses"]
        surface_table = upstream["native_model"]["surface_table"]
        original_hash, actual_rows = geometry_hash(system, poses, surface_table)
        comparisons = []
        for expected, actual in zip(surface_table, actual_rows):
            comparisons.append({
                "name": expected["name"],
                "position_delta_mm": float(np.linalg.norm(np.asarray(expected["P"]) - np.asarray(actual["P"]))),
                "rotation_delta_fro": float(np.linalg.norm(np.asarray(expected["R"]) - np.asarray(actual["R"]))),
                "radius_delta_mm": float(abs((expected["radius"] or 0) - (actual["radius"] or 0))),
                "conic_delta": float(abs(expected["conic"] - actual["conic"])),
                "type_match": expected["type"] == actual["type"],
                "material_match": expected["material"] == actual["material"],
                "aperture_match": expected["aperture"] == actual["aperture"],
            })
        result["reopened_geometry_comparison"] = {
            "computed_geometry_sha256": original_hash,
            "recorded_geometry_sha256": upstream["native_model"]["fixed_geometry_sha256"],
            "hash_match": original_hash == upstream["native_model"]["fixed_geometry_sha256"],
            "max_position_delta_mm": max(q["position_delta_mm"] for q in comparisons),
            "max_rotation_delta_fro": max(q["rotation_delta_fro"] for q in comparisons),
            "all_discrete_properties_match": all(q["type_match"] and q["material_match"] and q["aperture_match"] for q in comparisons),
            "surfaces": comparisons,
        }
        physical_rows_match = (
            result["reopened_geometry_comparison"]["max_position_delta_mm"] <= 1e-7
            and result["reopened_geometry_comparison"]["max_rotation_delta_fro"] <= 1e-9
            and all(q["radius_delta_mm"] <= 1e-9 and q["conic_delta"] <= 1e-12 for q in comparisons)
            and result["reopened_geometry_comparison"]["all_discrete_properties_match"]
        )
        if not physical_rows_match:
            raise RuntimeError("reopened model differs from v53 surface table; stop before source-pupil test")
        pre_pupil_rows = actual_rows
        original_hash = upstream["native_model"]["fixed_geometry_sha256"]

        system.LDE.GetSurfaceAt(named["R1_relay_OAP"]).IsStop = True
        system.SystemData.Aperture.ApertureType = Z.SystemData.ZemaxApertureType.ObjectSpaceNA
        system.SystemData.Aperture.ApertureValue = NA
        system.SystemData.Aperture.TelecentricObjectSpace = True
        system.SystemData.RayAiming.RayAiming = Z.SystemData.RayAimingMethod.Off
        system.SystemData.RayAiming.UseRayAimingCache = False
        system.SystemData.Fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight)
        system.SystemData.Fields.Normalization = Z.SystemData.FieldNormalizationType.Radial
        system.SystemData.Fields.GetField(1).X = 0
        system.SystemData.Fields.GetField(1).Y = 0
        if system.SystemData.Fields.NumberOfFields == 1:
            system.SystemData.Fields.AddField(0, 1.8, 1)

        results_by_wave = {}
        for nm, order in ((200, 111), (400, 56), (600, 37)):
            system.SystemData.Wavelengths.GetWavelength(1).Wavelength = nm / 1000.0
            system.LDE.GetSurfaceAt(named["Echelle_79lpm"]).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = order
            system.UpdateStatus()
            fields = []
            for y in Y_CENTERS:
                fields.extend(([0., y], [.2, y], [-.2, y], [0., y + .2], [0., y - .2]))
            tool = system.Tools.OpenBatchRayTrace()
            try:
                data = tool.CreateNormUnpol(len(fields) * len(PUPILS), Z.Tools.RayTrace.RaysType.Real, named["R1_relay_OAP"])
                for x, y in fields:
                    for px, py in PUPILS:
                        data.AddRay(1, float(x / 1.8), float(y / 1.8), float(px), float(py), getattr(Z.Tools.RayTrace.OPDMode, "None"))
                tool.RunAndWaitForCompletion()
                if not data.StartReadingResults():
                    raise RuntimeError(f"normalized ray results unavailable at {nm} nm")
                R, P = nc.frame(system, named["R1_relay_OAP"])
                raw_rows = []
                for x, y in fields:
                    for px, py in PUPILS:
                        val = data.ReadNextResult(0, 0, 0, *([0.0] * 11))
                        point = R @ np.array([float(v) for v in val[4:7]]) + P
                        origin = np.array([x, y, 0.0])
                        direction = point - origin
                        direction /= np.linalg.norm(direction)
                        raw_rows.append({
                            "field_xy_mm": [float(x), float(y)], "pupil_xy": [float(px), float(py)],
                            "native_error": int(val[2]), "native_vignette": int(val[3]),
                            "hit_global_mm": point.tolist(), "actual_direction": direction.tolist(),
                            "actual_na": float(np.linalg.norm(direction[:2])),
                        })
            finally:
                tool.Close()
            direct_origins = np.array([[x, y, 0.] for x, y in fields for _ in PUPILS])
            direct_dirs = np.array([[px * NA, py * NA, np.sqrt(1 - NA * NA * (px * px + py * py))]
                                    for _ in fields for px, py in PUPILS])
            direct = nc.batch(Z, system, direct_origins, direct_dirs, named["R1_relay_OAP"])
            for idx, row in enumerate(raw_rows):
                row["direct_ray_error"] = int(direct[idx, 0])
                row["direct_ray_vignette"] = int(direct[idx, 1])
                row["normalized_vs_direct_hit_delta_mm"] = float(np.linalg.norm(direct[idx, 3:6] - row["hit_global_mm"]))
            rows_by_field = []
            for fi, (x, y) in enumerate(fields):
                rows = raw_rows[fi * len(PUPILS):(fi + 1) * len(PUPILS)]
                actual_na = np.array([q["actual_na"] for q in rows])
                pupil_error = np.array([q["native_error"] != 0 or q["native_vignette"] != 0 for q in rows])
                direct_error = np.array([q["direct_ray_error"] != 1 or q["direct_ray_vignette"] != 0 for q in rows])
                gate = bool(
                    not pupil_error.any() and not direct_error.any()
                    and actual_na[0] < 1e-5
                    and np.max(np.abs(actual_na[1:] - NA)) <= NA * .01
                    and max(q["normalized_vs_direct_hit_delta_mm"] for q in rows) < 1e-6
                )
                rows_by_field.append({
                    "field_xy_mm": [x, y], "actual_na": actual_na.tolist(),
                    "native_error_vignette": [[q["native_error"], q["native_vignette"]] for q in rows],
                    "direct_ray_errors": [[q["direct_ray_error"], q["direct_ray_vignette"]] for q in rows],
                    "max_normalized_vs_direct_hit_delta_mm": max(q["normalized_vs_direct_hit_delta_mm"] for q in rows),
                    "gate_pass": gate,
                })
            results_by_wave[nm] = rows_by_field
            result["fields"].append({"wavelength_nm": nm, "fixed_order": order, "fields": rows_by_field,
                                     "all_fields_pass": all(q["gate_pass"] for q in rows_by_field),
                                     "raw_normalized_rays": raw_rows})
            dump(OUT / "pupil_checkpoint.json", result)

        result["all_wavelength_fields_pass"] = all(q["all_fields_pass"] for q in result["fields"])
        result["source_settings"] = {
            "aperture_type": str(system.SystemData.Aperture.ApertureType),
            "aperture_value": float(system.SystemData.Aperture.ApertureValue),
            "telecentric_object_space": bool(system.SystemData.Aperture.TelecentricObjectSpace),
            "stop_surface": int(system.LDE.StopSurface),
            "stop_name": "R1_relay_OAP",
            "field_type": str(system.SystemData.Fields.GetFieldType()),
            "field_normalization": str(system.SystemData.Fields.Normalization),
            "ray_aiming": str(system.SystemData.RayAiming.RayAiming),
            "core_radius_mm": .2,
            "test_fields": "five centers and four cardinal boundary points per 0.4 mm circular core",
            "pupil_points": PUPILS.tolist(),
        }
        model_out = MODELS / "v53_source_pupil_gate.zmx"
        system.SaveAs(str(model_out))
        model_hash = sha(model_out)
        system.LoadFile(str(model_out), False)
        reopened_hash, reopened_rows = geometry_hash(system, poses, surface_table)
        post_comparisons = []
        for before, after in zip(pre_pupil_rows, reopened_rows):
            post_comparisons.append({
                "name": before["name"],
                "position_delta_mm": float(np.linalg.norm(np.asarray(before["P"]) - np.asarray(after["P"]))),
                "rotation_delta_fro": float(np.linalg.norm(np.asarray(before["R"]) - np.asarray(after["R"]))),
                "radius_delta_mm": float(abs((before["radius"] or 0) - (after["radius"] or 0))),
                "conic_delta": float(abs(before["conic"] - after["conic"])),
                "type_match": before["type"] == after["type"],
                "material_match": before["material"] == after["material"],
                "aperture_match": before["aperture"] == after["aperture"],
            })
        physical_unchanged = (
            max(q["position_delta_mm"] for q in post_comparisons) <= 1e-7
            and max(q["rotation_delta_fro"] for q in post_comparisons) <= 1e-9
            and all(q["radius_delta_mm"] <= 1e-9 and q["conic_delta"] <= 1e-12 for q in post_comparisons)
            and all(q["type_match"] and q["material_match"] and q["aperture_match"] for q in post_comparisons)
        )
        result["gate_model"] = {
            "path": str(model_out.relative_to(ROOT)), "sha256": model_hash,
            "physical_geometry_unchanged": physical_unchanged,
            "physical_geometry_sha256": reopened_hash,
            "geometry_hash_matches_v53_record": reopened_hash == original_hash,
            "pre_post_surface_deltas": post_comparisons,
        }
        if not physical_unchanged:
            raise RuntimeError("source-pupil settings changed the fixed physical prescription")
        result["status"] = "source-pupil gate completed; Huygens not yet run" if result["all_wavelength_fields_pass"] else "source-pupil gate failed; no Huygens run"
        result["next"] = "Only if source gate passes, run one representative native Huygens PSF with UseCentroid=False and shared absolute detector coordinates; then validate source-node shifts before full-core noncoherent sum."
    except Exception:
        result["errors"].append(traceback.format_exc())
        result["status"] = "failed; artifacts preserved"
    finally:
        if app is not None:
            app.CloseApplication()
            result["owned_application_closed"] = True
        result["finished_utc"] = datetime.now(timezone.utc).isoformat()
        dump(OUT / "source_pupil_gate.json", result)
        dump(OUT / "continuation.json", result)
        entries = []
        for directory in (CODE, OUT, MODELS):
            for path in sorted(directory.rglob("*")):
                if path.is_file() and path.name != "delivery_manifest.json":
                    entries.append({"path": str(path.relative_to(ROOT)), "size": path.stat().st_size, "sha256": sha(path)})
        dump(OUT / "delivery_manifest.json", {
            "task_id": TASK, "report_id": REPORT, "version": "v54", "status": result["status"],
            "files": entries, "source_sha256": sha(Path(__file__)),
            "report_sha256": sha(OUT / "source_pupil_gate.json"),
        })
    print(json.dumps({"status": result["status"], "errors": len(result["errors"]),
                      "all_wavelength_fields_pass": result.get("all_wavelength_fields_pass"),
                      "per_wavelength": [{"nm": q["wavelength_nm"], "pass": q["all_fields_pass"],
                                           "fields": len(q["fields"])} for q in result["fields"]]}, ensure_ascii=False))
    return 0 if not result["errors"] and result.get("all_wavelength_fields_pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
