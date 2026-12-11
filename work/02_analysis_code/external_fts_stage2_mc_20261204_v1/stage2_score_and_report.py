"""Seal and score Stage 2 checkpoints without running any fits."""
import argparse
from collections import defaultdict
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
from stage2_runner import atomic_bytes, atomic_json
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
            for reference, baseline in references.items():
                error = (theta - baseline) * UNIT_SCALE
                yield dict(
                    **record["case"], estimator=fit["estimator_mode"], solver=solver,
                    reference=reference, solver_status=result["status"],
                    solver_nonconv=not result.get("success", result["status"] > 0),
                    boundary_hit=bool(on_bound.any()), fringe_skip=bool(abs(error[0]) > 100.),
                    **dict(zip(PARAMETERS, error.tolist())),
                )


def error_statistics(values):
    return dict(
        median=float(np.median(values)),
        q68=float(np.quantile(values, .68)),
        q95=float(np.quantile(values, .95)),
        rmse=float(np.sqrt(np.mean(values**2))),
    )


def group_scores(rows):
    fields = ("batch", "point", "tier", "factor", "strategy", "zpd",
              "estimator", "solver", "reference")
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[field] for field in fields)].append(row)
    return [
        dict(
            zip(fields, key), count=len(group),
            **{f"{flag}_rate": float(np.mean([row[flag] for row in group]))
               for flag in ("boundary_hit", "fringe_skip", "solver_nonconv")},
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
        if batch == "mc3":
            selected += [group for group in eligible if group["batch"] == "mc2"
                         and group["point"] == "main" and group["tier"] == 1]
        labels = {
            "mc1": lambda g: f'{g["factor"]} / tier {g["tier"]} / {g["point"]}',
            "mc2": lambda g: f'{g["point"]} / tier {g["tier"]}',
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
    parser.add_argument("--smoke-only", action="store_true", help="Score available checkpoints")
    args = parser.parse_args()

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

    for name, digest in sealed.items():
        if name.startswith("finite_audit/"):
            audit = read_sealed(OUT / name, digest)
            if audit["checkpoint_sha256"] != sealed.get(f'checkpoints/{audit["case_id"]}.json'):
                raise ValueError(f"Finite audit source hash does not match seal: {name}")

    fit_bytes = FIT_DE03_JSON.read_bytes()
    score_bytes = SCORE_DE03_JSON.read_bytes()
    references = dict(
        theta_opt=parameter_vector(json.loads(fit_bytes)["finite_scan_8x"]["full"]["parameters"]),
        theta_true=parameter_vector(json.loads(score_bytes)["generated"]),
    )
    rows = [row for record in records.values() for row in score_record(record, references)]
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
        case_count=len(records), row_count=len(rows),
        references={name: theta.tolist() for name, theta in references.items()},
        groups=groups,
    ))
    paths = [seal_path, csv_path, summary_path]
    env = dict(python=sys.version, platform=platform.platform(),
               numpy=np.__version__, scipy=scipy.__version__)
    if not args.smoke_only:
        figure_paths, env["matplotlib"] = diagnostic_figures(groups)
        paths.extend(figure_paths)
    atomic_json(OUT / "stage2_manifest.json", dict(
        mode="smoke-only" if args.smoke_only else "full", environment=env,
        checkpoints_sha256=sealed,
        reference_sha256={str(FIT_DE03_JSON): sha256(fit_bytes),
                          str(SCORE_DE03_JSON): sha256(score_bytes)},
        code_sha256={
            name: sha256((CODE / name).read_bytes())
            for name in ("stage2_noise_generator.py", "stage2_blind_solver.py",
                         "stage2_runner.py", "stage2_score_and_report.py")
        },
        output_sha256={path.relative_to(OUT).as_posix(): sha256(path.read_bytes()) for path in paths},
    ))


if __name__ == "__main__":
    main()
