"""Native 181-node equal-area full-core Huygens continuation at 400 nm/order 56.

Uses the same deterministic golden-angle equal-area disk rule as v43/v60,
but with 181 nodes per fiber. It does not reuse prior optical ray bundles.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
MODELS = ROOT / "work/01_simulation_models" / CODE.name
V8 = ROOT / "work/02_analysis_code/multifiber_echelle_zemax_20261101_v8"
V43 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43"
V53 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53"
V55 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v55"
V57 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57"
V59 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59"
V63 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v63"
V71 = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71"
MODEL_IN = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"
PUPIL_GATE = V55 / "source_pupil_gate.json"
FIELD_REPORT = V57 / "field_shift_validation.json"
GRID_AUDIT = V59 / "grid_axis_audit.json"
SOURCE_NPZ = V43 / "native_physical_bundle_400nm.npz"
GEOMETRY = V53 / "native_candidate_replay.json"
TASK = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
REPORT = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
NODES_PER_FIBER = 181
WAVELENGTH_NM = 400
ORDER = 56
PUPIL_SAMPLE = 256
IMAGE_SAMPLE = 256
IMAGE_DELTA_UM = 0.5
CORE_RADIUS_MM = 0.2
FIBER_Y_MM = [-1.6, -0.8, 0.0, 0.8, 1.6]
DETECTOR_HALF_MM = 36.864
PIXEL_UM = 9.0
SUBPIXEL_UM = 0.5
DISPERSION_STEP_NM = 0.005
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?")

sys.path.insert(0, str(V8))
import native_common as nc


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_text_auto(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe"):
        return raw.decode("utf-16-le")
    if raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16-be")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("gb18030")


def text_values(path: Path, prefix: str) -> list[float]:
    line = next(q for q in read_text_auto(path).splitlines() if q.strip().startswith(prefix))
    vals = [float(v) for v in NUM.findall(line)]
    if len(vals) < 2:
        raise ValueError(f"failed parsing {prefix}: {line!r}")
    return vals[:2]


def fwhm_from_profile(x: np.ndarray, y: np.ndarray):
    y = np.asarray(y, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    if len(y) < 3 or np.max(y) <= 0:
        return None
    peak = int(np.argmax(y))
    half = float(y[peak] / 2)
    left = next((i for i in range(peak - 1, -1, -1) if y[i] < half <= y[i + 1]), None)
    right = next((i for i in range(peak, len(y) - 1) if y[i] >= half > y[i + 1]), None)
    if left is None or right is None:
        return None
    xl = x[left] + (half-y[left])*(x[left+1]-x[left])/(y[left+1]-y[left])
    xr = x[right] + (half-y[right])*(x[right+1]-x[right])/(y[right+1]-y[right])
    return float(xr-xl)


def core_nodes():
    disk = nc.disk(NODES_PER_FIBER) * CORE_RADIUS_MM
    nodes = []
    for fiber, ycenter in enumerate(FIBER_Y_MM, start=1):
        for node, xy in enumerate(disk, start=1):
            nodes.append({"fiber": fiber, "node": node, "offset_x_mm": float(xy[0]),
                          "offset_y_mm": float(xy[1]), "field_x_mm": float(xy[0]),
                          "field_y_mm": float(xy[1] + ycenter), "area_weight": 1.0/NODES_PER_FIBER})
    return nodes, disk



def load_verified_v71_prefix(nodes):
    cp = V71 / "continuation.json"
    if not cp.is_file():
        raise FileNotFoundError(cp)
    old = json.loads(cp.read_text(encoding="utf-8"))
    if old.get("task_id") != TASK or old.get("report_id") != REPORT:
        raise ValueError("v71 checkpoint TASK_ID/REPORT_ID mismatch")
    if old.get("phase") != "P2 181-node full-core Huygens; 400 nm/order 56 source-node density comparison":
        raise ValueError("v71 checkpoint phase mismatch")
    old_input_hashes = old.get("input_sha256", {})
    if not old_input_hashes:
        raise ValueError("v71 checkpoint is missing frozen-input hashes")
    for rel, expected_hash in old_input_hashes.items():
        p = (ROOT / rel).resolve()
        if not p.is_file() or sha(p) != expected_hash:
            raise ValueError(f"v71 frozen input hash mismatch: {rel}")
    fields = old.get("fields", [])
    if len(fields) != 552 or old.get("errors"):
        raise ValueError(f"expected exactly 552 successful v71 fields; got {len(fields)}, errors={len(old.get('errors', []))}")
    if old.get("status") != "Huygens case 552/905 completed":
        raise ValueError(f"unexpected v71 checkpoint status: {old.get('status')}")
    imported = []
    imported_names = set()
    v71_resolved = V71.resolve()
    for idx, (rec, expected) in enumerate(zip(fields, nodes[:552]), start=1):
        if (int(rec.get("fiber", -1)), int(rec.get("node", -1))) != (expected["fiber"], expected["node"]):
            raise ValueError(f"v71 completion order mismatch at case {idx}")
        if abs(float(rec.get("area_weight", -1))-expected["area_weight"]) > 1e-14:
            raise ValueError(f"v71 weight mismatch at case {idx}")
        xy = rec.get("source_xy_mm", [])
        if len(xy) != 2 or max(abs(float(xy[k])-expected[("field_x_mm","field_y_mm")[k]]) for k in range(2)) > 1e-12:
            raise ValueError(f"v71 field coordinate mismatch at case {idx}")
        stem = f"huygens_400nm_order56_f{expected['fiber']:02d}_n{expected['node']:03d}"
        expected_paths = {"cfg": stem+".CFG", "text": stem+".txt", "npz": stem+".npz"}
        for key, fname in expected_paths.items():
            rel = rec.get(key)
            if not rel or Path(rel).name.lower() != fname.lower():
                raise ValueError(f"v71 filename mismatch at case {idx}/{key}: {rel}")
            p = (ROOT / Path(rel)).resolve()
            if p.parent != v71_resolved or not p.is_file():
                raise ValueError(f"v71 output missing/outside version dir at case {idx}/{key}: {p}")
            imported.append({"path": str(p.relative_to(ROOT)).replace("\\", "/"), "size_bytes": p.stat().st_size,
                             "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "case": idx, "kind": key})
            imported_names.add(p.name.lower())
        npz_path = ROOT / Path(rec["npz"])
        with np.load(npz_path) as z:
            intensity = np.asarray(z["intensity_yx"], dtype=np.float64)
            x = np.asarray(z["x_local_um"], dtype=np.float64)
            y = np.asarray(z["y_local_um"], dtype=np.float64)
        if intensity.shape != (256,256) or x.shape != (256,) or y.shape != (256,) or not (np.isfinite(intensity).all() and np.isfinite(x).all() and np.isfinite(y).all()):
            raise ValueError(f"v71 NPZ array shape/nonfinite failure at case {idx}")
        if not float(intensity.sum()) > 0 or not bool(rec.get("grid", {}).get("finite")):
            raise ValueError(f"v71 NPZ intensity/finite gate failed at case {idx}")
        if float(rec.get("chief_center_delta_um", 1e9)) > 0.001:
            raise ValueError(f"v71 chief/Huygens center mismatch at case {idx}")
    if len({(int(r["fiber"]),int(r["node"])) for r in fields}) != 552:
        raise ValueError("duplicate v71 completed source nodes")
    actual_npz = {p.name.lower() for p in V71.glob("*.npz")}
    expected_npz = {f"huygens_400nm_order56_f{n['fiber']:02d}_n{n['node']:03d}.npz".lower() for n in nodes[:552]}
    if actual_npz != expected_npz:
        raise ValueError(f"v71 NPZ set differs from verified prefix: actual={len(actual_npz)}, expected={len(expected_npz)}")
    actual_cfg = {p.name.lower() for p in V71.glob("*.CFG")}
    expected_cfg = {f"huygens_400nm_order56_f{n['fiber']:02d}_n{n['node']:03d}.cfg".lower() for n in nodes[:552]}
    extra_cfg = sorted(actual_cfg-expected_cfg)
    missing_cfg = sorted(expected_cfg-actual_cfg)
    if missing_cfg or len(extra_cfg) != 1:
        raise ValueError(f"v71 CFG prefix mismatch; missing={missing_cfg}, extras={extra_cfg}")
    # The one unlisted CFG is the interrupted next case's setup; never treat it as a completed result.
    for rec in fields:
        rec["npz"] = str(Path(rec["npz"]).as_posix())
        rec["cfg"] = str(Path(rec["cfg"]).as_posix())
        rec["text"] = str(Path(rec["text"]).as_posix())
    return fields, {"source_version":"v71", "task_id":TASK, "report_id":REPORT, "checkpoint_status":old["status"],
        "imported_completed_fields":len(fields), "errors":len(old.get("errors",[])), "imported_files":imported,
        "extra_uncompleted_cfg":extra_cfg, "exit_reason":"unknown; no prior PID exit record available",
        "prior_console_last_case":552, "npz_set_verified":True, "arrays_finite_and_nonzero":True,
        "overwrite_or_rerun_prior_cases":False}

def main() -> int:
    if OUT.exists() and any(p.name not in {"recovery_preflight.json", "recovery_notes.txt", "local_run.log"} for p in OUT.iterdir()):
        raise FileExistsError(f"preserving previous v72 output: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    inputs = (MODEL_IN, PUPIL_GATE, FIELD_REPORT, GRID_AUDIT, SOURCE_NPZ, GEOMETRY,
              V63 / "full_core_huygens_400nm.json")
    report = {
        "task_id": TASK, "report_id": REPORT, "phase": "P2 181-node full-core Huygens; 400 nm/order 56 source-node density comparison",
        "started_utc": datetime.now(timezone.utc).isoformat(), "status": "preflight",
        "input_sha256": {}, "source_sha256": {}, "fields": [], "errors": [],
        "settings": {"wavelength_nm": WAVELENGTH_NM, "order": ORDER, "source_nodes_per_fiber": NODES_PER_FIBER,
                     "fibers": 5, "pupil_sample": PUPIL_SAMPLE, "image_sample": IMAGE_SAMPLE,
                     "image_delta_um": IMAGE_DELTA_UM, "normalize": False, "use_centroid": False,
                     "use_polarization": False, "pixel_um": PIXEL_UM, "subpixel_um": SUBPIXEL_UM},
        "source_quadrature": {"rule": "same deterministic equal-area golden-angle disk rule nc.disk(n)",
                              "nested": False, "node_weight": 1.0/NODES_PER_FIBER,
                              "comparison": "v63 37 nodes, v68 91 nodes, and v71 181 nodes; all node sets are independent, not nested"},
        "scope_limits": ["One wavelength/order (400 nm,m=56); no fullband qualification.",
                         "181 equal-area source nodes are a separate finite disk quadrature; comparison with 37/91 nodes includes node relocation and sample-count change.",
                         "Image/window and spectral-step convergence remain separate tasks.",
                         "No coating, efficiency, detector QE, noise or FRD model."],
    }
    app = None
    try:
        for p in inputs:
            if not p.is_file():
                raise FileNotFoundError(p)
            report["input_sha256"][str(p.relative_to(ROOT)).replace("\\", "/")] = sha(p)
        gate = json.loads(PUPIL_GATE.read_text(encoding="utf-8"))
        field_report = json.loads(FIELD_REPORT.read_text(encoding="utf-8"))
        grid_audit = json.loads(GRID_AUDIT.read_text(encoding="utf-8"))
        geometry = json.loads(GEOMETRY.read_text(encoding="utf-8"))
        base37 = json.loads((V63 / "full_core_huygens_400nm.json").read_text(encoding="utf-8"))
        if gate.get("task_id") != TASK or gate.get("report_id") != REPORT or gate.get("all_wavelength_fields_pass") is not True:
            raise ValueError("v55 source pupil gate failed identity/completion check")
        if field_report.get("task_id") != TASK or field_report.get("report_id") != REPORT or field_report.get("errors"):
            raise ValueError("v57 field-shift gate failed")
        if grid_audit.get("mapping_pass") is not True:
            raise ValueError("v59 Huygens image-axis audit failed")
        if geometry.get("native_geometry_physics_gate_pass") is not True:
            raise ValueError("v53 fixed geometry physics gate failed")
        if base37.get("task_id") != TASK or base37.get("report_id") != REPORT or len(base37.get("fields", [])) != 185 or base37.get("errors"):
            raise ValueError("v63 37-node comparison dataset incomplete or wrong task")
        nodes, pattern = core_nodes()
        radii = np.linalg.norm(pattern, axis=1)
        if np.max(radii) > CORE_RADIUS_MM + 1e-12 or len(nodes) != 905:
            raise ValueError("181-node source quadrature failed disk/count gate")
        resume_fields, resume_audit = load_verified_v71_prefix(nodes)
        report["fields"].extend(resume_fields)
        report["resume_import"] = resume_audit
        dump(OUT / "recovery_preflight.json", resume_audit)
        report["source_design"] = {"node_count_per_fiber": NODES_PER_FIBER, "total_fields": len(nodes),
                                   "max_core_radius_mm": float(radii.max()), "min_core_radius_mm": float(radii.min()),
                                   "area_weight_sum_each_fiber": 1.0, "all_nodes_inside_full_core": True,
                                   "xy_offsets_mm": pattern.tolist()}
        report["prelaunch_processes"] = nc.processes()
        if report["prelaunch_processes"]:
            raise RuntimeError("OpticStudio process exists; refusing launch")
        Z, app = nc.connect()
        system = app.PrimarySystem
        report["owned_processes_after_connect"] = nc.processes()
        system.LoadFile(str(MODEL_IN), False)
        system.SystemData.Wavelengths.GetWavelength(1).Wavelength = WAVELENGTH_NM/1000.0
        rows = geometry["native_model"]["surface_table"]
        detector = int(next(q["surface"] for q in rows if q["name"] == "Fixed_8192_detector"))
        grating = int(next(q["surface"] for q in rows if q["name"] == "Echelle_79lpm"))
        system.LDE.GetSurfaceAt(grating).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue = ORDER
        fields = system.SystemData.Fields
        fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight)
        fields.Normalization = Z.SystemData.FieldNormalizationType.Radial
        ref = fields.GetField(2)
        if abs(float(ref.X)) > 1e-10 or abs(float(ref.Y)-1.8) > 1e-10:
            raise RuntimeError("source field normalization reference changed")
        for item in nodes:
            fields.AddField(item["field_x_mm"], item["field_y_mm"], 1.0)
            item["field_number"] = int(fields.NumberOfFields)
        system.UpdateStatus()
        det_rotation, det_origin = nc.frame(system, detector)
        if np.max(np.abs(det_rotation-np.eye(3))) > 1e-12 or np.linalg.norm(det_origin) > 1e-9:
            raise RuntimeError("fixed detector frame changed")
        model_out = MODELS / "fixed_v57_181node_full_core_400nm_order56.zmx"
        system.SaveAs(str(model_out))
        report["native_model"] = {"path": str(model_out.relative_to(ROOT)), "sha256": sha(model_out)}
        origins = np.asarray([[q["field_x_mm"], q["field_y_mm"], 0.0] for q in nodes])
        directions = np.tile(np.asarray([[0.0, 0.0, 1.0]]), (len(nodes), 1))
        chief = nc.batch(Z, system, origins, directions, detector)
        for item, ray in zip(nodes, chief):
            item["chief_detector_local_mm"] = (det_rotation.T @ (ray[3:6]-det_origin)).tolist()
            item["chief_ray_valid"] = bool(int(ray[1]) == 0 and int(ray[2]) == 0 and int(ray[0]) == 1)
        if not all(q["chief_ray_valid"] for q in nodes):
            raise RuntimeError("one or more 181-node core chief rays failed")
        dump(OUT / "source_node_table.json", {"task_id": TASK, "report_id": REPORT, "nodes": nodes})
        for idx, item in enumerate(nodes, start=1):
            if idx <= len(resume_fields):
                continue
            analysis = system.Analyses.New_Analysis(Z.Analysis.AnalysisIDM.HuygensPsf)
            try:
                settings = Z.Analysis.Settings.Psf.IAS_HuygensPsf(analysis.GetSettings())
                settings.Field.SetFieldNumber(item["field_number"])
                settings.Wavelength.SetWavelengthNumber(1)
                settings.PupilSampleSize = Z.Analysis.SampleSizes.S_256x256
                settings.ImageSampleSize = Z.Analysis.SampleSizes.S_256x256
                settings.ImageDelta = IMAGE_DELTA_UM
                settings.Normalize = False
                settings.UseCentroid = False
                settings.UsePolarization = False
                stem = f"huygens_400nm_order56_f{item['fiber']:02d}_n{item['node']:03d}"
                cfg, txt, npz = (OUT / f"{stem}.{ext}" for ext in ("CFG", "txt", "npz"))
                settings.SaveTo(str(cfg))
                analysis.ApplyAndWaitForCompletion()
                result_set = analysis.GetResults()
                if int(result_set.NumberOfDataGrids) < 1:
                    raise RuntimeError(f"no Huygens grid: fiber {item['fiber']} node {item['node']}")
                result_set.GetTextFile(str(txt))
                grid = result_set.GetDataGrid(0)
                values = grid.Values
                intensity = np.asarray([[float(values[i, j]) for j in range(int(values.GetLength(1)))]
                                         for i in range(int(values.GetLength(0)))], dtype=np.float64)
                x = float(grid.MinX)+np.arange(intensity.shape[1])*float(grid.Dx)
                y = float(grid.MinY)+np.arange(intensity.shape[0])*float(grid.Dy)
                center = text_values(txt, "中心坐标")
                delta = float(np.max(np.abs(np.asarray(center)-np.asarray(item["chief_detector_local_mm"][:2])))*1000.0)
                if delta > 0.001:
                    raise RuntimeError(f"Huygens center/chief mismatch {delta} um")
                np.savez_compressed(npz, intensity_yx=intensity, x_local_um=x, y_local_um=y)
                border = np.concatenate((intensity[0], intensity[-1], intensity[1:-1, 0], intensity[1:-1, -1]))
                report["fields"].append({"fiber": item["fiber"], "node": item["node"], "field_number": item["field_number"],
                    "area_weight": item["area_weight"], "source_xy_mm": [item["field_x_mm"], item["field_y_mm"]],
                    "chief_detector_local_mm": item["chief_detector_local_mm"], "huygens_text_center_mm": center,
                    "chief_center_delta_um": delta, "cfg": str(cfg.relative_to(ROOT)), "text": str(txt.relative_to(ROOT)),
                    "npz": str(npz.relative_to(ROOT)), "grid": {"shape_yx": list(intensity.shape), "axes": ["image_y", "image_x"],
                    "dx_um": float(grid.Dx), "dy_um": float(grid.Dy), "min_x_um": float(grid.MinX), "min_y_um": float(grid.MinY),
                    "finite": bool(np.all(np.isfinite(intensity))), "sum_raw": float(intensity.sum()),
                    "integrated_sum_um2": float(intensity.sum()*grid.Dx*grid.Dy),
                    "border_fraction": float(border.sum()/intensity.sum())}})
            except Exception:
                report["errors"].append({"fiber": item["fiber"], "node": item["node"], "traceback": traceback.format_exc()})
            finally:
                analysis.Close()
            report["status"] = f"Huygens case {idx}/{len(nodes)} completed"
            dump(OUT / "continuation.json", report)
            print(json.dumps({"case": idx, "total": len(nodes), "fiber": item["fiber"],
                              "node": item["node"], "status": "ok" if not report["errors"] else "errors_recorded"}, ensure_ascii=False), flush=True)
        if len(report["fields"]) != 905 or report["errors"]:
            raise RuntimeError(f"expected 905 error-free fields; got {len(report['fields'])}, errors={len(report['errors'])}")
        # Pixel integration over the common detector pixel lattice, at the already checked 0.5 um subpixel step.
        centers = np.asarray([q["huygens_text_center_mm"] for q in report["fields"]], dtype=np.float64)*1000.0
        min_x = min(centers[:, 0]+min(q["grid"]["min_x_um"] for q in report["fields"]))
        max_x = max(centers[:, 0]+max(q["grid"]["min_x_um"]+(q["grid"]["shape_yx"][1]-1)*q["grid"]["dx_um"] for q in report["fields"]))
        min_y = min(centers[:, 1]+min(q["grid"]["min_y_um"] for q in report["fields"]))
        max_y = max(centers[:, 1]+max(q["grid"]["min_y_um"]+(q["grid"]["shape_yx"][0]-1)*q["grid"]["dy_um"] for q in report["fields"]))
        det_min = -DETECTOR_HALF_MM*1000.0
        ix0=max(0,int(np.floor((min_x-det_min)/PIXEL_UM))-1); ix1=min(8191,int(np.ceil((max_x-det_min)/PIXEL_UM))+1)
        iy0=max(0,int(np.floor((min_y-det_min)/PIXEL_UM))-1); iy1=min(8191,int(np.ceil((max_y-det_min)/PIXEL_UM))+1)
        ix=np.arange(ix0,ix1+1); iy=np.arange(iy0,iy1+1); sub=int(round(PIXEL_UM/SUBPIXEL_UM))
        xs=det_min+ix[:,None]*PIXEL_UM+(np.arange(sub)[None,:]+0.5)*SUBPIXEL_UM; xs=xs.ravel()
        ys=det_min+iy[:,None]*PIXEL_UM+(np.arange(sub)[None,:]+0.5)*SUBPIXEL_UM; ys=ys.ravel()
        pixel_results={}
        for fiber in range(1,6):
            resp=np.zeros((len(ys),len(xs)),dtype=np.float64)
            for field in (q for q in report["fields"] if q["fiber"]==fiber):
                with np.load(ROOT/field["npz"]) as z:
                    data=np.asarray(z["intensity_yx"],dtype=np.float64); xg=np.asarray(z["x_local_um"],dtype=np.float64); yg=np.asarray(z["y_local_um"],dtype=np.float64)
                interp=RegularGridInterpolator((yg,xg),data,bounds_error=False,fill_value=0.0)
                cx,cy=np.asarray(field["huygens_text_center_mm"])*1000.0
                for start in range(0,len(ys),96):
                    yy=ys[start:start+96]; X,Y=np.meshgrid(xs,yy); q=np.column_stack(((Y-cy).ravel(),(X-cx).ravel()))
                    resp[start:start+len(yy)]+=field["area_weight"]*interp(q).reshape(len(yy),len(xs))
            power=resp.reshape(len(iy),sub,len(ix),sub).sum(axis=(1,3))*SUBPIXEL_UM**2
            path=OUT/f"pixel_integrated_fiber{fiber}_400nm_order56.npz"
            np.savez_compressed(path,pixel_power=power,pixel_ix=ix,pixel_iy=iy,
                detector_pixel_center_x_um=det_min+(ix+0.5)*PIXEL_UM,detector_pixel_center_y_um=det_min+(iy+0.5)*PIXEL_UM)
            pixel_results[fiber]={"path":str(path.relative_to(ROOT)),"shape_yx":list(power.shape),"integrated_power_sum_raw":float(power.sum())}
        # Same fixed-order central dispersion definition as v60/v63.
        dispersion=[]; origins=np.asarray([[0.0,y,0.0] for y in FIBER_Y_MM]); directions=np.tile([[0.0,0.0,1.0]],(5,1))
        rays=[]
        for sign in (-1,1):
            system.SystemData.Wavelengths.GetWavelength(1).Wavelength=(WAVELENGTH_NM+sign*DISPERSION_STEP_NM)/1000.0
            system.LDE.GetSurfaceAt(grating).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=ORDER
            system.UpdateStatus(); rays.append(nc.batch(Z,system,origins,directions,detector))
        for k,yc in enumerate(FIBER_Y_MM):
            pminus=(det_rotation.T@(rays[0][k,3:6]-det_origin))[:2]; pplus=(det_rotation.T@(rays[1][k,3:6]-det_origin))[:2]
            d=(pplus-pminus)/(2*DISPERSION_STEP_NM)*1000.0; dhat=d/np.linalg.norm(d)
            with np.load(OUT/f"pixel_integrated_fiber{k+1}_400nm_order56.npz") as z:
                power=np.asarray(z["pixel_power"],dtype=np.float64); px=np.asarray(z["detector_pixel_center_x_um"]); py=np.asarray(z["detector_pixel_center_y_um"])
            xx,yy=np.meshgrid(px,py); center=(pminus+pplus)*500.0; coord=(xx-center[0])*dhat[0]+(yy-center[1])*dhat[1]
            bins=np.floor((coord+PIXEL_UM/2)/PIXEL_UM).astype(int); pb=np.arange(int(bins.min()),int(bins.max())+1)
            profile=np.asarray([power[bins==b].sum() for b in pb]); fw=fwhm_from_profile(pb*PIXEL_UM,profile)
            dispersion.append({"fiber":k+1,"dispersion_um_per_nm":float(np.linalg.norm(d)),"fwhm_um":fw,
                               "fwhm_nm":None if fw is None else float(fw/np.linalg.norm(d))})
        report["pixel_integration"]={"subpixel_um":SUBPIXEL_UM,"pixel_um":PIXEL_UM,"normalize":False,
            "results":pixel_results,"status":"same integration settings as v60/v63; source-node-count comparison only"}
        report["dispersion_and_preliminary_lsf"]={"difference_step_nm":DISPERSION_STEP_NM,"same_order":ORDER,"fibers":dispersion,
            "status":"single-step local differential; step-size convergence pending"}
        report["status"]="181-node full-core Huygens completed at 400 nm/order 56; source-node density comparison pending audit"
    except Exception:
        report["errors"].append(traceback.format_exc())
        report["status"]="failed; preserve and repair in an independent version"
    finally:
        if app is not None:
            app.CloseApplication(); report["owned_application_closed"]=True
        report["finished_utc"]=datetime.now(timezone.utc).isoformat()
        report["source_sha256"]={str(p.relative_to(ROOT)).replace("\\","/"):sha(p) for p in (CODE/"run_181node_core_huygens_400nm.py",CODE/"REPRODUCTION.md")}
        dump(OUT/"full_core_huygens_400nm.json",report); dump(OUT/"continuation.json",report)
        files=[{"path":str(p.relative_to(ROOT)).replace("\\","/"),"size_bytes":p.stat().st_size,"sha256":sha(p)}
               for p in sorted(q for q in OUT.rglob("*") if q.is_file() and q.name!="delivery_manifest.json")]
        dump(OUT/"delivery_manifest.json",{"task_id":TASK,"report_id":REPORT,"version":CODE.name,
            "files":files,"imported_v71_files":report.get("resume_import",{}).get("imported_files",[]),
            "missing_files":[],"hash_mismatches":[],"prior_v71_exit_reason":"unknown; both prior PIDs absent after case 552, no process exit record found"})
    return 0 if report["status"].startswith("181-node full-core Huygens completed") and not report["errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
