"""Generate the authorized B1 P0 nominal geometry/source audit (no optical model)."""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1"
TASK = "TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01"
CENTERS_UM = {
    "C": (0.0, 0.0),
    "Xm": (-250.0, 0.0),
    "Xp": (250.0, 0.0),
    "Ym": (0.0, -250.0),
    "Yp": (0.0, 250.0),
}
CANDIDATES = {
    "G1_primary": {"magnification_abs": 2.0, "core_um": 400.0, "bare_cladding_od_um": 440.0,
                   "outer_diameter_status": "440 um is user-approved nominal bare-cladding assumption; no product datasheet found"},
    "G0_backup": {"magnification_abs": 0.25, "core_um": 50.0, "bare_cladding_od_um": 125.0,
                  "outer_diameter_status": "125 um is an unverified nominal assumption from prior design notes, not a confirmed product"},
}


def write_json(path: Path, obj: object) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    names = list(CENTERS_UM)
    pairs = [(names[i], names[j]) for i in range(5) for j in range(i + 1, 5)]
    inputs = {
        "task_id": TASK,
        "phase": "P0",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "dimension provenance and nominal common-image-plane geometry only; no ray trace or optical simulation",
        "sample_roi_centers_um": CENTERS_UM,
        "sample_roi_diameter_um": 200.0,
        "object_side_na_nominal": 0.0125,
        "candidates": CANDIDATES,
        "assumptions_and_limits": [
            "G1 400 um core / 440 um bare-cladding OD and |M|=2 are user-approved design assumptions, not vendor-confirmed product dimensions.",
            "G0 50 um core is retained as backup; 125 um cladding OD is only an unverified nominal assumption from prior notes.",
            "Only the five common-plane endpoint centers are evaluated. Bare-fiber circle clearance is not actual assembly feasibility.",
            "Coating, ferrule/seat, adhesive, stripped length, fanout routing and bend radius are unknown and excluded from clearance calculations.",
            "Image coordinates use simple scale-only mapping. Reflection flips, rotation, distortion, focal plane and real image coordinates require P1 and are not checked.",
        ],
        "source_documents": [
            "wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md §3, §8",
            "wiki/04_Experiments/Receiver_ROI_Design_20261027.md",
            "wiki/组会汇报/notes_1028.md §10",
        ],
    }
    write_json(OUT / "p0_inputs.json", inputs)

    src_rows = [
        ("ROI diameter", "200 um", "approved project geometry", "TASK_B1... §3/§8", "known for this nominal task"),
        ("ROI centers", "C=(0,0); Xm=(-250,0); Xp=(250,0); Ym=(0,-250); Yp=(0,250) um", "approved project geometry", "TASK_B1... §3", "known for this nominal task"),
        ("object-side NA", "0.0125", "approved nominal design input", "TASK_B1... §3", "not illumination NA or fiber NA"),
        ("G1 core diameter", "400 um", "user-approved design assumption", "user decision recorded TASK_B1... §8", "no vendor product identity/datasheet"),
        ("G1 bare-cladding OD", "440 um", "user-approved design assumption", "user decision recorded TASK_B1... §8", "no vendor product identity/datasheet"),
        ("G1 absolute magnification", "2.0 nominal", "user-approved design assumption", "user decision recorded TASK_B1... §8", "no optical system built or verified"),
        ("G0 core diameter", "50 um", "backup design value from prior project note", "wiki/04_Experiments/Receiver_ROI_Design_20261027.md", "fiber product identity unconfirmed"),
        ("G0 bare-cladding OD", "125 um", "unverified nominal assumption", "wiki/04_Experiments/Receiver_ROI_Design_20261027.md", "not a vendor-confirmed value"),
        ("G0 absolute magnification", "0.25 nominal", "prior design comparison", "wiki/04_Experiments/Receiver_ROI_Design_20261027.md", "not part of approved main candidate"),
        ("coating diameter/material", "unknown", "no source found in inspected local notes/reference listing", "not available", "must not be inferred from bare-cladding OD"),
        ("ferrule/seat/groove/holder dimensions", "unknown", "no source found in inspected local notes/reference listing", "not available", "mechanical envelope not evaluated"),
        ("adhesive and stripped length", "unknown", "no source found in inspected local notes/reference listing", "not available", "assembly clearance and exposed length not evaluated"),
        ("fanout route and minimum bend radius", "unknown", "no source found in inspected local notes/reference listing", "not available", "downstream routing not evaluated"),
    ]
    with (OUT / "dimension_sources.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["item", "value", "source_class", "evidence_source", "qualification"])
        w.writerows(src_rows)

    with (OUT / "geometry_and_clearance.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["candidate", "pair", "object_center_distance_um", "image_center_distance_um",
                    "image_core_diameter_um", "image_bare_cladding_od_um", "core_signed_clearance_um",
                    "bare_cladding_signed_clearance_um", "object_side_na", "paraxial_image_na",
                    "full_5roi_image_envelope_um", "outer_diameter_source_status"])
        for candidate, p in CANDIDATES.items():
            m = p["magnification_abs"]
            core_img = p["core_um"]
            clad_img = p["bare_cladding_od_um"]
            envelope = m * (500.0 + 200.0)
            for a, b in pairs:
                ax, ay = CENTERS_UM[a]
                bx, by = CENTERS_UM[b]
                d_obj = math.hypot(ax - bx, ay - by)
                d_img = d_obj * m
                w.writerow([candidate, f"{a}-{b}", f"{d_obj:.9f}", f"{d_img:.9f}", f"{core_img:.9f}",
                            f"{clad_img:.9f}", f"{d_img-core_img:.9f}", f"{d_img-clad_img:.9f}",
                            "0.0125", f"{0.0125/m:.9f}", f"{envelope:.9f}", p["outer_diameter_status"]])
    summary = {
        "task_id": TASK, "phase": "P0", "status": "delivered_waiting_research_review",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "checks": {
            "inputs_and_user_assumptions_traceable": True,
            "all_10_pairwise_distances_per_candidate_calculated": True,
            "nominal_core_clearance_calculated": True,
            "bare_cladding_assumption_clearance_calculated": True,
            "actual_product_dimensions_confirmed": False,
            "coating_seat_adhesive_stripped_length_fanout_bend_confirmed": False,
            "actual_mechanical_assembly_feasibility": False,
            "reflection_flip_rotation_distortion_or_real_image_plane_checked": False,
            "opticstudio_api_license_probe_passed": False,
        },
        "nominal_geometry_findings": {
            "G1_primary": "core gap at nearest 500 um image pitch = 100 um; nominal bare-cladding gap = 60 um. This does not include coating or mechanics and does not certify assembly.",
            "G0_backup": "nominal 125 um cladding model gives negative gaps for 62.5 um adjacent pitches (-62.5 um), diagonal 88.388 um pitches (-36.612 um), and zero gap at 125 um opposite pitch. This only rejects the nominal five-end coplanar packing assumption, not sequential/single-head or other structures.",
            "object_side_na": "0.0125 nominal; first-order paraxial image NA is 0.00625 for G1 and 0.05 for G0; not a Zemax result.",
        },
        "api_and_environment": "See p0_environment.json. Product executable and ZOSAPI assemblies were not found in the registered Optics install roots; no owned-instance probe was launched. License daemon service is separate evidence and does not prove an OpticStudio API entitlement.",
        "stop_point": "P0 only; stop here and await Research review. Do not enter P1 automatically.",
    }
    write_json(OUT / "p0_summary.json", summary)
    (OUT / "p0_geometry.log").write_text(
        "P0 local geometry calculation; no Zemax, trace, PSF, POP, cloud, GPU, full-spectrum, or inverse calculation.\n"
        f"task_id={TASK}\n" +
        "command= D:\\Users\\wuxianzhi\\anaconda3\\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_geometry.py\n"
        "result=10 pair rows per candidate; see geometry_and_clearance.csv\n",
        encoding="utf-8",
    )
    print(json.dumps({"task_id": TASK, "output": str(OUT), "pair_rows": 20, "status": "generated"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
