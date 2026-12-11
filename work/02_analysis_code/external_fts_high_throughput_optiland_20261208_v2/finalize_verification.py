"""Aggregate design gates and SHA-256 inventory after the full v2 run."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
OUT = ROOT / "work/04_results_and_datasets" / CODE.name
BASELINE = OUT.with_name("external_fts_high_throughput_optiland_20261204_v1")
MANIFEST = OUT / "design_verification_manifest.json"


def read(directory, name):
    return json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))


def report(old=False):
    source = BASELINE if old else OUT
    k = read(source, "kohler_verification")
    r = read(source, "return_fts_verification")
    p = read(source, "radiometric_stage2_workpoint")
    case = next(x for x in k["cases"] if x["wave_nm"] == 400.0 and x["na_sample"] == .0125)
    rows = []
    for record in r["crosstalk_records"]:
        matrix = record["matrix_5x5"]
        size = len(matrix)
        rays = record.get("rays_per_roi", 20000)
        arms = record.get("per_arm_count_matrices_5x5", [])
        joint = record.get("joint_count_matrix_5x5")
        observed_off = max([round(matrix[i][j]*rays) for i in range(size) for j in range(size) if i != j]
                           + [arm[i][j] for arm in arms for i in range(size) for j in range(size) if i != j])
        rows.append({
            "na": record["na_sample"], "wave_nm": record["wave_nm"], "opd_mm": record["opd_mm"],
            "self_capture_by_core": record["self_capture_per_roi"],
            "worst_midpoint_capture": record["min_self_capture"],
            "both_arms_worst_capture": min(joint[i][i] for i in range(size))/rays if joint else None,
            "both_arm_self_capture_by_core": [joint[i][i]/rays for i in range(size)] if joint else None,
            "max_off_diagonal_count": observed_off,
            "worst_disk_visibility": record["min_disk_visibility"],
        })

    def capture_range(selected):
        return {
            "cases": len(selected), "cores": len(selected)*5,
            "worst_per_case_range": extrema(x["worst_midpoint_capture"] for x in selected),
            "all_cores_range": extrema(v for x in selected for v in x["self_capture_by_core"]),
            "both_arms_worst_per_case_range": extrema(x["both_arms_worst_capture"] for x in selected) if not old else None,
            "both_arm_all_cores_range": extrema(v for x in selected for v in x["both_arm_self_capture_by_core"])
            if not old else None,
        }

    zeros = {str(w): max(abs(row["opd_mean_minus_nom_nm"]) for row in r["opd_audit"]
                         if row["opd_mm"] == 0 and row["wave_nm"] == w) for w in (200, 400, 600)}
    return {
        "mean_incident_uW_400nm_na_0125": case["roi_mean_lossless_uW"],
        "roi_incident_uW_400nm_na_0125": [stat["p_lossless_uW"] for stat in case["roi_stats"]],
        "uniformity_400nm_na_0125": case["roi_uniformity_min_over_max"],
        "chief_tilt_400nm_na_0125_mrad": max(stat["chief_tilt_air_mrad"] for stat in case["roi_stats"]),
        "convergence": k["convergence_200k_vs_600k"],
        "u_rms_um_400nm_zero_opd": r["u_vs_z_oap4_oap5"]["U_same_side_x"]["max_rms_um"],
        "z_rms_um_400nm_zero_opd": r["u_vs_z_oap4_oap5"]["Z_opposite_side_y"]["max_rms_um"],
        "u_rms_um_400nm_all_opd": max(max(x["rmsA_um"],x["rmsB_um"])
                                      for x in r["spot_records"] if x["wave_nm"] == 400),
        "absolute_max_mean_residual_at_zero_opd_nm": zeros,
        "min_200nm_plus_8mm_disk_visibility": min(x["worst_disk_visibility"] for x in rows
                                                 if x["wave_nm"] == 200 and x["opd_mm"] == 8),
        "max_off_diagonal_counts_per_case": max(x["max_off_diagonal_count"] for x in rows),
        "single_port_dc_uW_at_na_0125": {x["scenario_id"]: x["detector_dc_power_uW"]
                                         for x in p["power_records"] if x["na_sample"] == .0125},
        "v1_common_90_cores": capture_range([x for x in rows if x["opd_mm"] >= 0]),
        "all_cores": capture_range(rows),
        "case_rows": rows,
    }


def extrema(values):
    ordered = list(values)
    return [min(ordered), max(ordered)]


def file_digest(path):
    with path.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inventory():
    wheel = OUT / "runtime/optiland-0.6.1-py3-none-any.whl"
    frozen_inputs = [
        BASELINE / "design_verification_manifest.json",
        *[BASELINE / f"{name}.json" for name in
          ("kohler_verification", "return_fts_verification", "radiometric_stage2_workpoint")],
        ROOT / "wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv",
    ]
    for directory, names in [
        ("work/02_analysis_code/external_fts_high_throughput_optiland_20261204_v1",
         ["kohler_illuminator_optiland.py", "return_fts_relay_optiland.py", "optiland_primitives.py"]),
        ("work/02_analysis_code/external_fts_noise_budget_20261203_v1",
         ["physics_chain.py", "stage1_random_covariance.py"]),
        ("work/02_analysis_code/michelson_5roi_tilt001_20261129_v1",
         ["fit_seven_v1.py", "fit_gap_v1.py", "prepare_run_v1.py"]),
        ("work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1",
         ["collection_20261021_111120/data/known.json", "data/instrument.npz",
          "bundle/frozen/interfaces.py", "bundle/code/model.py"]),
        ("work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1",
         ["joint_inverse_de_03/fit.json", "joint_inverse_de_03/score.json",
          "collected_01/output/guard_filon_correction_01/data.npz",
          "collected_01/output/guard_filon_correction_01/report.json"]),
        ("work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1",
         ["common_workpoint_summary.json"]),
    ]:
        frozen_inputs.extend(ROOT / directory / name for name in names)
    index_dir = ROOT / "work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data"
    frozen_inputs.extend(index_dir.glob("field_*.json"))
    own_files = [p for p in CODE.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    own_files += [p for p in OUT.rglob("*") if p.is_file() and p != MANIFEST and "runtime" not in p.parts]
    return {
        "schema": 1,
        "hash_algorithm": "SHA-256",
        "base": "STACK_simu repository root",
        "runtime_cache": "The extracted wheel and matplotlib caches are regenerable from the hashed Optiland wheel and the named Python environment.",
        "unhashed_self": MANIFEST.relative_to(ROOT).as_posix(),
        "files": {p.relative_to(ROOT).as_posix(): file_digest(p) for p in sorted([*own_files, wheel])},
        "frozen_inputs": {p.relative_to(ROOT).as_posix(): file_digest(p) for p in sorted(frozen_inputs)},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()
    if args.verify:
        saved = json.loads(MANIFEST.read_text(encoding="utf-8"))
        actual = inventory()
        for group in ("files", "frozen_inputs"):
            changed = [name for name in saved[group].keys() | actual[group].keys()
                       if actual[group].get(name) != saved[group].get(name)]
            if changed:
                raise RuntimeError(f"Inventory mismatch: {changed}")
        print(f"Verified {len(saved['files']) + len(saved['frozen_inputs'])} SHA-256 digests.")
        return
    mechanical = read(OUT, "mechanical_clearance_audit")
    v1, v2 = report(old=True), report()
    primitive = read(OUT, "optiland_primitives_verification")
    gates = {
        "native_oap_direction_lt_1e_13": primitive["oap45_bidirectional"]["dir_err"] < 1e-13,
        "native_oap_focus_error_lt_1e_13_mm": primitive["oap45_bidirectional"]["spot_err_mm"] < 1e-13,
        "uniformity_ge_0_92": v2["uniformity_400nm_na_0125"] >= .92,
        "chief_tilt_le_0_2_mrad": v2["chief_tilt_400nm_na_0125_mrad"] <= .2,
        "mean_incident_within_approximate_power_band": 80.5 <= v2["mean_incident_uW_400nm_na_0125"] <= 82.5,
        "rms_400nm_le_0_1_um": v2["u_rms_um_400nm_all_opd"] <= .1,
        "zero_opd_residual_rounds_to_0_000_nm": max(v2["absolute_max_mean_residual_at_zero_opd_nm"].values()) < .0005,
        "200nm_plus_8mm_visibility_ge_0_99": v2["min_200nm_plus_8mm_disk_visibility"] >= .99,
        "both_arms_capture_ge_98_5_pct": v2["all_cores"]["both_arm_all_cores_range"][0] >= .985,
        "no_geometric_off_diagonal_hits": v2["max_off_diagonal_counts_per_case"] == 0,
        "full_opd_grid": v2["all_cores"]["cores"] == 135,
    }
    summary = {"geometry_gates": mechanical["gates"], "numerical_gates": gates, "v1": v1, "v2": v2}
    (OUT / "verification_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if not args.summary_only:
        MANIFEST.write_text(json.dumps(inventory(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"geometry": mechanical["gates"], "numerical": gates}, indent=2))
    if not all(mechanical["gates"].values()) or not all(gates.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
