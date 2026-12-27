"""Observation and blind fitting shard entry points."""
import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from design import (
    FLAGS, OUT, ROOT, UP, UP_CODE, atomic_json, file_sha256, read_json, tier_config, verify_npz,
)
import numpy as np
from stage_b_config import NPZ_WHITELIST_FIELDS, PUBLIC_CAL_CSVS, verify_file_sha256

REALIZED_FIELDS = (
    "B1b_rel_dn_rel_dk_abs_dk", "E2_fraction", "B3_cav_ref_ppm", "D1_shift_scale_angle",
    "B2_dc_and_vibration", "RF_delta_T_K_delta_d_nm", "calibration_residual_pressure",
    "PZT_true_nm", "wavelength_drift_nm", "speckle_delta_field", "source_frame_fluctuation",
    "sample_exposure_by_ROI_J_m2",
)


def observe(case):
    from observe_stage_b import simulate_observation
    from stage_b_config import PROTOCOL_PATH, VAULT_DIR
    protocol = read_json(PROTOCOL_PATH)
    truth = read_json(VAULT_DIR / "truth_specimens_n48.json")["specimens"]
    return simulate_observation(
        case["spec"], np.asarray(truth[case["spec"]["specimen_id"]]),
        tier_cfg=tier_config(case, protocol["perturbation_tiers_and_drift"]),
    )


def obs_shard(plan, selected):
    for i, key in enumerate(selected, 1):
        payload, diagnostic = observe(plan[key])
        realized = diagnostic.pop("_realized")
        physical_audit = {}
        for field in REALIZED_FIELDS:
            value = np.asarray(realized[field])
            if field == "speckle_delta_field":
                physical_audit[field] = {
                    "rms": float(np.sqrt(np.mean(np.abs(value)**2))),
                    "array_bytes_sha256": hashlib.sha256(value.tobytes()).hexdigest(),
                }
            else:
                physical_audit[field] = value.tolist()
        diagnostic["realized_selected_fields"] = physical_audit
        with (OUT / "observations" / f"{key}.npz").open("xb") as stream:
            np.savez_compressed(stream, **payload)
        atomic_json(OUT / "diagnostics" / f"{key}.json", diagnostic)
        if i % 12 == 0 or i == len(selected):
            print(f"{i}/{len(selected)} {key}", flush=True)


def solve_shard(plan, selected, phase, plan_path):
    import solve_stage_b as solver
    from stage_b_config import INPUTS_DIR
    from threadpoolctl import threadpool_info

    source = read_json(UP / "scientific_frozen_inputs.json")["before"]["scientific"]
    freeze = read_json(UP / "code_and_inputs_freeze.json")
    commit = read_json(UP / "truth_commitment_pre_obs.json")
    solver.SOURCE_BINDING = freeze["source_sha256"]
    assert solver.SOURCE_BINDING == commit["source_sha256"]
    solver.FIT_DIR = OUT / "fits"
    material_files = ("tio2_siefke.yml", "cu_johnson.yml")
    public_deps = [
        ROOT / rel for rel in source
        if (Path(rel).name in material_files or (
            Path(rel).suffix == ".py"
            and not any(token in rel.lower() for token in (
                "/scoring_only/", "/private_truth_vault/", "truth", "/fits/", "/observations/",
                "/observe", "/scorer", "/plan", "/blind_m1_m3/", "/m2_prior_sweep/",
                "/score.py", "/diagnose.py",
            ))
        ))
    ]
    prior_path = INPUTS_DIR / "blind_prior_p2p0_public.json"
    seal_path = OUT / f"observations_{phase}_seal.json"
    paths = {key: OUT / "observations" / f"{key}.npz" for key in selected}
    pools = threadpool_info()
    assert pools and all(pool["num_threads"] == 1 for pool in pools), pools
    solver._install_audit_hook([
        *public_deps, plan_path, seal_path, prior_path, *paths.values(),
        *[INPUTS_DIR / name for name in PUBLIC_CAL_CSVS],
        *[UP_CODE / name for name in ("stage_b_config.py", "csv_response_kernel.py", "solve_stage_b.py")],
    ])
    for path in (
        UP / "private_truth_vault" / "truth_specimens_n48.json",
        UP / "private_truth_vault" / "prior_p2p0_sealed.json",
        UP / "scores_stage_b_cases.csv", UP / "observations" / f"{plan[selected[0]]['spec']['key']}.npz",
        OUT / "diagnostics" / f"{selected[0]}.json",
    ):
        try:
            path.open("rb").close()
        except PermissionError:
            continue
        raise RuntimeError(f"Blind solver read gate failed: {path}")
    print(f"blind_read_probes_denied=5 threadpools={pools}", flush=True)
    verify_file_sha256(prior_path, commit["blind_prior_p2p0_public_sha256"])
    prior_pub = read_json(prior_path)
    seal = read_json(seal_path)
    verify_file_sha256(plan_path, seal["plan_sha256"])

    for i, key in enumerate(selected, 1):
        spec = plan[key]["spec"]
        obs_hash = seal["observations"][key]["npz"]
        verify_file_sha256(paths[key], obs_hash)
        with np.load(paths[key], allow_pickle=False) as data:
            verify_npz(data, NPZ_WHITELIST_FIELDS)
            frame = {field: data[field] for field in ("wave_nm", "sigma_r", "r_hat", "cross_cal_e")}
        assert np.array_equal(spec["wave_nm"], frame["wave_nm"])
        # The Stage B key preserves the original search seed while key here identifies the output.
        fit = solver.solve_case(spec["key"], spec, frame, prior_pub)
        atomic_json(OUT / "fits" / f"{key}.json", {
            "case_id": key, "upstream_key": spec["key"], "observation_sha256": obs_hash, **fit,
        })
        if i % 8 == 0 or i == len(selected):
            print(f"{i}/{len(selected)} {key} {fit['elapsed_s']:.2f}s", flush=True)


def main():
    phase, role, index, shards = sys.argv[1:]
    plan_path = OUT / f"plan_{phase}.json"
    plan = read_json(plan_path)
    selected = list(plan)[int(index)::int(shards)]
    if role == "observe":
        obs_shard(plan, selected)
    elif role == "solve":
        solve_shard(plan, selected, phase, plan_path)
    else:
        raise ValueError(role)
    print(f"executed_count={len(selected)} skipped_count=0", flush=True)


if __name__ == "__main__":
    main()
