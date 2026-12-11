"""Seal and score Stage 2 checkpoints without running any fits."""
import argparse
from collections import defaultdict
from pathlib import Path
import csv
import hashlib
import io
import json
import platform
import sys

sys.dont_write_bytecode = True

import numpy as np
import scipy

from stage2_noise_generator import CODE, OUT, cases
from stage2_runner import atomic_bytes, atomic_json, fingerprint, signature_of, read_json
from stage2_blind_solver import ACCEPTANCE
from instrument_calibration import CALIBRATION
from verify_inputs import input_inventory, check_equal
from fit_seven_v1 import LOWER, UPPER
from physics_chain import FIT_DE03_JSON, SCORE_DE03_JSON

PARAMETERS = (
    "d_gap_nm", "d_beta_x_deg", "d_beta_y_deg",
    "d_HSQ_nm", "d_PSS_nm", "d_SOC_nm", "d_TiO2_nm",
)
UNIT_SCALE = np.array([1000., 1., 1., 1., 1., 1., 1.])
BATCHES = ("mc1", "mc2", "mc3", "mc4")
FIGURES = dict(
    mc1="mc1_top6_errors.png",
    mc2="mc2_combined_power_tiers.png",
    mc3="mc3_reference_strategy.png",
    mc4="mc4_zpd_estimators.png",
)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def read_sealed(path, expected):
    content = path.read_bytes()
    if sha256(content) != expected:
        raise ValueError(f"Checkpoint changed after sealing: {path}")
    return json.loads(content)


def parameter_vector(values):
    theta = np.asarray(values, dtype=float)
    if theta.shape != (len(PARAMETERS),) or not np.isfinite(theta).all():
        raise ValueError("Expected seven finite parameter values")
    return theta


def score_record(record, references):
    for fit in record["fits"]:
        for solver, result_key in (("ols", "native"), ("wls", "wls")):
            result = fit[result_key]
            if result is None:
                continue
            theta = parameter_vector(fit[f"theta_{solver}"])
            on_bound = (
                (np.abs(theta[3:] - LOWER[3:]) <= .05)
                | (np.abs(theta[3:] - UPPER[3:]) <= .05)
            )
            diagnostics = fit["diagnostics"]
            statistical = diagnostics[solver]
            reasons = []
            if not result["success"]:
                reasons.append("nonconvergence")
            if on_bound.any():
                reasons.append("film_near_boundary")
            if diagnostics["seven_solver_disagreement_scaled_max"] > 1:
                reasons.append("seven_parameter_disagreement")
            if diagnostics["competitive_fringe_candidates"]:
                reasons.append("competing_fringe")
            for reference, baseline in references.items():
                error = (theta - baseline) * UNIT_SCALE
                yield dict(
                    **record["case"], estimator=fit["estimator_mode"], solver=solver,
                    reference=reference, solver_status=result["status"],
                    solver_nonconv=not result.get("success", result["status"] > 0),
                    boundary_hit=bool(on_bound.any()), fringe_skip=bool(abs(error[0]) > 100.),
                    film_bound_HSQ=bool(on_bound[0]), film_bound_PSS=bool(on_bound[1]),
                    film_bound_SOC=bool(on_bound[2]), film_bound_TiO2=bool(on_bound[3]),
                    joint_accuracy_pass=bool(np.all(np.abs(error) <= ACCEPTANCE)),
                    blind_quality_pass=not reasons,
                    joint_accept=not reasons and bool(np.all(np.abs(error) <= ACCEPTANCE)),
                    blind_reasons=",".join(reasons),
                    common_block_rms=statistical["median_block_rms"],
                    residual_lag_1=statistical["lag_1_correlation"],
                    weight_residual_correlation=statistical["weight_vs_squared_residual_correlation"],
                    solver_gap_delta_nm=diagnostics["solver_gap_delta_nm"],
                    common_block_selected=diagnostics["preferred_on_common_block_score"] == solver,
                    **dict(zip(PARAMETERS, error.tolist())),
                )


def error_statistics(values):
    return dict(
        median=float(np.median(values)),
        q68=float(np.quantile(values, .68)),
        q95=float(np.quantile(values, .95)),
        rmse=float(np.sqrt(np.mean(values**2))),
    )


def wilson95(successes):
    n = len(successes)
    p = np.mean(successes)
    z = 1.959963984540054
    center = (p + z*z/(2*n)) / (1+z*z/n)
    half = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return [float(max(0., center-half)), float(min(1., center+half))]


def quantile_ci(values, rng):
    bootstrap = rng.choice(values, (2000, len(values)), replace=True)
    return [float(v) for v in np.quantile(np.quantile(bootstrap, .95, axis=1), [.025, .975])]


def zpd_switching(groups):
    results = {}
    for solver in ("ols", "wls"):
        candidate = [g for g in groups if g["batch"] == "mc4" and g["solver"] == solver
                     and g["reference"] == "theta_opt"]
        chosen = []
        for size in (.5, 2., 5., 10., 30.):
            options = []
            for mode in ("real_proj", "mag_ratio", "phase_corr_cal"):
                paired = [a for a in candidate if abs(a["zpd"]) == size and a["estimator"] == mode]
                if len(paired) == 2 and min(a["confidence_95"]["joint_accept"][0] for a in paired) >= .8:
                    options.append((max(a["errors"]["d_gap_nm"]["absolute"]["q95"] for a in paired), mode))
            chosen.append({"abs_zpd_nm": size, "eligible_estimator": min(options)[1] if options else None})
        results[solver] = chosen
    return results


def group_scores(rows):
    fields = ("batch", "point", "tier", "factor", "strategy", "zpd", "c4",
              "estimator", "solver", "reference")
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[field] for field in fields)].append(row)
    flags = ("boundary_hit", "fringe_skip", "solver_nonconv", "film_bound_PSS",
             "joint_accuracy_pass", "blind_quality_pass", "joint_accept", "common_block_selected")
    rng = np.random.default_rng(20261208)
    return [
        dict(
            zip(fields, key), count=len(group),
            **{f"{flag}_rate": float(np.mean([row[flag] for row in group]))
               for flag in flags},
            confidence_95=({**{flag: wilson95([row[flag] for row in group]) for flag in
                                ("boundary_hit", "fringe_skip", "joint_accept")},
                            "gap_abs_q95_bootstrap_nm": quantile_ci(
                                abs(np.asarray([row["d_gap_nm"] for row in group])), rng)}
                           if len(group) >= 10 else None),
            median_residual_lag_1=float(np.median([r["residual_lag_1"] for r in group])),
            median_weight_residual_correlation=float(np.median([r["weight_residual_correlation"] for r in group])),
            median_ols_wls_gap_disagreement_nm=float(np.median([r["solver_gap_delta_nm"] for r in group])),
            errors={
                name: dict(signed=error_statistics(values), absolute=error_statistics(abs(values)))
                for name in PARAMETERS
                for values in [np.asarray([row[name] for row in group])]
            },
        )
        for key, group in groups.items()
    ]


def diagnostic_figures(groups):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    eligible = [group for group in groups if group["reference"] == "theta_opt"]
    paths = []
    for batch, filename in FIGURES.items():
        selected = [group for group in eligible if group["batch"] == batch]
        labels = {
            "mc1": lambda g: f'{g["factor"]} / tier {g["tier"]} / {g["point"]}',
            "mc2": lambda g: f'{g["point"]} / tier {g["tier"]} / {g["c4"]}',
            "mc3": lambda g: g["strategy"],
            "mc4": lambda g: f'{g["zpd"]:g} nm / {g["estimator"]}',
        }
        selected.sort(key=lambda g: (g["zpd"] or 0., labels[batch](g)))
        categories = list(dict.fromkeys(labels[batch](group) for group in selected))
        fig, axes = plt.subplots(2, 4, figsize=(18, 9), layout="constrained")
        for ax, name in zip(axes.flat, PARAMETERS):
            for solver, marker in (("ols", "o"), ("wls", "s")):
                points = [g for g in selected if g["solver"] == solver]
                x = [categories.index(labels[batch](g)) for g in points]
                stats = [g["errors"][name]["absolute"] for g in points]
                ax.plot(x, [s["median"] for s in stats], marker, label=f"{solver.upper()} median")
                ax.plot(x, [s["q95"] for s in stats], marker, fillstyle="none",
                        label=f"{solver.upper()} q95")
            ax.set_xticks(range(len(categories)), categories, rotation=65, ha="right", fontsize=7)
            ax.set_ylabel(name.removeprefix("d_"))
        axes.flat[0].legend(fontsize=7)
        axes.flat[-1].axis("off")
        path = OUT / "figures" / filename
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=150)
        plt.close(fig)
        atomic_bytes(path, buffer.getvalue())
        paths.append(path)
    return paths, matplotlib.__version__


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen-before", type=Path, required=True)
    parser.add_argument("--smoke-only", action="store_true", help="Score available smoke checkpoints")
    args = parser.parse_args()

    files = fingerprint()
    signature = signature_of(files)
    expected = {spec["case_id"]: spec for batch in BATCHES for spec in cases(batch)}
    if not args.smoke_only:
        for key in expected:
            if not (OUT / "checkpoints" / (key + ".json")).is_file():
                parser.error(f"Missing required checkpoint: {key}")
        for spec in cases("finite_audit"):
            if not (OUT / "finite_audit" / (spec["case_id"] + ".json")).is_file():
                parser.error(f'Missing finite audit: {spec["case_id"]}')
    frozen = input_inventory()
    check_equal(read_json(args.frozen_before), frozen, "Stage 2 frozen before/after")
    sealed = {
        path.relative_to(OUT).as_posix(): sha256(path.read_bytes())
        for folder in ("checkpoints", "finite_audit")
        for path in sorted((OUT / folder).glob("*.json"))
    }
    seal_path = OUT / "pre_score_sealed_hashes.json"
    atomic_json(seal_path, sealed)
    records = {}
    for name, digest in sealed.items():
        if name.startswith("checkpoints/"):
            record = read_sealed(OUT / name, digest)
            if record["signature"] != signature:
                raise ValueError(f"Stale checkpoint signature: {name}")
            if name != f'checkpoints/{record["case"]["case_id"]}.json':
                raise ValueError(f"Checkpoint filename does not match case ID: {name}")
            records[record["case"]["case_id"]] = record
    if not records:
        parser.error("No Stage 2 checkpoints found")
    if not args.smoke_only:
        expected = [spec for batch in BATCHES for spec in cases(batch)]
        missing = [spec["case_id"] for spec in expected
                   if records.get(spec["case_id"], {}).get("case") != spec]
        if missing:
            parser.error(f"{len(missing)} required cases missing or mismatched, first: {missing[0]}")

    audits = {}
    for name, digest in sealed.items():
        if name.startswith("finite_audit/"):
            audit = read_sealed(OUT / name, digest)
            if audit["signature"] != signature:
                raise ValueError(f"Stale finite audit signature: {name}")
            audits[audit["case_id"]] = audit["estimators"]
            if audit["checkpoint_sha256"] != sealed.get(f'checkpoints/{audit["case_id"]}.json'):
                raise ValueError(f"Finite audit source hash does not match seal: {name}")

    fit_bytes = FIT_DE03_JSON.read_bytes()
    score_bytes = SCORE_DE03_JSON.read_bytes()
    references = dict(
        theta_opt=parameter_vector(json.loads(fit_bytes)["finite_scan_8x"]["full"]["parameters"]),
        theta_true=parameter_vector(json.loads(score_bytes)["generated"]),
    )
    observed = [record for record in records.values()
                if (record["case"]["batch"] == "smoke") == args.smoke_only]
    rows = [row for record in observed for row in score_record(record, references)]
    if not rows:
        parser.error("No solver results found")
    groups = group_scores(rows)
    csv_path = OUT / "stage2_all_cases.csv"
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    atomic_bytes(csv_path, buffer.getvalue().encode("utf-8"))
    summary_path = OUT / "stage2_summary.json"
    atomic_json(summary_path, dict(
        case_count=len(observed), row_count=len(rows),
        acceptance_joint_limits=dict(zip(PARAMETERS, ACCEPTANCE.tolist(), strict=True)),
        zpd_10_seed_wilson_best_possible_lower_bound=wilson95([True] * 10)[0],
        zpd_switching_supported_on_both_signs=zpd_switching(groups) if not args.smoke_only else {},
        finite_audit=audits,
        references={name: theta.tolist() for name, theta in references.items()},
        groups=groups,
    ))
    paths = [seal_path, csv_path, summary_path, OUT/"zero.json", OUT/"benchmark.json", OUT/"smoke.json", CALIBRATION]
    env = dict(python=sys.version, platform=platform.platform(),
               numpy=np.__version__, scipy=scipy.__version__)
    if not args.smoke_only:
        figure_paths, env["matplotlib"] = diagnostic_figures(groups)
        paths.extend(figure_paths)
    atomic_json(OUT / "stage2_manifest.json", dict(
        mode="smoke-only" if args.smoke_only else "full", environment=env,
        checkpoints_sha256=sealed, source_chain_sha256=files,
        frozen_file_count=len(frozen), frozen_before_after_match=True,
        frozen_inventory_sha256=signature_of(frozen),
        reference_sha256={str(FIT_DE03_JSON): sha256(fit_bytes),
                          str(SCORE_DE03_JSON): sha256(score_bytes)},
        code_sha256={
            path.name: sha256(path.read_bytes())
            for path in sorted(CODE.iterdir()) if path.suffix in (".py", ".md")
        },
        output_sha256={path.relative_to(OUT).as_posix(): sha256(path.read_bytes()) for path in paths},
    ))


if __name__ == "__main__":
    main()
