"""Build a new nominal two-OAP B1 relay in an owned OpticStudio instance.

This script never saves into or edits the source model. It is an engineering
geometry trial (ideal MIRROR coating, catalog-derived parent conic), not a
vendor assembly or performance qualification.
"""
from __future__ import annotations
import csv, hashlib, json, math, subprocess, sys, traceback
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v10"
MODEL_DIR = ROOT / "work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v10"
INSTALL = Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
SOURCE = ROOT / "work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx"
PYTHON = Path(r"D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe")
EXPECTED_SOURCE_SHA = "1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc"
F1_MM, F2_MM, RELAY_MM = 203.2, 406.4, 500.0
TOL_MM = 2e-7


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def connect():
    from pythonnet import load
    load("netfx")
    import clr
    clr.AddReference(str(INSTALL / "ZOSAPI_NetHelper.dll"))
    import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):
        raise RuntimeError("ZOSAPI initialization returned false")
    clr.AddReference(str(INSTALL / "ZOSAPI_Interfaces.dll"))
    clr.AddReference(str(INSTALL / "ZOSAPI.dll"))
    import ZOSAPI
    connection = ZOSAPI.ZOSAPI_Connection()
    app = connection.CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI:
        raise RuntimeError("Could not obtain a valid standalone API license")
    return ZOSAPI, connection, app


def global_frame(system, index):
    raw = system.LDE.GetGlobalMatrix(index, *([0.0] * 12))
    if not raw[0]:
        raise RuntimeError(f"GetGlobalMatrix returned false at surface {index}")
    v = np.asarray([float(x) for x in raw[1:]], dtype=float)
    return v[:9].reshape(3, 3), v[9:12]


def set_parameter(Z, row, number, value):
    row.GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn, f"Par{number}")).DoubleValue = float(value)


def set_cb_angles_xyz(Z, row, angles_deg):
    for p, v in zip((3, 4, 5), angles_deg):
        set_parameter(Z, row, p, v)


def set_freeform_aperture(Z, row, scale=2.0):
    # Scale the source OAP's catalog-derived clear ellipse; not a vendor M2.
    a = row.ApertureData
    settings = a.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.EllipticalAperture)
    ellipse = settings._S_EllipticalAperture
    r = 11.43 * scale
    ellipse.XHalfWidth = r
    ellipse.YHalfWidth = math.sqrt(2.0) * r
    ellipse.ApertureXDecenter = 0.0
    ellipse.ApertureYDecenter = -(r * r) / (2.0 * math.sqrt(2.0) * (F1_MM * scale))
    a.ChangeApertureTypeSettings(settings)
    row.SemiDiameter = math.sqrt(2.0) * r


def set_oap(Z, row, focal_mm, comment):
    row.ChangeType(row.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.OffAxisConicFreeform))
    row.Radius = -float(focal_mm)
    row.Conic = -1.0
    row.Material = "MIRROR"
    set_parameter(Z, row, 13, -float(focal_mm))
    row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par14).IntegerValue = 0
    set_parameter(Z, row, 15, 1.0)
    row.Comment = comment
    set_freeform_aperture(Z, row, focal_mm / F1_MM)


def surface_summary(system):
    rows = []
    for i in range(int(system.LDE.NumberOfSurfaces)):
        row = system.LDE.GetSurfaceAt(i)
        R, o = global_frame(system, i)
        rows.append({"index": i, "type": str(row.TypeName), "comment": str(row.Comment),
                     "radius_mm": float(row.Radius), "conic": float(row.Conic),
                     "thickness_mm": float(row.Thickness), "material": str(row.Material),
                     "semi_diameter_mm": float(row.SemiDiameter),
                     "global_rotation_row_major": R.ravel().tolist(), "global_origin_mm": o.tolist()})
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):
        raise RuntimeError("v10 output/model folder is not empty; preserve it and use a new version")
    report = {"task_id": "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01", "phase": "P1",
              "version": "v10", "created_local": __import__("datetime").datetime.now().astimezone().isoformat(),
              "source": str(SOURCE), "source_sha256_before": sha(SOURCE),
              "scope": "Native two-reflection-OAP common-image engineering trial; ideal MIRROR coating; not P2/POP/physical assembly qualification",
              "target": {"f1_mm": F1_MM, "f2_mm": F2_MM, "separation_mm": RELAY_MM,
                         "object_global_mm": [0.0, 0.0, -183.2],
                         "m1_vertex_global_mm": [0.0, 0.0, 20.0],
                         "m2_vertex_target_global_mm": [0.0, -RELAY_MM, 20.0],
                         "image_global_mm": [0.0, -RELAY_MM, 20.0 - F2_MM],
                         "magnification_paraxial_target": 2.0},
              "preexisting_processes": [], "surfaces": [], "errors": []}
    app = None
    try:
        procs = subprocess.run(["tasklist.exe", "/FO", "CSV", "/NH"], capture_output=True,
                               text=True, check=True).stdout.splitlines()
        report["preexisting_processes"] = [p for p in procs if any(k in p.lower() for k in ("opticstudio", "zemax", "zosapi"))]
        if report["preexisting_processes"]:
            raise RuntimeError("A pre-existing OpticStudio process exists; refuse to start")
        if sha(SOURCE) != EXPECTED_SOURCE_SHA:
            raise RuntimeError("Frozen source hash changed")
        Z, connection, app = connect()
        system = app.PrimarySystem
        if not system.LoadFile(str(SOURCE), False):
            raise RuntimeError("Could not load approved source read-only")
        report.update({"opticstudio_version": str(app.OpticStudioVersion),
                       "license_status": str(app.LicenseStatus),
                       "license_valid": bool(app.IsValidLicenseForAPI),
                       "source_surface_count": int(system.LDE.NumberOfSurfaces)})

        # Preserve surfaces 0-4 from source OAP; remove old diagnostic train,
        # retaining the original image surface as a clean insertion point.
        system.LDE.RemoveSurfacesAt(5, 11)
        if int(system.LDE.NumberOfSurfaces) != 6:
            raise RuntimeError(f"Unexpected surface count after trimming: {system.LDE.NumberOfSurfaces}")

        R1, V1 = global_frame(system, 3)
        R_source_cb, _ = global_frame(system, 4)
        if np.linalg.norm(V1 - np.array([0.0, 0.0, 20.0])) > TOL_MM:
            raise RuntimeError(f"Unexpected M1 vertex: {V1}")
        # Physical post-M1 ray direction is -Y. The signed thickness and
        # decenter below are chosen from measured source CB frames to put M2
        # at [0,-500,20] mm along that actual path.
        system.LDE.GetSurfaceAt(3).Thickness = -RELAY_MM / math.sqrt(2.0)
        cb1 = system.LDE.GetSurfaceAt(4)
        set_parameter(Z, cb1, 1, 0.0)
        set_parameter(Z, cb1, 2, -RELAY_MM / math.sqrt(2.0))
        target_R2 = np.diag([-1.0, -1.0, 1.0]) @ R1
        # Coordinate-break rotations are intrinsic XYZ; derive relative angles
        # and require exact global-matrix readback before saving.
        rel1 = R_source_cb.T @ target_R2
        ang1 = Rotation.from_matrix(rel1).as_euler("xyz", degrees=True)
        set_cb_angles_xyz(Z, cb1, ang1)

        # Turn retained image plane into a location for the new OAP; insert a
        # post-M2 coordinate break and preserve the image as the final surface.
        system.LDE.InsertNewSurfaceAt(5)
        system.LDE.InsertNewSurfaceAt(6)
        system.LDE.InsertNewSurfaceAt(7)
        m2 = system.LDE.GetSurfaceAt(6)
        set_oap(Z, m2, F2_MM, "Nominal reciprocal M2; 2x-scaled source OAP conic; ideal Al MIRROR proxy")
        cb2 = system.LDE.GetSurfaceAt(7)
        cb2.ChangeType(cb2.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.CoordinateBreak))
        image = system.LDE.GetSurfaceAt(8)
        image.Comment = "Fixed common image plane; right-handed frame, +z opposite physical propagation"
        image.SemiDiameter = 20.0
        image.Thickness = 0.0
        system.LDE.GetSurfaceAt(5).Comment = "M2 vertex at 500 mm physical forward distance from M1"
        # Set image location from reciprocal 2x focal conjugate.
        p_img = np.array([0.0, -RELAY_MM, 20.0 - F2_MM])
        v2_target = np.array([0.0, -RELAY_MM, 20.0])
        q = target_R2.T @ (p_img - v2_target)
        m2.Thickness = float(q[2])
        for p, v in ((1, q[0]), (2, q[1])):
            set_parameter(Z, cb2, p, v)
        R_img = np.diag([1.0, -1.0, -1.0])
        rel2 = target_R2.T @ R_img
        ang2 = Rotation.from_matrix(rel2).as_euler("xyz", degrees=True)
        set_cb_angles_xyz(Z, cb2, ang2)
        # 600 nm is the nominal ray-trace wavelength; three samples are
        # emitted in the separate validated ray runner.
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = 0.6
        system.UpdateStatus()

        # Read back frames and fail closed on any convention mismatch.
        actual_r2, actual_v2 = global_frame(system, 4)
        actual_rm2, actual_vm2 = global_frame(system, 6)
        actual_ri, actual_vi = global_frame(system, 7)
        matrix_err = float(np.max(np.abs(actual_r2 - target_R2)))
        m2frame_err = float(np.max(np.abs(actual_rm2 - target_R2)))
        img_rot_err = float(np.max(np.abs(actual_ri - R_img)))
        m2pos_err = float(np.linalg.norm(actual_v2 - v2_target))
        imgpos_err = float(np.linalg.norm(actual_vi - p_img))
        report["coordinate_breaks"] = {"first": {"relative_xyz_deg": ang1.tolist(),
                "target_global_rotation": target_R2.tolist(), "readback_global_rotation": actual_r2.tolist(),
                "origin_global_mm": actual_v2.tolist(), "position_error_mm": m2pos_err,
                "rotation_max_abs_error": matrix_err},
            "image": {"relative_xyz_deg": ang2.tolist(), "target_global_rotation": R_img.tolist(),
                "readback_global_rotation": actual_ri.tolist(), "origin_global_mm": actual_vi.tolist(),
                "position_error_mm": imgpos_err, "rotation_max_abs_error": img_rot_err},
            "m2_frame_error": m2frame_err, "m2_target_local_image_vector_mm": q.tolist()}
        report["surfaces"] = surface_summary(system)
        report["frame_geometry_pass"] = bool(max(matrix_err, m2frame_err, img_rot_err) < 1e-8 and
                                                max(m2pos_err, imgpos_err) < TOL_MM)
        if not report["frame_geometry_pass"]:
            raise RuntimeError("Global frame/vertex readback did not match the requested physical geometry")

        model_path = MODEL_DIR / "b1_shared_image_nominal_two_oap_v10.zmx"
        if not system.SaveAs(str(model_path)):
            # Some ZOS versions return void on successful SaveAs.
            if not model_path.exists():
                raise RuntimeError("SaveAs did not create the independent native model")
        report["model_path"] = str(model_path)
        report["model_sha256"] = sha(model_path)
        report["source_sha256_after"] = sha(SOURCE)
        report["source_unchanged"] = report["source_sha256_after"] == report["source_sha256_before"]
        report["save_and_readback_pass"] = report["source_unchanged"] and model_path.exists()
        report["execution_status"] = "geometry-built; native rays not yet run"
    except Exception:
        report["errors"].append(traceback.format_exc())
        print(report["errors"][-1], flush=True)
    finally:
        if app is not None:
            try:
                app.CloseApplication()
                report["owned_instance_closed"] = True
            except Exception:
                report["owned_instance_close_error"] = traceback.format_exc()
        (OUT / "build_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"frame_geometry_pass": report.get("frame_geometry_pass"),
                      "save_and_readback_pass": report.get("save_and_readback_pass"),
                      "model_path": report.get("model_path"), "errors": report.get("errors")},
                     ensure_ascii=False, indent=2), flush=True)
    return 0 if report.get("save_and_readback_pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
