"""Read-only structural and arithmetic checks for the generated B1 P0 outputs."""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1"
EXPECTED_OBJECT_DISTANCE_UM = {
    "C-Xm": 250.0, "C-Xp": 250.0, "C-Ym": 250.0, "C-Yp": 250.0,
    "Xm-Xp": 500.0, "Ym-Yp": 500.0,
    "Xm-Ym": math.sqrt(125000.0), "Xm-Yp": math.sqrt(125000.0),
    "Xp-Ym": math.sqrt(125000.0), "Xp-Yp": math.sqrt(125000.0),
}
EXPECTED_MAGNIFICATION = {"G1_primary": 2.0, "G0_backup": 0.25}


def main() -> None:
    rows = list(csv.DictReader((OUT / "geometry_and_clearance.csv").open(encoding="utf-8-sig", newline="")))
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        grouped.setdefault(row["candidate"], []).append(row)
        d_obj = float(row["object_center_distance_um"])
        d_img = float(row["image_center_distance_um"])
        core = float(row["image_core_diameter_um"])
        clad = float(row["image_bare_cladding_od_um"])
        m = EXPECTED_MAGNIFICATION[row["candidate"]]
        assert math.isclose(d_obj, EXPECTED_OBJECT_DISTANCE_UM[row["pair"]], rel_tol=0.0, abs_tol=1e-8)
        assert math.isclose(d_img, d_obj * m, rel_tol=0.0, abs_tol=1e-8)
        assert math.isclose(float(row["core_signed_clearance_um"]), d_img - core, abs_tol=1e-8)
        assert math.isclose(float(row["bare_cladding_signed_clearance_um"]), d_img - clad, abs_tol=1e-8)
    assert len(rows) == 20
    assert set(grouped) == {"G1_primary", "G0_backup"}
    assert all(len(grouped[name]) == 10 for name in grouped)
    g1_min_clad = min(float(r["bare_cladding_signed_clearance_um"]) for r in grouped["G1_primary"])
    g0_clad = [float(r["bare_cladding_signed_clearance_um"]) for r in grouped["G0_backup"]]
    assert math.isclose(g1_min_clad, 60.0, abs_tol=1e-8)
    assert min(g0_clad) < 0.0 and any(math.isclose(v, 0.0, abs_tol=1e-8) for v in g0_clad)
    api = json.loads((OUT / "p0_api_probe.json").read_text(encoding="utf-8"))
    assert api["probe_passed"] and api["api_license_valid"] and api["own_application_closed"]
    env = json.loads((OUT / "p0_environment.json").read_text(encoding="utf-8"))
    assert env["registered_install_root_checks"][-1]["OpticStudio.exe"]
    result = {
        "task_id": "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01",
        "phase": "P0",
        "checked_utc": datetime.now(timezone.utc).isoformat(),
        "passed": True,
        "checks": {"geometry_rows": len(rows), "candidate_groups": {k: len(v) for k, v in grouped.items()},
                    "clearance_arithmetic": "passed", "G1_min_nominal_cladding_gap_um": g1_min_clad,
                    "G0_cladding_overlap_and_tangent_detected": True,
                    "API_probe_license_and_owned_close": True},
        "boundary": "Checks generated geometry arithmetic and P0 API evidence only; no ray trace, optical validation, or actual mechanical assembly qualification.",
    }
    (OUT / "p0_validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
