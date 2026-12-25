"""Process 4 (Patch P2): Tamper-checked independent Scorer and statistical paired inference.

Strictly verifies BEFORE opening private_truth_vault/:
  1. scientific_frozen_inputs.json (historical manifests old 942 / a_v1 473 / a_v2 396 intact)
  2. protocol_stage_b_exec_v3.json & inputs/inputs_manifest.json (every CSV/JSON digest)
  3. truth_commitment_pre_obs.json (UTC timestamp order & digest)
  4. observation_seal[_tier0].json (binds pre-obs commitment + 6-field NPZ whitelist)
  5. fits/fit_seal[_tier0].json & fits/isolation_probe.json (all private probes denied)
  6. 5 deterministic in-memory single-byte tamper rejection tests

ONLY AFTER all checks pass does it open private_truth_vault/ to score Tier-0 or Stage B.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from scipy.stats import binom
from csv_response_kernel import PRIMARY, TableCalibratedResponse
from stage_b_config import A01_MODEL_FLOOR, PROTOCOL_PATH, SCALE, design_matrix, stable_json_bytes
from observe_stage_b import verify_precommit

from stage_b_config import (
    FIT_DIR,
    FRINGE_JUMP_NM,
    GATE_CENTER_GAP_NM,
    GATE_FILM_BOUND_MARGIN_NM,
    GATE_MAX_5ROI_NM,
    GATE_MAX_TILT_DEG,
    GEOM,
    HI,
    INPUTS_DIR,
    LO,
    NPZ_WHITELIST_FIELDS,
    OBS_DIR,
    OUT,
    ROOT,
    VAULT_DIR,
    atomic_json,
    file_sha256,
    read_json,
    sha256_bytes,
    utc_now_iso,
    verify_file_sha256,
    wilson_ci_95,
    write_csv,
)


def _verify_bytes_digest(raw: bytes, expected_sha: str) -> None:
    if sha256_bytes(raw) != expected_sha:
        raise ValueError("Tampered payload rejected")


def _in_memory_tamper_checks(batch: str, obs_seal: dict, fit_seal: dict, commit: dict) -> dict:
    key0 = next((key for key in obs_seal["records"] if key in fit_seal["fits"] and "npz" in obs_seal["records"][key]), None)
    vault_file = (
        VAULT_DIR / "tier0_specimens_n8.json"
        if batch == "tier0"
        else VAULT_DIR / "truth_specimens_n48.json"
    )
    vault_sha = (
        commit["tier0_specimens_n8_sha256"]
        if batch == "tier0"
        else commit["truth_specimens_n48_sha256"]
    )
    inp_manifest = read_json(INPUTS_DIR / "inputs_manifest.json")
    csv_name = "filter_405nm_od5_table.csv"

    fixtures = {
        "truth_vault": (vault_file, vault_sha),
        "protocol_exec": (OUT / "protocol_stage_b_exec_v3.json", obs_seal["protocol_sha256"]),
        "calibration_csv": (INPUTS_DIR / csv_name, inp_manifest["files"][csv_name]["sha256"]),
    }
    if key0 is not None:
        fixtures["observation_npz"] = (OBS_DIR / f"{key0}.npz", obs_seal["records"][key0]["npz"])
        fixtures["fit_json"] = (FIT_DIR / f"{key0}.json", fit_seal["fits"][key0])
    outcomes = {}
    for label, (path, expected_sha) in fixtures.items():
        try:
            raw = path.read_bytes()
            _verify_bytes_digest(raw, expected_sha)
        except (OSError, ValueError) as exc:
            outcomes[label] = {"intact": "missing_or_corrupt", "error": str(exc)}
            continue
        pos = len(raw) // 2
        flipped = raw[:pos] + bytes([raw[pos] ^ 1]) + raw[pos + 1 :]
        try:
            _verify_bytes_digest(flipped, expected_sha)
            raise AssertionError(f"Tamper check FAILED: altered {label} was accepted")
        except ValueError:
            outcomes[label] = {
                "intact": "accepted",
                "single_byte_in_memory": "rejected",
                "byte_offset": pos,
            }
    return outcomes


def _verify_all_seals_before_opening_truth(batch: str) -> tuple[dict, dict, dict, dict, dict]:
    # 1. Verify frozen baseline
    frozen = read_json(OUT / "scientific_frozen_inputs.json")["before"]
    for rel, h in frozen["scientific"].items():
        verify_file_sha256(ROOT / rel, h)

    # 2. Verify inputs manifest & every input CSV/JSON
    inp_manifest = read_json(INPUTS_DIR / "inputs_manifest.json")
    for fname, meta in inp_manifest["files"].items():
        verify_file_sha256(INPUTS_DIR / fname, meta["sha256"])

    # 3. Verify pre-observation commitment & seals
    commit_path = OUT / "truth_commitment_pre_obs.json"
    obs_seal_path = OUT / ("observation_seal_tier0.json" if batch == "tier0" else "observation_seal.json")
    fit_seal_path = FIT_DIR / ("fit_seal_tier0.json" if batch == "tier0" else "fit_seal.json")
    plan_path = OUT / f"plan_{batch}_public.json"

    commit = verify_precommit()
    obs_seal = read_json(obs_seal_path)
    fit_seal = read_json(fit_seal_path)
    plan = read_json(plan_path)
    probe_path = FIT_DIR / ("isolation_probe_tier0.json" if batch == "tier0" else "isolation_probe_stage_b.json")
    iso = read_json(probe_path)

    assert commit["contains_truth_values"] is False
    assert iso["batch"] == batch and iso["all_private_denied"] is True and iso["probe_count"] == 14
    verify_file_sha256(commit_path, obs_seal["truth_commitment_pre_obs_sha256"])
    verify_file_sha256(OUT / "protocol_stage_b_exec_v3.json", obs_seal["protocol_sha256"])
    verify_file_sha256(INPUTS_DIR / "inputs_manifest.json", obs_seal["inputs_manifest_sha256"])
    verify_file_sha256(plan_path, obs_seal["plan_sha256"])
    verify_file_sha256(obs_seal_path, fit_seal["observation_seal_sha256"])
    verify_file_sha256(probe_path, fit_seal["policy_probe_sha256"])
    assert fit_seal["source_sha256"] == commit["source_sha256"]
    for seal_object in (obs_seal, fit_seal):
        assert seal_object["seal_self_sha256"] == sha256_bytes(stable_json_bytes(
            {k: v for k, v in seal_object.items() if k != "seal_self_sha256"}))

    # Verify UTC monotonic timestamp chain: truth_commitment <= obs_seal <= fit_seal
    t_commit = commit["created_utc"]
    t_obs = obs_seal["created_utc"]
    t_fit = fit_seal["created_utc"]
    assert t_commit <= t_obs, f"Timestamp violation: truth commit {t_commit} > obs seal {t_obs}"
    assert t_obs <= t_fit, f"Timestamp violation: obs seal {t_obs} > fit seal {t_fit}"

    invalid = {}
    for key in plan:
        try:
            rec = obs_seal["records"][key]
            npz_p = OBS_DIR / f"{key}.npz"
            verify_file_sha256(npz_p, rec["npz"])
            verify_file_sha256(OBS_DIR / f"{key}.json", rec["diagnostic"])
            verify_file_sha256(VAULT_DIR / "realized_perturbations" / batch / f"{key}.npz", rec["realized"])
            with np.load(npz_p, allow_pickle=False) as frame:
                if set(frame.files) != NPZ_WHITELIST_FIELDS or not all(np.isfinite(frame[k]).all() for k in frame.files):
                    raise ValueError("Invalid observation fields")
            fit_p = FIT_DIR / f"{key}.json"
            verify_file_sha256(fit_p, fit_seal["fits"][key])
            fdata = read_json(fit_p)
            expected_inputs = {
                "obs_npz_sha256": rec["npz"],
                "protocol_sha256": obs_seal["protocol_sha256"],
                "inputs_manifest_sha256": obs_seal["inputs_manifest_sha256"],
                "plan_sha256": obs_seal["plan_sha256"],
                "source_sha256": commit["source_sha256"],
            }
            if fdata["inputs"] != expected_inputs or any(
                prot not in fdata for prot in plan[key]["protocols"] if prot != "T0"
            ) or "A01" not in fdata:
                raise ValueError("Fit input binding or protocol block mismatch")
        except (OSError, ValueError, KeyError) as exc:
            invalid[key] = str(exc)

    tamper = _in_memory_tamper_checks(batch, obs_seal, fit_seal, commit)

    # 5. Verify vault file digest matches pre-observation commitment before returning
    vault_file = (
        VAULT_DIR / "tier0_specimens_n8.json"
        if batch == "tier0"
        else VAULT_DIR / "truth_specimens_n48.json"
    )
    expected_vault_sha = (
        commit["tier0_specimens_n8_sha256"]
        if batch == "tier0"
        else commit["truth_specimens_n48_sha256"]
    )
    verify_file_sha256(vault_file, expected_vault_sha)

    audit_info = {
        "verified_utc": utc_now_iso(),
        "batch": batch,
        "verification_order": [
            "1_frozen_historical_baselines",
            "2_protocol_and_inputs_manifest",
            "3_pre_obs_truth_commitment_and_utc_chain",
            "4_observation_seal_and_6field_npz_whitelist",
            "5_fit_seal_and_14probe_isolation_audit",
            "6_in_memory_single_byte_tamper_rejection",
            "7_open_private_truth_vault_and_score",
        ],
        "utc_timestamp_chain": {
            "truth_commitment_pre_obs": t_commit,
            "observation_seal": t_obs,
            "fit_seal": t_fit,
            "monotonic_verified": bool(t_commit <= t_obs <= t_fit),
        },
        "runtime_isolation_probe": iso,
        "probe_sha256": file_sha256(probe_path),
        "invalid_scheduled_cases": invalid,
        "tamper_rejection": tamper,
    }
    return commit, obs_seal, fit_seal, plan, audit_info


def _score_vector(p_fit: np.ndarray, p_true: np.ndarray) -> dict:
    coords_nm = np.asarray(GEOM["centers_nm"], dtype=float)
    diff = p_fit - p_true
    slopes_diff = np.tan(np.deg2rad(p_fit[1:3])) - np.tan(np.deg2rad(p_true[1:3]))
    roi_err = 1000.0 * diff[0] + coords_nm @ slopes_diff  # (5,) nm
    outer4_err = roi_err[1:]
    metric_8 = np.r_[1000.0 * diff[0], 250000.0 * slopes_diff, diff[3:7], 1000.0 * diff[7]]
    margins_film = np.minimum(p_fit[3:7] - LO[3:7], HI[3:7] - p_fit[3:7])
    min_film_margin = float(np.min(margins_film))
    return {
        "delta_L0_nm": float(1000.0 * diff[0]),
        "abs_L0_nm": float(abs(1000.0 * diff[0])),
        "delta_beta_x_deg": float(diff[1]),
        "delta_beta_y_deg": float(diff[2]),
        "max_tilt_deg": float(max(abs(diff[1]), abs(diff[2]))),
        "delta_PMMA_nm": float(diff[3]),
        "delta_PSS_nm": float(diff[4]),
        "delta_SOC_nm": float(diff[5]),
        "delta_TiO2_nm": float(diff[6]),
        "max_film_abs_nm": float(np.max(np.abs(diff[3:7]))),
        "delta_dz_arm_nm": float(1000.0 * diff[7]),
        "abs_dz_arm_nm": float(abs(1000.0 * diff[7])),
        "max_8param_nm": float(np.max(np.abs(metric_8))),
        "max_5roi_nm": float(np.max(np.abs(roi_err))),
        "max_outer4_roi_nm": float(np.max(np.abs(outer4_err))),
        "min_film_margin_nm": min_film_margin,
        "film_bound_hit": bool(min_film_margin <= GATE_FILM_BOUND_MARGIN_NM),
        "fringe_jump": bool(abs(1000.0 * diff[0]) > FRINGE_JUMP_NM),
    }


def _exact_mcnemar_p(b_win_a: int, c_win_b: int) -> float:
    n_disc = b_win_a + c_win_b
    if n_disc == 0:
        return 1.0
    k_min = min(b_win_a, c_win_b)
    return float(min(1.0, 2.0 * binom.cdf(k_min, n_disc, 0.5)))


def _stratified_paired_bootstrap(
    rows_a: dict[str, dict],
    rows_b: dict[str, dict],
    strata_by_id: dict[str, str],
    *,
    n_boot: int = 10000,
    seed: int = 2026122299,
) -> dict:
    ids = sorted(set(rows_a.keys()) & set(rows_b.keys()))
    assert len(ids) == len(rows_a) == len(rows_b)
    n = len(ids)

    pass_a = np.array([1.0 if rows_a[i]["joint_pass"] else 0.0 for i in ids])
    pass_b = np.array([1.0 if rows_b[i]["joint_pass"] else 0.0 for i in ids])
    d_pass = pass_a - pass_b

    l0_a = np.array([rows_a[i]["abs_L0_nm"] for i in ids])
    l0_b = np.array([rows_b[i]["abs_L0_nm"] for i in ids])
    r5_a = np.array([rows_a[i]["max_5roi_nm"] for i in ids])
    r5_b = np.array([rows_b[i]["max_5roi_nm"] for i in ids])
    tl_a = np.array([rows_a[i]["max_tilt_deg"] for i in ids])
    tl_b = np.array([rows_b[i]["max_tilt_deg"] for i in ids])

    # Contingency table
    both_pass = int(np.sum((pass_a == 1) & (pass_b == 1)))
    a_only = int(np.sum((pass_a == 1) & (pass_b == 0)))
    b_only = int(np.sum((pass_a == 0) & (pass_b == 1)))
    both_fail = int(np.sum((pass_a == 0) & (pass_b == 0)))
    p_mcnemar = _exact_mcnemar_p(a_only, b_only)

    # Group indices by stratum
    strata_groups: list[np.ndarray] = []
    for sname in sorted(set(strata_by_id[i] for i in ids)):
        grp = np.array([idx for idx, sid in enumerate(ids) if strata_by_id[sid] == sname], dtype=int)
        strata_groups.append(grp)

    rng = np.random.default_rng(seed)
    boot_dp = np.empty(n_boot, dtype=float)
    boot_dl0_med = np.empty(n_boot, dtype=float)
    boot_dr5_med = np.empty(n_boot, dtype=float)
    boot_dtl_med = np.empty(n_boot, dtype=float)
    boot_dr5_q95 = np.empty(n_boot, dtype=float)

    for b in range(n_boot):
        idx_b = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in strata_groups])
        boot_dp[b] = float(np.mean(d_pass[idx_b]))
        boot_dl0_med[b] = float(np.median(l0_a[idx_b] - l0_b[idx_b]))
        boot_dr5_med[b] = float(np.median(r5_a[idx_b] - r5_b[idx_b]))
        boot_dr5_q95[b] = float(np.quantile(r5_a[idx_b] - r5_b[idx_b], 0.95))
        boot_dtl_med[b] = float(np.median(tl_a[idx_b] - tl_b[idx_b]))

    def _ci(arr):
        return [float(np.quantile(arr, 0.025)), float(np.quantile(arr, 0.975))]

    return {
        "n_paired": n,
        "pass_a": int(np.sum(pass_a)),
        "pass_b": int(np.sum(pass_b)),
        "rate_a": float(np.mean(pass_a)),
        "rate_b": float(np.mean(pass_b)),
        "rate_diff_a_minus_b": float(np.mean(d_pass)),
        "rate_diff_boot_95ci": _ci(boot_dp),
        "contingency": {
            "both_pass": both_pass,
            "a_pass_b_fail": a_only,
            "a_fail_b_pass": b_only,
            "both_fail": both_fail,
        },
        "mcnemar_exact_p": p_mcnemar,
        "paired_delta_L0_nm_median": float(np.median(l0_a - l0_b)),
        "paired_delta_L0_nm_q95": float(np.quantile(l0_a - l0_b, 0.95)),
        "paired_delta_L0_nm_median_95ci": _ci(boot_dl0_med),
        "paired_delta_5roi_nm_median": float(np.median(r5_a - r5_b)),
        "paired_delta_5roi_nm_q95": float(np.quantile(r5_a - r5_b, 0.95)),
        "paired_delta_5roi_nm_median_95ci": _ci(boot_dr5_med),
        "paired_delta_5roi_nm_q95_95ci": _ci(boot_dr5_q95),
        "paired_delta_tilt_deg_median": float(np.median(tl_a - tl_b)),
        "paired_delta_tilt_deg_median_95ci": _ci(boot_dtl_med),
    }



def _case_inputs(key, invalid):
    if key not in invalid:
        return read_json(FIT_DIR / f"{key}.json"), read_json(OBS_DIR / f"{key}.json")
    missing = {
        "parameters": [float("nan")] * 8, "trf_accepted": False, "used_fallback": False,
        "raw_rms": float("nan"), "refinement_peak": None, "trf_status": None, "source": "",
    }
    return {"A01": missing, "P2p0": missing, "de_budget_exhausted_all": False,
            "search_attempts": 0, "elapsed_s": float("nan")}, {}


def _finite_json(obj):
    if isinstance(obj, dict):
        return {k: _finite_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_finite_json(v) for v in obj]
    if isinstance(obj, float) and not np.isfinite(obj):
        return None
    return obj


def _mathematical_fisher(spec, obs, p_true):
    response = TableCalibratedResponse(obs["wave_nm"], spec["route"], obs["cross_cal_e"],
                                      design_label=spec["design_key"], rf=True,
                                      accuracy=PRIMARY, inputs_dir=INPUTS_DIR)
    # Derivatives in the same scaled coordinates and with the same isotropic weights as A01.
    u = p_true / SCALE
    basis = np.eye(len(u)) * 1e-6
    jac = np.stack([(response.evaluate((u + h) * SCALE) - response.evaluate((u - h) * SCALE)) / 2e-6
                    for h in basis], axis=-1)
    return float(np.sum(np.abs(jac) ** 2 / np.hypot(obs["sigma_r"], A01_MODEL_FLOOR)[..., None] ** 2))


def audit_tracks(plan, truth, invalid):
    details, mismatches = {}, set()
    ref = read_json(INPUTS_DIR / "hardware_4b_spectrometer.json")["source_profiles"]["EQ99X_LDLS"]["sample_plane_irradiance_W_m2"]
    for key, spec in plan.items():
        if spec["track"] == "track1_irradiance_exposure" and key not in invalid:
            diag = read_json(OBS_DIR / f"{key}.json")
            rel = abs(diag["nominal_scaled_sample_irradiance_W_m2"] / ref - 1.0)
            if rel > 0.01 or diag["track_mismatch"]:
                mismatches.add(key)
        if spec["track"] != "track2_covariance" or spec["route"] != "5a":
            continue
        same = spec["design_key"] == "same8"
        sid = spec["specimen_id"]
        other = f"M3_T2_same8__4b_same8__{sid}" if same else f"M3_T2_Tier1__4b_K10__{sid}"
        if key in invalid or other in invalid:
            mismatches.update((key, other))
            details[key] = {"mode": "same8" if same else "cross", "status": "missing_or_corrupt", "reference": other}
            continue
        metrics = []
        p_true = np.asarray(truth[sid])
        for member in (other, key):
            with np.load(OBS_DIR / f"{member}.npz", allow_pickle=False) as data:
                obs = dict(data)
            private = VAULT_DIR / "realized_perturbations/stageb" / f"{member}.npz"
            with np.load(private, allow_pickle=False) as r:
                cov = r["covariance_real_imag"]
                pinv = np.linalg.pinv(design_matrix(obs["wave_nm"], obs["opd_nom_nm"]))[:, 1:3]
                variance = r["frame_variance_normalized_e2"]
                propagated = np.einsum("kam,ikm,kbm->ikab", pinv, variance, pinv) / obs["cross_cal_e"][..., None, None] ** 2
                assert np.allclose(propagated, cov, rtol=2e-14, atol=1e-24), member
                trace = np.trace(cov, axis1=-2, axis2=-1)
                assert np.array_equal(np.sqrt(trace / 2.0), obs["sigma_r"]), member
                inverse = float(np.trace(np.linalg.inv(cov), axis1=-2, axis2=-1).sum(axis=1).mean())
                metrics.append({"trace": trace, "inverse": inverse, "cal": obs["cross_cal_e"],
                                "fisher": _mathematical_fisher(plan[member], obs, p_true),
                                "irradiance": r["sample_irradiance_by_ROI_W_m2"].tolist()})
        a, b = metrics
        ratio = b["trace"] / a["trace"] if same else b["inverse"] / a["inverse"]
        relative = float(np.max(np.abs(ratio - 1.0)))
        diag_b = read_json(OBS_DIR / f"{key}.json")
        matched = relative <= (0.005 if same else 0.01) and not diag_b["track_mismatch"]
        assert abs(diag_b["track2_covariance_rel_diff"] - relative) < 1e-14
        if not matched:
            mismatches.update((key, other))
        details[key] = {
            "mode": "same8" if same else "cross", "status": "matched" if matched else "mismatch",
            "reference": other, "max_relative_difference": relative,
            "roi_channel_cov_trace_ratio": ratio.tolist() if same else None,
            "roi_total_cov_trace_4b": a["trace"].sum(axis=1).tolist(),
            "roi_total_cov_trace_5a": b["trace"].sum(axis=1).tolist(),
            "inverse_trace_mean_roi_4b": a["inverse"], "inverse_trace_mean_roi_5a": b["inverse"],
            "sample_irradiance_by_roi_W_m2_4b": a["irradiance"], "sample_irradiance_by_roi_W_m2_5a": b["irradiance"],
            "nominal_N_mod_ratio_5a_over_4b": (b["cal"].sum(axis=1) / a["cal"].sum(axis=1)).tolist(),
            "effective_weighted_fisher_trace_4b": a["fisher"], "effective_weighted_fisher_trace_5a": b["fisher"],
            "effective_weighted_fisher_trace_ratio_5a_over_4b": b["fisher"] / a["fisher"],
        }
    summary = {}
    for label in ("same8", "cross"):
        subset = [d for d in details.values() if d["mode"] == label]
        valid = [d for d in subset if d["status"] != "missing_or_corrupt"]
        summary[label] = {
            "scheduled": len(subset), "matched": sum(d["status"] == "matched" for d in subset),
            "max_relative_difference": max((d["max_relative_difference"] for d in valid), default=None),
        }
    atomic_json(VAULT_DIR / "track_matching_audit_stage_b.json", {"summary": summary, "cases": details})
    return mismatches, summary

def score_tier0() -> None:
    commit, obs_seal, fit_seal, plan, audit_info = _verify_all_seals_before_opening_truth("tier0")
    truth_map = read_json(VAULT_DIR / "tier0_specimens_n8.json")["specimens"]
    invalid = audit_info["invalid_scheduled_cases"]
    thresholds = read_json(PROTOCOL_PATH)["hard_gates_and_unified_denominator_rule"]["tier0_c3_acceptance"]

    rows = []
    buckets: dict[tuple, list[dict]] = {}
    for key, spec in plan.items():
        fdata, diag = _case_inputs(key, invalid)
        p_true = np.asarray(truth_map[spec["specimen_id"]], dtype=float)
        a01 = fdata["A01"]
        p_fit = np.asarray(a01["parameters"], dtype=float)
        sv = _score_vector(p_fit, p_true)
        q_diff = float(a01["refinement_peak"]) if a01["refinement_peak"] is not None else float("nan")
        trf_acc = bool(a01["trf_accepted"])
        t0_c2_strict = bool(
            trf_acc
            and sv["max_8param_nm"] < 0.001
            and sv["max_5roi_nm"] < 0.001
            and a01["raw_rms"] < 1e-8
            and q_diff < 1e-11
        )
        c3_geom = bool(
            trf_acc
            and sv["abs_L0_nm"] < thresholds["abs_L0_nm_strict_lt"]
            and sv["max_5roi_nm"] < thresholds["max_5ROI_nm_strict_lt"]
            and (not sv["fringe_jump"])
        )
        joint_no_bhit = c3_geom and not sv["film_bound_hit"]
        # Note whether specimen itself has a true film <= 0.20 nm from box (IDs 01 & 02 in A-v1/A-v2 set)
        true_min_margin = float(np.min(np.minimum(p_true[3:7] - LO[3:7], HI[3:7] - p_true[3:7])))
        rec = {
            "key": key,
            "execution_failure": key in invalid,
            "route": spec["route"],
            "design_key": spec["design_key"],
            "scenario": spec["scenario"],
            "specimen_id": spec["specimen_id"],
            "true_min_film_margin_nm": true_min_margin,
            "trf_accepted": trf_acc,
            "de_budget_exhausted_all": bool(fdata["de_budget_exhausted_all"]),
            "search_attempts": int(fdata["search_attempts"]),
            "raw_rms": float(a01["raw_rms"]),
            "quadrature_q_diff": q_diff,
            "simpson_ref_diff": float(diag.get("simpson_refinement_complex", 0.0)),
            "t0_c2_strict_closure": t0_c2_strict,
            "t0_c3_geometry_pass": c3_geom,
            "joint_zero_bound_hit_pass": joint_no_bhit,
            "elapsed_s": float(fdata["elapsed_s"]),
            **sv,
        }
        rows.append(rec)
        buckets.setdefault((spec["design_key"], spec["scenario"]), []).append(rec)

    summary = []
    for (dkey, scen), rs in buckets.items():
        interior = [r for r in rs if r["true_min_film_margin_nm"] > 0.25]
        summary.append(
            {
                "design_key": dkey,
                "scenario": scen,
                "n": len(rs),
                "t0_c2_strict_closure": sum(r["t0_c2_strict_closure"] for r in rs),
                "t0_c3_geometry_pass": sum(r["t0_c3_geometry_pass"] for r in rs),
                "joint_zero_bound_hit_pass_all": sum(r["joint_zero_bound_hit_pass"] for r in rs),
                "joint_zero_bound_hit_pass_interior": sum(r["joint_zero_bound_hit_pass"] for r in interior),
                "n_interior": len(interior),
                "film_bound_hits": sum(r["film_bound_hit"] for r in rs),
                "jumps": sum(r["fringe_jump"] for r in rs),
                "trf_accepted": sum(r["trf_accepted"] for r in rs),
                "de_exhausted": sum(r["de_budget_exhausted_all"] for r in rs),
                "max_abs_L0_nm": float(max(r["abs_L0_nm"] for r in rs)),
                "max_8param_nm": float(max(r["max_8param_nm"] for r in rs)),
                "max_5roi_nm": float(max(r["max_5roi_nm"] for r in rs)),
                "max_raw_rms": float(max(r["raw_rms"] for r in rs)),
                "max_q_diff": float(max(r["quadrature_q_diff"] for r in rs)),
                "mean_elapsed_s": float(np.mean([r["elapsed_s"] for r in rs])),
            }
        )

    write_csv(OUT / "scores_tier0_cases.csv", rows)
    hard_gate = all((r["t0_c2_strict_closure"] == 8 if r["scenario"] == "T0_C2_cal" else
                     r["t0_c3_geometry_pass"] == 8 and r["joint_zero_bound_hit_pass_interior"] == r["n_interior"] == 6)
                    for r in summary)
    atomic_json(OUT / "scores_tier0_summary.json", _finite_json(
        {"audit": audit_info, "summary": summary, "hard_gate_pass": hard_gate}))
    print(f"executed_count={len(rows)} skipped_count=0", flush=True)
    print("=== TIER-0 PRE-CHECK SUMMARY (405 nm/OD5 + CSV Table Kernel) ===", flush=True)
    for s in summary:
        print(
            f"  {s['design_key']:12s} {s['scenario']:11s}: C2={s['t0_c2_strict_closure']}/{s['n']}, "
            f"C3_geom={s['t0_c3_geometry_pass']}/{s['n']}, "
            f"joint_all={s['joint_zero_bound_hit_pass_all']}/{s['n']} "
            f"(interior={s['joint_zero_bound_hit_pass_interior']}/{s['n_interior']}), "
            f"max5ROI={s['max_5roi_nm']:.3e} nm, rms={s['max_raw_rms']:.2e}, "
            f"qdiff={s['max_q_diff']:.2e}, t={s['mean_elapsed_s']:.1f}s",
            flush=True,
        )


def score_stageb() -> None:
    commit, obs_seal, fit_seal, plan, audit_info = _verify_all_seals_before_opening_truth("stageb")
    _, _, _, _, disk_t0_audit = _verify_all_seals_before_opening_truth("tier0")
    audit_info["tier0_reverified_from_disk"] = disk_t0_audit
    vault = read_json(VAULT_DIR / "truth_specimens_n48.json")
    truth_map = vault["specimens"]
    strata_by_id = vault["strata_by_id"]
    invalid = audit_info["invalid_scheduled_cases"]
    mismatches, track_summary = audit_tracks(plan, truth_map, invalid)
    tier_settings = read_json(PROTOCOL_PATH)["perturbation_tiers_and_drift"]

    rows: list[dict] = []
    groups: dict[tuple, list[dict]] = {}

    for key, spec in plan.items():
        fdata, diag = _case_inputs(key, invalid)
        sid = spec["specimen_id"]
        p_true = np.asarray(truth_map[sid], dtype=float)

        for prot in spec["protocols"]:
            pblock = fdata[prot]
            p_fit = np.asarray(pblock["parameters"], dtype=float)
            sv = _score_vector(p_fit, p_true)
            trf_acc = bool(pblock["trf_accepted"])
            used_fb = bool(pblock["used_fallback"])
            sat_fail = bool(diag.get("saturation_failure", False))
            miss_ch = bool(diag.get("missing_channel", False))
            ill_cond = bool(diag.get("demod_ill_conditioned", False))
            trk_mis = key in mismatches or bool(diag.get("track_mismatch", False))
            psd_viol = bool(diag.get("psd_violation", False))
            trf_rej = not trf_acc

            crit_union = bool(
                key in invalid
                or sv["fringe_jump"]
                or sv["film_bound_hit"]
                or sat_fail
                or miss_ch
                or ill_cond
                or trk_mis
                or used_fb
                or trf_rej
                or psd_viol
            )
            geom_pass = bool(
                key not in invalid and trf_acc
                and (not sv["fringe_jump"])
                and (not sat_fail)
                and (not miss_ch)
                and (not ill_cond)
                and (not trk_mis)
                and (not used_fb)
                and (not psd_viol)
                and sv["abs_L0_nm"] < GATE_CENTER_GAP_NM
                and sv["max_tilt_deg"] < GATE_MAX_TILT_DEG
                and sv["max_5roi_nm"] <= GATE_MAX_5ROI_NM
            )
            joint_pass = bool(geom_pass and (not sv["film_bound_hit"]))
            # Verify outer-4 <= 2.5 nm equivalence with 5-ROI <= 2.5 nm when center < 1.0 nm
            if sv["abs_L0_nm"] < GATE_CENTER_GAP_NM:
                assert (sv["max_5roi_nm"] <= GATE_MAX_5ROI_NM) == (sv["max_outer4_roi_nm"] <= GATE_MAX_5ROI_NM)

            rec = {
                "key": key,
                "protocol": prot,
                "execution_failure": key in invalid,
                "trf_status": pblock["trf_status"], "winner_source": pblock["source"],
                "module": spec["module"],
                "route": spec["route"],
                "design_key": spec["design_key"],
                "track": spec["track"],
                "source_4b": spec.get("source_4b", ""),
                "frontend_5a": spec.get("frontend_5a", ""),
                "wl_drift_mode": spec.get("wl_drift_mode", tier_settings[spec["tier_name"]]["wl_drift_mode"]),
                "wl_drift_pm": float(spec.get("wl_drift_pm", tier_settings[spec["tier_name"]]["wl_drift_pm"])),
                "speckle_pct": float(spec.get("speckle_pct", tier_settings[spec["tier_name"]]["speckle_pct"])),
                "specimen_id": sid,
                "stratum": strata_by_id[sid],
                "trf_accepted": trf_acc,
                "de_budget_exhausted_all": bool(fdata["de_budget_exhausted_all"]),
                "search_attempts": int(fdata["search_attempts"]),
                "solver_fallback": used_fb,
                "trf_rejected": trf_rej,
                "saturation_failure": sat_fail,
                "missing_channel": miss_ch,
                "demod_ill_conditioned": ill_cond,
                "track_mismatch": trk_mis,
                "psd_violation": psd_viol,
                "critical_failure_union": crit_union,
                "geom_pass": geom_pass,
                "joint_pass": joint_pass,
                "raw_rms": float(pblock["raw_rms"]),
                "refinement_peak": fdata["A01"]["refinement_peak"] if prot == "A01" else None,
                "sample_irradiance_W_m2": float(diag.get("sample_irradiance_W_m2", float("nan"))),
                "total_mod_electrons_roi": float(diag.get("total_mod_electrons_per_roi_mean", float("nan"))),
                "read_noise_var_fraction": float(diag.get("read_noise_var_fraction", float("nan"))),
                "peak_full_well_utilization": float(diag.get("peak_full_well_utilization", float("nan"))),
                "median_sigma_r": float(diag.get("median_sigma_r", float("nan"))),
                "elapsed_s": float(fdata["elapsed_s"]),
                **sv,
            }
            rows.append(rec)
            gkey = (
                rec["module"],
                rec["protocol"],
                rec["design_key"],
                rec["route"],
                rec["source_4b"],
                rec["frontend_5a"],
                rec["wl_drift_mode"],
                rec["wl_drift_pm"],
                rec["speckle_pct"],
            )
            groups.setdefault(gkey, []).append(rec)

    summary_rows = []
    for gkey, rs in groups.items():
        n = len(rs)
        k_joint = sum(r["joint_pass"] for r in rs)
        k_geom = sum(r["geom_pass"] for r in rs)
        k_crit = sum(r["critical_failure_union"] for r in rs)
        w_joint = wilson_ci_95(k_joint, n)
        w_crit = wilson_ci_95(k_crit, n)
        q_list = [r["refinement_peak"] for r in rs if r["refinement_peak"] is not None]
        srec = {
            "module": gkey[0],
            "protocol": gkey[1],
            "design_key": gkey[2],
            "route": gkey[3],
            "source_4b": gkey[4],
            "frontend_5a": gkey[5],
            "wl_drift_mode": gkey[6],
            "wl_drift_pm": gkey[7],
            "speckle_pct": gkey[8],
            "n_scheduled": n,
            "joint_pass_count": k_joint,
            "joint_pass_rate": k_joint / n,
            "joint_wilson95_low": w_joint[0],
            "joint_wilson95_high": w_joint[1],
            "geom_pass_count": k_geom,
            "geom_pass_rate": k_geom / n,
            "critical_failure_count": k_crit,
            "critical_failure_rate": k_crit / n,
            "critical_wilson95_high": w_crit[1],
            "fail_execution": sum(r["execution_failure"] for r in rs),
            "fail_fringe_jump": sum(r["fringe_jump"] for r in rs),
            "fail_film_bound_hit": sum(r["film_bound_hit"] for r in rs),
            "fail_saturation": sum(r["saturation_failure"] for r in rs),
            "fail_missing_channel": sum(r["missing_channel"] for r in rs),
            "fail_demod_ill_cond": sum(r["demod_ill_conditioned"] for r in rs),
            "fail_track_mismatch": sum(r["track_mismatch"] for r in rs),
            "fail_solver_fallback": sum(r["solver_fallback"] for r in rs),
            "fail_trf_rejected": sum(r["trf_rejected"] for r in rs),
            "fail_psd_violation": sum(r["psd_violation"] for r in rs),
            "de_budget_exhausted_count": sum(r["de_budget_exhausted_all"] for r in rs),
            "trf_accepted_count": sum(r["trf_accepted"] for r in rs),
            "L0_abs_median_nm": float(np.median([r["abs_L0_nm"] for r in rs])),
            "L0_abs_q95_nm": float(np.quantile([r["abs_L0_nm"] for r in rs], 0.95)),
            "tilt_max_median_deg": float(np.median([r["max_tilt_deg"] for r in rs])),
            "tilt_max_q95_deg": float(np.quantile([r["max_tilt_deg"] for r in rs], 0.95)),
            "roi5_max_median_nm": float(np.median([r["max_5roi_nm"] for r in rs])),
            "roi5_max_q95_nm": float(np.quantile([r["max_5roi_nm"] for r in rs], 0.95)),
            "outer4_max_median_nm": float(np.median([r["max_outer4_roi_nm"] for r in rs])),
            "outer4_max_q95_nm": float(np.quantile([r["max_outer4_roi_nm"] for r in rs], 0.95)),
            "film_max_median_nm": float(np.median([r["max_film_abs_nm"] for r in rs])),
            "film_max_q95_nm": float(np.quantile([r["max_film_abs_nm"] for r in rs], 0.95)),
            "PMMA_abs_median_nm": float(np.median([abs(r["delta_PMMA_nm"]) for r in rs])),
            "PSS_abs_median_nm": float(np.median([abs(r["delta_PSS_nm"]) for r in rs])),
            "SOC_abs_median_nm": float(np.median([abs(r["delta_SOC_nm"]) for r in rs])),
            "TiO2_abs_median_nm": float(np.median([abs(r["delta_TiO2_nm"]) for r in rs])),
            "dz_arm_abs_median_nm": float(np.median([r["abs_dz_arm_nm"] for r in rs])),
            "dz_arm_abs_q95_nm": float(np.quantile([r["abs_dz_arm_nm"] for r in rs], 0.95)),
            "sample_irradiance_W_m2": float(np.mean([r["sample_irradiance_W_m2"] for r in rs])),
            "total_mod_electrons_roi_mean": float(np.mean([r["total_mod_electrons_roi"] for r in rs])),
            "read_noise_var_fraction_mean": float(np.mean([r["read_noise_var_fraction"] for r in rs])),
            "peak_fwc_util_max": float(np.max([r["peak_full_well_utilization"] for r in rs])),
            "median_sigma_r_mean": float(np.mean([r["median_sigma_r"] for r in rs])),
            "max_refinement_peak_audited": float(max(q_list)) if q_list else None,
        }
        summary_rows.append(srec)

    # Helper to index rows by specimen_id for a filter
    def _by_id(**flt) -> dict[str, dict]:
        out = {}
        for r in rows:
            if all(r[k] == v for k, v in flt.items()):
                out[r["specimen_id"]] = r
        return out

    # Paired inference: Primary Confirmatory Family (Holm-Bonferroni FWER alpha=0.05)
    conf_1 = _stratified_paired_bootstrap(
        _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="4b_K10"),
        _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="5a_K8_margin"),
        strata_by_id,
        seed=2026122299,
    )
    conf_2 = _stratified_paired_bootstrap(
        _by_id(module="M2_Track1_Tier2", protocol="A01", design_key="4b_K10"),
        _by_id(module="M2_Track1_Tier2", protocol="A01", design_key="5a_K8_margin"),
        strata_by_id,
        seed=2026122300,
    )
    # Holm-Bonferroni step-down over m=2 primary endpoints
    prim_items = [
        ("M1_Track1_Tier1_A01_4b_vs_5a", conf_1),
        ("M2_Track1_Tier2_A01_4b_vs_5a", conf_2),
    ]
    order = sorted(range(len(prim_items)), key=lambda i: prim_items[i][1]["mcnemar_exact_p"])
    adj_p = [0.0] * len(prim_items)
    running_max = 0.0
    for rank, idx in enumerate(order):
        raw_p = prim_items[idx][1]["mcnemar_exact_p"]
        val = min(1.0, (len(prim_items) - rank) * raw_p)
        running_max = max(running_max, val)
        adj_p[idx] = running_max
    primary_confirmatory = {}
    for (name, res), ap in zip(prim_items, adj_p):
        primary_confirmatory[name] = {
            **res,
            "holm_bonferroni_p_adj": ap,
            "significant_fwer_0p05": bool(ap < 0.05),
            "role": "primary_confirmatory",
        }

    # Secondary / Exploratory paired comparisons (unadjusted CIs, explicitly labeled exploratory)
    exploratory = {
        "M1_Track1_Tier1_P2p0_4b_vs_5a": _stratified_paired_bootstrap(
            _by_id(module="M1_Track1_Tier1", protocol="P2p0", design_key="4b_K10"),
            _by_id(module="M1_Track1_Tier1", protocol="P2p0", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122301,
        ),
        "M2_Track1_Tier2_P2p0_4b_vs_5a": _stratified_paired_bootstrap(
            _by_id(module="M2_Track1_Tier2", protocol="P2p0", design_key="4b_K10"),
            _by_id(module="M2_Track1_Tier2", protocol="P2p0", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122302,
        ),
        "M3_Track2_Tier1_A01_4b_vs_5a": _stratified_paired_bootstrap(
            _by_id(module="M3_Track2_Tier1", protocol="A01", design_key="4b_K10"),
            _by_id(module="M3_Track2_Tier1", protocol="A01", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122303,
        ),
        "M3_Track2_Tier1_P2p0_4b_vs_5a": _stratified_paired_bootstrap(
            _by_id(module="M3_Track2_Tier1", protocol="P2p0", design_key="4b_K10"),
            _by_id(module="M3_Track2_Tier1", protocol="P2p0", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122304,
        ),
        "M3_Track2_same8_A01_4b_vs_5a": _stratified_paired_bootstrap(
            _by_id(module="M3_Track2_same8_control", protocol="A01", route="4b"),
            _by_id(module="M3_Track2_same8_control", protocol="A01", route="5a"),
            strata_by_id,
            seed=2026122305,
        ),
        "M6_4b_Xenon75W_vs_EQ99X_A01": _stratified_paired_bootstrap(
            _by_id(module="M6_4b_Source_Comparison", protocol="A01", source_4b="Xenon_Arc_75W"),
            _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="4b_K10"),
            strata_by_id,
            seed=2026122306,
        ),
        "M6_4b_HalogenQTH_vs_EQ99X_A01": _stratified_paired_bootstrap(
            _by_id(module="M6_4b_Source_Comparison", protocol="A01", source_4b="Halogen_QTH_3200K"),
            _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="4b_K10"),
            strata_by_id,
            seed=2026122307,
        ),
        "M1_4b_P2p0_vs_A01": _stratified_paired_bootstrap(
            _by_id(module="M1_Track1_Tier1", protocol="P2p0", design_key="4b_K10"),
            _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="4b_K10"),
            strata_by_id,
            seed=2026122308,
        ),
        "M1_5a_P2p0_vs_A01": _stratified_paired_bootstrap(
            _by_id(module="M1_Track1_Tier1", protocol="P2p0", design_key="5a_K8_margin"),
            _by_id(module="M1_Track1_Tier1", protocol="A01", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122309,
        ),
        "M2_4b_P2p0_vs_A01": _stratified_paired_bootstrap(
            _by_id(module="M2_Track1_Tier2", protocol="P2p0", design_key="4b_K10"),
            _by_id(module="M2_Track1_Tier2", protocol="A01", design_key="4b_K10"),
            strata_by_id,
            seed=2026122310,
        ),
        "M2_5a_P2p0_vs_A01": _stratified_paired_bootstrap(
            _by_id(module="M2_Track1_Tier2", protocol="P2p0", design_key="5a_K8_margin"),
            _by_id(module="M2_Track1_Tier2", protocol="A01", design_key="5a_K8_margin"),
            strata_by_id,
            seed=2026122311,
        ),
    }
    for fe in ("F1", "F3", "F4"):
        for sp in (0.0, 1.0, 3.0):
            exploratory[f"M5_5a_{fe}_vs_FS_sp{int(sp)}pct"] = _stratified_paired_bootstrap(
                _by_id(module="M5_5a_Fiber_Speckle", frontend_5a=fe, speckle_pct=sp),
                _by_id(module="M5_5a_Fiber_Speckle", frontend_5a="FS", speckle_pct=sp),
                strata_by_id,
                seed=2026122320 + int(sp) * 10 + ("F1", "F3", "F4").index(fe),
            )
    for v in exploratory.values():
        v["role"] = "exploratory_unadjusted"

    write_csv(OUT / "scores_stage_b_cases.csv", rows)
    write_csv(OUT / "scores_stage_b_summary.csv", summary_rows)
    atomic_json(OUT / "scores_stage_b_summary.json", _finite_json({"summary": summary_rows, "track_covariance": track_summary}))
    atomic_json(
        OUT / "paired_inference_stage_b.json",
        {
            "primary_confirmatory_fwer_0p05": _finite_json(primary_confirmatory),
            "exploratory_paired": _finite_json(exploratory),
        },
    )
    atomic_json(
        OUT / "role_isolation_and_tamper.json",
        {
            **audit_info,
            "scope_disclaimer": (
                "Python process audit hook and SHA-256 cryptographic commitment chain over independent "
                "4-process execution; OS account and administrator privileges are shared on the local host."
            ),
        },
    )
    print(f"executed_count={len(plan)} skipped_count=0", flush=True)
    print(f"Scored {len(rows)} Stage B case-protocol rows across {len(summary_rows)} cells.", flush=True)
    print("=== PRIMARY CONFIRMATORY FAMILY (Holm-Bonferroni FWER alpha=0.05) ===", flush=True)
    for k, v in primary_confirmatory.items():
        print(
            f"  {k}: 4b={v['pass_a']}/{v['n_paired']} ({v['rate_a']*100:.1f}%) vs "
            f"5a={v['pass_b']}/{v['n_paired']} ({v['rate_b']*100:.1f}%), "
            f"diff={v['rate_diff_a_minus_b']*100:+.1f}% CI={[round(x*100,1) for x in v['rate_diff_boot_95ci']]}, "
            f"p_mcnemar={v['mcnemar_exact_p']:.4f}, p_holm={v['holm_bonferroni_p_adj']:.4f}",
            flush=True,
        )


def run() -> None:
    args = sys.argv[1:]
    batch = args[args.index("--batch") + 1] if "--batch" in args else "tier0"
    if batch == "tier0":
        score_tier0()
    elif batch == "stageb":
        score_stageb()
    else:
        raise ValueError(f"Unknown batch: {batch}")


if __name__ == "__main__":
    run()
