"""Independent readback of the sample-arm geometrical traces. All lengths are mm."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
RESULTS = ROOT / "work/04_results_and_datasets"

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def audit(folder):
    paths = [folder / name for name in ("geometry.json", "ray_traces.json")]
    g, cases = map(load, paths)
    config = load(RESULTS / "oap_corrected_fullband_inverse_20261021_v1/bundle/code/config.json")
    mapped = load(RESULTS / "michelson_5roi_20261124_v1/folded_plate_mapping_02/mapping.json")
    fields = np.array(config["spatial"]["roi_centers_m"]) * 1000
    assert fields.shape == (5, 2)
    np.testing.assert_allclose(fields, g["object_roi_uv_mm"], atol=1e-10, rtol=0)
    valid = {(w, j, p) for w in (200, 400, 600) for j in range(5) for p in range(5)}
    rows = {(c["wavelength_nm"], c["roi"], c["pupil"]) for c in cases}
    assert rows == valid and len(cases) == len(rows)
    centers = np.asarray(g["fiber_centers_mm"])
    frame = np.asarray(mapped["fold_frame_basis"])
    origin = np.asarray(g["new_fiber_plane_origin_p1_mm"])
    max_errors = defaultdict(list)
    shear = defaultdict(list)
    scan_spans = []
    depths = []
    for c in cases:
        wavelength, roi = c["wavelength_nm"], c["roi"]
        rays = {(p["path"], p["shift_mm"]): p for p in c["paths"]}
        sample = rays["prompt", 0]
        mouth = next(s for s in sample["arm"] if s["surface"] == "RF lower prompt reflection")
        field = np.array(g["object_uv_basis_fts"]) @ (np.array(mouth["xyz_mm"]) - g["RF_lower_vertex_mm"])
        np.testing.assert_allclose(field, fields[roi], atol=1e-8, rtol=0)
        for key in (("prompt", 0), ("cavity", 0), ("reference", -4), ("reference", 0), ("reference", 4)):
            ray = rays[key]
            assert ray["valid"] and all(s["native_alive"] for s in ray["arm"] + ray["relay"])
            point = (np.asarray(ray["relay"][-1]["xyz_mm"]) - origin) @ frame
            distances = np.linalg.norm(centers - point[:2], axis=1)
            assert distances.argmin() == roi and distances[roi] < g["fiber_radius_mm"]
            max_errors[key[0]].append(float(distances[roi]))
        def common_point_opd(fixed, shift):
            target = rays[fixed, 0]["arm"][-1]
            ref = rays["reference", shift]["arm"][-1]
            displacement = np.array(target["xyz_mm"]) - ref["xyz_mm"]
            return ref["opl_mm"] - target["opl_mm"] + np.dot(displacement, ref["direction"])
        for branch in ("prompt", "cavity"):
            low, high = [common_point_opd(branch, shift) for shift in (-4, 4)]
            assert low < 0 < high
            scan_spans.append(high - low)
        if roi == 0 and c["pupil"] == 0:
            ends = [rays[label, 0]["arm"][-1] for label in ("prompt", "reference")]
            shear[wavelength] = float(np.linalg.norm(np.subtract(*[e["xyz_mm"] for e in ends])))
            depths.append([wavelength, float(common_point_opd("prompt",0)-common_point_opd("cavity",0))])
    return {"input_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
            "case_count":len(cases), "hits_per_branch":{k:len(v) for k,v in max_errors.items()},
            "max_distance_to_assigned_core_um":{k:1000*max(v) for k,v in max_errors.items()},
            "common_point_scan_span_mm":[float(min(scan_spans)),float(max(scan_spans))],
            "all_two_returns_bracketed":True, "on_axis_cavity_delay_mm_by_wavelength_nm":depths,
            "on_axis_P1_prompt_ref_shear_mm_by_wavelength_nm":dict(shear)}

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args=parser.parse_args()
    print(json.dumps(audit(args.folder),indent=2))
