"""Process 1 (Patch P2): Independent truth vault generator and pre-observation commitment.

Uses independent TRUTH_SEED. Generates:
  - private_truth_vault/tier0_specimens_n8.json (8 representative specimens for pre-run P1 Tier-0 gate)
  - private_truth_vault/truth_specimens_n48.json (48 stratified independent bottom physical specimens)
  - private_truth_vault/prior_p2p0_sealed.json (sealed provenance of sigma=2.0 nm external prior)
  - inputs/blind_prior_p2p0_public.json (blind noisy prior centers ONLY; zero truth values)
  - truth_commitment_pre_obs.json (written BEFORE any observation generation; SHA-256 digests only)
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import numpy as np

from stage_b_config import (
    HI,
    INPUTS_DIR,
    LO,
    OUT,
    PARAM_NAMES,
    PRIOR_P2P0_SIGMA_NM,
    RECIPES_4,
    STRATA_SPEC_N48,
    V1_OUT,
    VAULT_DIR,
    atomic_json,
    file_sha256,
    pre_registered_n24_ids,
    read_json,
    rel_posix,
    sha256_bytes,
    stable_json_bytes,
    utc_now_iso,
    verify_file_sha256,
)

TRUTH_SEED = 2026122201


def _generate_n48_stratified(rng: np.random.Generator) -> tuple[dict[str, list[float]], dict[str, str]]:
    """Generate 48 stratified 8-parameter physical specimens (4-layer PMMA Caliber II, no BARC)."""
    specimens: dict[str, list[float]] = {}
    strata_map: dict[str, str] = {}
    idx = 0

    # Stratum 0: nominal_interior (16)
    # Interior L0 in [92, 108] um, interior films >2.5 nm from box edges, moderate tilt & arm
    lo_f_in = LO[3:7] + np.array([3.0, 2.5, 3.0, 3.0])
    hi_f_in = HI[3:7] - np.array([3.0, 2.5, 3.0, 3.0])
    for _ in range(16):
        p = np.array(
            [
                rng.uniform(92.0, 108.0),
                rng.uniform(-0.009, 0.009),
                rng.uniform(-0.009, 0.009),
                *(rng.uniform(lo_f_in[j], hi_f_in[j]) for j in range(4)),
                rng.uniform(-5.0, 5.0),
            ],
            dtype=float,
        )
        sid = f"{idx:02d}"
        specimens[sid] = p.tolist()
        strata_map[sid] = "nominal_interior"
        idx += 1

    # Stratum 1: near_gap_and_film_boundary (12)
    # Near gap ends (90.02-91.0 / 109.0-109.98 um) and/or 1-2 films within [0.30, 1.0] nm of box edges
    for j in range(12):
        # Alternate low/high gap ends and interior-gap + near-film-boundary mixes
        if j < 4:
            L0 = rng.uniform(90.02, 91.0) if (j % 2 == 0) else rng.uniform(109.0, 109.98)
            films = rng.uniform(lo_f_in, hi_f_in)
        elif j < 8:
            L0 = rng.uniform(92.0, 108.0)
            films = rng.uniform(lo_f_in, hi_f_in)
            k_edge = j % 4
            margin = rng.uniform(0.30, 1.00)
            films[k_edge] = LO[3 + k_edge] + margin if (j % 2 == 0) else HI[3 + k_edge] - margin
        else:
            L0 = rng.uniform(90.02, 91.0) if (j % 2 == 0) else rng.uniform(109.0, 109.98)
            films = rng.uniform(lo_f_in, hi_f_in)
            k_edge = (j - 8) % 4
            margin = rng.uniform(0.35, 1.00)
            films[k_edge] = LO[3 + k_edge] + margin if ((j // 2) % 2 == 0) else HI[3 + k_edge] - margin
        p = np.array(
            [
                L0,
                rng.uniform(-0.011, 0.011),
                rng.uniform(-0.011, 0.011),
                *films,
                rng.uniform(-6.5, 6.5),
            ],
            dtype=float,
        )
        sid = f"{idx:02d}"
        specimens[sid] = p.tolist()
        strata_map[sid] = "near_gap_and_film_boundary"
        idx += 1

    # Stratum 2: large_tilt_and_arm_stress (10)
    # High biaxial tilt (0.010-0.015 deg) and large reference arm offset (+/-7.0 to +/-9.6 um)
    for j in range(10):
        sx = rng.choice((-1.0, 1.0))
        sy = rng.choice((-1.0, 1.0))
        sdz = rng.choice((-1.0, 1.0))
        p = np.array(
            [
                rng.uniform(91.5, 108.5),
                sx * rng.uniform(0.010, 0.015),
                sy * rng.uniform(0.010, 0.015),
                *(rng.uniform(LO[3 + k] + 2.0, HI[3 + k] - 2.0) for k in range(4)),
                sdz * rng.uniform(7.0, 9.6),
            ],
            dtype=float,
        )
        sid = f"{idx:02d}"
        specimens[sid] = p.tolist()
        strata_map[sid] = "large_tilt_and_arm_stress"
        idx += 1

    # Stratum 3: recipe_weak_and_strong_extremes (10)
    # Conditioning-extreme 4-layer PMMA/PSS/SOC/TiO2 stacks across RECIPES_4 neighborhoods
    recipe_order = [0, 1, 2, 3, 4, 5, 1, 2, 3, 4]
    for j in range(10):
        base_f = RECIPES_4[recipe_order[j]].copy()
        pert_f = rng.uniform(-2.0, 2.0, size=4)
        films = np.clip(base_f + pert_f, LO[3:7] + 1.0, HI[3:7] - 1.0)
        p = np.array(
            [
                rng.uniform(91.0, 109.0),
                rng.uniform(-0.012, 0.012),
                rng.uniform(-0.012, 0.012),
                *films,
                rng.uniform(-7.0, 7.0),
            ],
            dtype=float,
        )
        sid = f"{idx:02d}"
        specimens[sid] = p.tolist()
        strata_map[sid] = "recipe_weak_and_strong_extremes"
        idx += 1

    assert idx == 48
    # Verify every specimen is strictly inside public box with film margin >= 0.25 nm
    for sid, vals in specimens.items():
        arr = np.asarray(vals, dtype=float)
        assert np.all(arr > LO) and np.all(arr < HI), f"Specimen {sid} out of box"
        min_m = float(np.min(np.minimum(arr[3:7] - LO[3:7], HI[3:7] - arr[3:7])))
        assert min_m >= 0.25, f"Specimen {sid} too close to film box: {min_m}"
    return specimens, strata_map


def run() -> None:
    from stage_b_config import FREEZE_PATH, PROTOCOL_PATH, master_seed_commitment, verify_code_and_inputs
    freeze = verify_code_and_inputs()
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    INPUTS_DIR.mkdir(parents=True, exist_ok=True)

    commit_path = OUT / "truth_commitment_pre_obs.json"
    p_t0 = VAULT_DIR / "tier0_specimens_n8.json"
    p_n48 = VAULT_DIR / "truth_specimens_n48.json"
    p_prior_sealed = VAULT_DIR / "prior_p2p0_sealed.json"
    p_prior_pub = INPUTS_DIR / "blind_prior_p2p0_public.json"

    if commit_path.exists():
        c = read_json(commit_path)
        verify_file_sha256(p_t0, c["tier0_specimens_n8_sha256"])
        verify_file_sha256(p_n48, c["truth_specimens_n48_sha256"])
        verify_file_sha256(p_prior_sealed, c["prior_p2p0_sealed_sha256"])
        verify_file_sha256(p_prior_pub, c["blind_prior_p2p0_public_sha256"])
        print("Verified existing pre-observation truth commitment:", c["commitment_sha256"], flush=True)
        return

    # Independent RNG streams spawned from TRUTH_SEED
    ss = np.random.SeedSequence(TRUTH_SEED)
    s_spec, s_prior, s_nonce = ss.spawn(3)
    rng_spec = np.random.default_rng(s_spec)
    rng_prior = np.random.default_rng(s_prior)
    rng_nonce = np.random.default_rng(s_nonce)

    # 1. Tier-0 8 representative specimens (inherited from A-v1/A-v2 geometry/recipe set for continuity)
    t0_src = read_json(V1_OUT / "scoring_only/truth.json")
    t0_vault = {
        "created_utc": utc_now_iso(),
        "provenance": "Inherited 8 representative bottom specimens from A-v1/A-v2 for P1 Tier-0 continuity",
        "parameter_names": list(PARAM_NAMES),
        "specimens": t0_src,
        "nonce_hex": rng_nonce.bytes(32).hex(),
    }
    atomic_json(p_t0, t0_vault)

    # 2. Stage B n=48 independent stratified physical specimens
    specimens_n48, strata_map = _generate_n48_stratified(rng_spec)
    n48_vault = {
        "created_utc": utc_now_iso(),
        "truth_seed": TRUTH_SEED,
        "n_specimens": 48,
        "parameter_names": list(PARAM_NAMES),
        "strata_counts": {name: nf for name, nf, _ in STRATA_SPEC_N48},
        "preregistered_n24_ids": pre_registered_n24_ids(),
        "strata_by_id": strata_map,
        "specimens": specimens_n48,
        "nonce_hex": rng_nonce.bytes(32).hex(),
    }
    atomic_json(p_n48, n48_vault)

    # 3. Independent external metrology prior P2p0 (sigma = 2.0 nm)
    prior_public_centers: dict[str, list[float]] = {}
    prior_errors_private: dict[str, list[float]] = {}
    for sid, vals in specimens_n48.items():
        d_true = np.asarray(vals[3:7], dtype=float)
        noise = rng_prior.normal(0.0, PRIOR_P2P0_SIGMA_NM, size=4)
        mu = np.clip(d_true + noise, LO[3:7] + 0.15, HI[3:7] - 0.15)
        prior_public_centers[sid] = [float(x) for x in mu]
        prior_errors_private[sid] = [float(x) for x in (mu - d_true)]

    prior_sealed = {
        "created_utc": utc_now_iso(),
        "truth_seed_child": "spawn_1_independent_prior_calibration_center",
        "sigma_nm": PRIOR_P2P0_SIGMA_NM,
        "prior_centers_nm": prior_public_centers,
        "realized_errors_nm_private": prior_errors_private,
        "empirical_error_rms_nm": float(
            np.sqrt(np.mean(np.array(list(prior_errors_private.values())) ** 2))
        ),
        "nonce_hex": rng_nonce.bytes(32).hex(),
    }
    atomic_json(p_prior_sealed, prior_sealed)

    # Public blind prior file (NO truth, NO realized errors)
    prior_public = {
        "created_utc": utc_now_iso(),
        "protocol_label": "P2p0",
        "sigma_nm": PRIOR_P2P0_SIGMA_NM,
        "layer_order": ["PMMA_nm", "PSS_nm", "SOC_nm", "TiO2_nm"],
        "note": "Blind independent external metrology prior centers ONLY; contains no truth values.",
        "prior_centers_nm": prior_public_centers,
    }
    atomic_json(p_prior_pub, prior_public)

    # 4. Pre-observation SHA-256 commitment (NO truth numbers whatsoever!)
    commit = {
        "created_utc": utc_now_iso(),
        "stage": "PROCESS_1_PRE_OBSERVATION_TRUTH_COMMITMENT",
        "contains_truth_values": False,
        "code_and_inputs_freeze_sha256": file_sha256(FREEZE_PATH),
        "final_python_sha256": {k: v for k, v in freeze["files"].items() if k.endswith(".py")},
        "source_sha256": freeze["source_sha256"],
        "protocol_sha256": file_sha256(PROTOCOL_PATH),
        "inputs_manifest_sha256": file_sha256(INPUTS_DIR / "inputs_manifest.json"),
        "pre_snapshot_sha256": file_sha256(OUT / "pre_snapshot.json"),
        "master_seed_commitment_sha256": master_seed_commitment(),
        "n_tier0": 8,
        "n_stage_b": 48,
        "strata_by_id_public": strata_map,
        "preregistered_n24_ids": pre_registered_n24_ids(),
        "tier0_specimens_n8_path": rel_posix(p_t0),
        "tier0_specimens_n8_sha256": file_sha256(p_t0),
        "truth_specimens_n48_path": rel_posix(p_n48),
        "truth_specimens_n48_sha256": file_sha256(p_n48),
        "prior_p2p0_sealed_path": rel_posix(p_prior_sealed),
        "prior_p2p0_sealed_sha256": file_sha256(p_prior_sealed),
        "blind_prior_p2p0_public_path": rel_posix(p_prior_pub),
        "blind_prior_p2p0_public_sha256": file_sha256(p_prior_pub),
    }
    commit["commitment_sha256"] = sha256_bytes(stable_json_bytes(commit))
    atomic_json(commit_path, commit)
    print(
        f"Process 1 DONE: created private_truth_vault/ & truth_commitment_pre_obs.json "
        f"(sha256={commit['commitment_sha256'][:16]}..., prior_rms={prior_sealed['empirical_error_rms_nm']:.3f} nm)",
        flush=True,
    )

    print("executed_count=1 skipped_count=0", flush=True)


if __name__ == "__main__":
    run()
