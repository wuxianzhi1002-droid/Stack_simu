"""Score sealed solutions, re-score frozen rows, and audit physical visibility."""
from __future__ import annotations

import csv
import io

from audit_freeze import OUT, RESULTS, VERSIONS, digest, read, write
from design import (
    CONTROLS, NEW, PARAM_COLS_8P, UNIT_TO_REPORT_8P, BOUNDARY_TOL_NM, LOWER_8P,
    UPPER_8P, ComplexCavityModel8P, load_context,
)
from run_cases import paths

import numpy as np

from common_baseline_v4 import (
    atomic_bytes, c79_group_index, c79_refractive_index, rf_slab_effective_reflection, wilson_ci_95,
)
from lineshape_and_forward_v3 import lineshape_quadrature_grid

NAMES = ("L0_nm", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dZ_arm_nm")
FILMS = ("HSQ", "PSS", "SOC", "TiO2")
PASSES = (
    "fringe_skip", "bound_any", *("bound_" + f for f in FILMS), "converged",
    "any_adc_saturation", "geometry", "films_lt_0p5", "films_lt_1p0", "films_lt_1p5",
    "films_lt_2p0", "films_lt1_and_L0", "films_lt1_and_geometry",
)
DISTRIBUTIONS = ("L0_nm", "max_tilt_deg", *NAMES[3:7], "max_film_nm", "dZ_arm_nm")


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"Empty table: {path}")
    cols = list(dict.fromkeys(k for row in rows for k in row))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=cols)
    writer.writeheader()
    writer.writerows(rows)
    atomic_bytes(path, stream.getvalue().encode("utf-8"))


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def annotate(row, estimate, signed):
    for k, n in enumerate(NAMES):
        row[f"est_{n}"] = float(estimate[k] * UNIT_TO_REPORT_8P[k])
        row[f"signed_{n}"] = float(signed[k])
        row[f"abs_{n}"] = float(abs(signed[k]))
    row["abs_max_tilt_deg"] = float(np.max(np.abs(signed[1:3])))
    row["abs_max_film_nm"] = float(np.max(np.abs(signed[3:7])))
    bound = (np.abs(estimate[3:7] - LOWER_8P[3:7]) <= BOUNDARY_TOL_NM)
    bound |= np.abs(estimate[3:7] - UPPER_8P[3:7]) <= BOUNDARY_TOL_NM
    for name, hit in zip(FILMS, bound):
        row[f"bound_{name}"] = bool(hit)
    row["bound_any"] = bool(bound.any())
    row["fringe_skip"] = bool(abs(signed[0]) > 100.0)
    row["geometry"] = bool(abs(signed[0]) < 1.0 and row["abs_max_tilt_deg"] < 0.002)
    for lim in (0.5, 1.0, 1.5, 2.0):
        row[f"films_lt_{str(lim).replace('.', 'p')}"] = bool(row["abs_max_film_nm"] < lim)
    row["films_lt1_and_L0"] = bool(row["films_lt_1p0"] and abs(signed[0]) < 1.0)
    row["films_lt1_and_geometry"] = bool(row["films_lt_1p0"] and row["geometry"])
    row["any_adc_saturation"] = row["adc_saturation_count"] > 0
    return row


def read_new():
    tasks = read(OUT / "case_plan.json")
    seal = read(OUT / "observation_seal.json")
    if digest(OUT / "score_truth.json") != seal["truth_sha256"]:
        raise RuntimeError("Truth digest differs from pre-solve seal")
    truth = read(OUT / "score_truth.json")
    results = []
    for key, task in tasks.items():
        obs_path, fit_path = paths(key)
        if digest(obs_path) != seal["observations"][key]:
            raise RuntimeError(f"Observation digest mismatch for {key}")
        result = read(fit_path)
        if result["observation_sha256"] != seal["observations"][key]:
            raise RuntimeError(f"Solution for a different observation: {key}")
        fit = result["fit"]
        estimate_truth = np.asarray(truth[key]["theta"])
        w = task["wave_nm"]
        with np.load(obs_path, allow_pickle=False) as obs:
            counts = int(obs["saturation_count"])
            closure = float(obs["algebraic_demod_max_abs_error"]) if "algebraic_demod_max_abs_error" in obs else None
            sigma_tia = float(obs["sigma_tia_e"])
            r_f = float(obs["rf_ohm"])
        for branch, regime in task["variants"].items():
            estimate = np.asarray(fit[f"theta_{branch}"])
            row = {
                "stage": task["stage"], "source": task["source"], "config": task["config"], "regime": regime,
                "case_id": task["case_id"], "seed": task["seed"], "observation_id": key, "branch": branch,
                "adc_saturation_count": counts, "rf_ohm": r_f, "sigma_tia_e": sigma_tia,
                "converged": fit[f"{branch}_success"], "status": fit[f"{branch}_status"],
                "used_fallback": fit[f"{branch}_used_fallback"], "seconds": fit["seconds"],
                "objective_reported": fit[f"{branch}_residual"], "delta_T_K": truth[key]["delta_T_K"],
                "algebraic_demod_max_abs_error": closure,
                "linewidth_fwhm_nm": task["settings"].get("linewidth_fwhm_nm", 0.05),
                "wavelengths_nm": ";".join(f"{wl:g}" for wl in w),
            }
            row.update({f"true_{n}": v for n, v in zip(NAMES, estimate_truth * UNIT_TO_REPORT_8P)})
            results.append(annotate(row, estimate, (estimate - estimate_truth) * UNIT_TO_REPORT_8P))
    return results


def frozen_refs(nominal, mid):
    rows = []
    v4_out = RESULTS / VERSIONS[3]
    v4_table = v4_out / "m1_blind_all_cases.csv"
    v4_seal = read(v4_out / "blind_truth_sealed_hashes.json")
    if digest(v4_out / "blind_observations.npz") != v4_seal["blind_observations_npz_sha256"]:
        raise RuntimeError("Frozen v4 observation seal failed")
    with np.load(v4_out / "blind_observations.npz", allow_pickle=False) as npz:
        sat_by_case = {
            (int(i), str(c)): int(sat) for i, c, sat in zip(npz["case_id"], npz["config"], npz["saturation_count"])
        }
    truth_by_case = {r["case_id"]: r for r in mid}
    for prev in read_csv(v4_table):
        if prev["regime_band"] != "mid_100um" or prev["regime"] not in ("A00", "A01", "A11"):
            continue
        i = int(prev["case_id"])
        cfg = prev["config"]
        pref_names = ("gap_um", "beta_x_deg", "beta_y_deg", "HSQ_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_um")
        theta = np.array([float(prev["true_" + k]) for k in pref_names])
        pinned = truth_by_case[i]
        np.testing.assert_allclose(theta, pinned["theta_true"], rtol=0, atol=2e-14)
        assert float(prev["delta_T_K"]) == pinned["delta_T_K"]
        assert int(prev["saturation_count"]) == sat_by_case[i, cfg]
        estimate = np.array([float(prev["est_" + k]) for k in pref_names])
        row = {
            "stage": "M4", "source": "frozen_v4_row_rescore", "config": cfg, "regime": prev["regime"],
            "case_id": i, "seed": 1000 + i, "adc_saturation_count": sat_by_case[i, cfg],
            "converged": prev["solver_success"] == "True", "status": int(prev["solver_status"]),
            "used_fallback": prev["solver_used_fallback"] == "True", "delta_T_K": pinned["delta_T_K"],
        }
        row.update({f"true_{n}": v for n, v in zip(NAMES, theta * UNIT_TO_REPORT_8P)})
        rows.append(annotate(row, estimate, (estimate - theta) * UNIT_TO_REPORT_8P))

    v3_map = {
        "C3_free_closedPZT": "C3_S4_free_closedPZT",
        "C3_floor001_closedPZT": "C3_floor001_closedPZT",
        "C4_prior_closedPZT": "C4_S4_prior_closedPZT",
    }
    for prev in read_csv(RESULTS / VERSIONS[2] / "m1_h1_mc_cases.csv"):
        if prev["workpoint"] != "eta0p30_T20s" or prev["regime"] not in v3_map or prev["config"] not in CONTROLS:
            continue
        theta = np.r_[nominal, float(prev["dz_arm_true_um"])]
        signed = np.array([float(prev[f"signed_{k}"]) for k in PARAM_COLS_8P])
        estimate = theta + signed / UNIT_TO_REPORT_8P
        row = {
            "stage": "M3", "source": "frozen_v3_row_rescore", "config": prev["config"],
            "regime": v3_map[prev["regime"]], "case_id": int(prev["seed"]), "seed": int(prev["seed"]),
            "adc_saturation_count": int(prev["saturation_count"]), "converged": prev["solver_success"] == "True",
            "status": int(prev["solver_status"]), "used_fallback": prev["solver_used_fallback"] == "True",
            "delta_T_K": float(prev["delta_T_K"]),
        }
        row.update({f"true_{n}": v for n, v in zip(NAMES, theta * UNIT_TO_REPORT_8P)})
        rows.append(annotate(row, estimate, signed))
    if sum(r["stage"] == "M4" for r in rows) != 60:
        raise RuntimeError("Incomplete frozen M4 re-score")
    return rows


def summarize(rows):
    groups = {}
    for row in rows:
        key = (row["stage"], row["source"], row["config"], row["regime"])
        groups.setdefault(key, []).append(row)
    summary = []
    for (stage, source, config, regime), items in groups.items():
        n = len(items)
        expected = 20 if stage == "M3" else 10 if stage == "M4" else 5 if regime.startswith("C0") else 1
        if n != expected or len(set(r["case_id"] for r in items)) != n:
            raise RuntimeError(f"Unexpected sample set {(stage, source, config, regime)} n={n}")
        if stage == "M3":
            assert sorted(r["case_id"] for r in items) == list(range(20))
        if stage == "M4":
            assert sorted(r["case_id"] for r in items) == list(range(10,20))
        out = {
            "stage": stage, "source": source, "config": config, "regime": regime, "n": n,
            "adc_saturation_count": sum(r["adc_saturation_count"] for r in items),
        }
        for flag in PASSES:
            k = sum(r[flag] for r in items)
            l, u = wilson_ci_95(k, n)
            out.update({f"{flag}_k": k, f"{flag}_rate": k / n, f"{flag}_wilson_lo": l, f"{flag}_wilson_hi": u})
        for name in DISTRIBUTIONS:
            vals = np.array([r[f"abs_{name}"] for r in items], dtype=float)
            if not np.all(np.isfinite(vals)):
                raise ValueError(f"Nonfinite {name} in {(stage, source, config, regime)}")
            med, q95 = np.quantile(vals, (0.5, 0.95), method="linear")
            out.update({f"{name}_median": float(med), f"{name}_Q95": float(q95)})
        summary.append(out)
    return summary


def visibility():
    bundle, _ = load_context()
    geom = bundle["geometry"]
    case_plan = read(OUT / "case_plan.json")
    truth = read(OUT / "score_truth.json")
    v = []
    wave = np.arange(400.0, 601.0)
    # Both designs have the same paired physical cases. Evaluate the entire candidate domain.
    base = [
        (key, task) for key, task in case_plan.items()
        if task["config"] == NEW[0] and task["mode"].startswith("C0")
    ]
    for key, task in base:
        theta = np.asarray(truth[key]["theta"])
        delta_t = truth[key]["delta_T_K"]
        for wl in wave:
            dl = task["settings"]["linewidth_fwhm_nm"]
            ng = c79_group_index(np.array([wl]))[0]
            for refine in (1, 2):
                lam, wt = lineshape_quadrature_grid(
                    wl, dl, lineshape="Gaussian", max_opd_nm=2 * ng * 3e6, grid_refine=refine,
                )
                model = ComplexCavityModel8P(lam, geom)
                rc = model.evaluate_complex(theta[:7], linewidth_fwhm_nm=0.0)
                rrf = rf_slab_effective_reflection(lam, rc, delta_T_K=delta_t, r_top_mode="diel_ar_0p5pct")
                ref = np.exp(-1j * 4.0 * np.pi * theta[7] * 1e3 / lam)
                leak_rc = np.trapz((rrf / 0.995 - rc) * ref * wt, lam, axis=1)
                n_rf = c79_refractive_index(lam) + 1.0e-5 * delta_t
                phi_rf = 4.0 * np.pi * n_rf * 3e6 * (1.0 + 0.55e-6 * delta_t) / lam
                gamma_rf = np.abs(np.trapz(np.exp(1j * phi_rf) * wt, lam))
                local = 1e3 * theta[0] + np.asarray(geom["centers_nm"]) @ np.tan(np.deg2rad(theta[1:3]))
                phase_cav = local[:, None] * model.q - 4.0 * np.pi * theta[7] * 1e3 / lam
                gamma_cav = np.abs(np.trapz(np.exp(1j * phase_cav) * wt, lam, axis=1))
                v.append({
                    "case_id": task["case_id"], "delta_T_K": delta_t, "dZ_arm_um": float(theta[7]),
                    "wavelength_nm": float(wl), "fwhm_nm": dl, "grid_refine": refine,
                    "rf_visibility": float(gamma_rf), "cavity_visibility_min_roi": float(gamma_cav.min()),
                    "cavity_visibility_max_roi": float(gamma_cav.max()),
                    "rf_minus_clean_max_abs_complex": float(np.abs(leak_rc).max()),
                })
    write_csv(OUT / "m2_visibility_201nm.csv", v)


def main():
    bundle, _ = load_context()
    new = read_new()
    refs = frozen_refs(bundle["theta_opt"], read(OUT / "frozen_mid_truth.json")["cases"])
    all_cases = new + refs
    summary = summarize(all_cases)
    write_csv(OUT / "all_case_scores.csv", all_cases)
    write_csv(OUT / "all_group_statistics.csv", summary)
    write(OUT / "all_group_statistics.json", summary)
    failures = [
        r for r in all_cases if r["fringe_skip"] or not r["converged"]
        or r["bound_any"] or r["any_adc_saturation"] or not r["films_lt1_and_geometry"]
    ]
    write_csv(OUT / "failure_cases.csv", failures)
    print(f"Scored {len(new)} fresh branch results and {len(refs)} frozen rows across {len(summary)} groups.")


if __name__ == "__main__":
    main()

