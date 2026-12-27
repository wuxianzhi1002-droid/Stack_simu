"""Run the sealed experiment on local, independent Windows Python subprocesses."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from design import (
    DOMINANT_RULE, FACTORS, HERE, OUT, RANK_RULE, ROOT, TEN, TOP_RULE, THREAD_VARS,
    atomic_json, file_sha256, plans, read_json,
)
from stage_b_config import environment_fingerprint, utc_now_iso
import audit


def log_path(name):
    return OUT / "execution_logs" / f"{name}.txt"


def dispatch(phase, role, n_shards, total):
    pending = []
    for i in range(n_shards):
        name = f"{phase}_{role}_{i:02d}"
        path = log_path(name)
        argv = [sys.executable, "-B", str(HERE / "worker.py"), phase, role, str(i), str(n_shards)]
        metadata = {
            "argv": argv, "cwd": str(ROOT), "started_utc": utc_now_iso(),
            "expected_count": len(range(i, total, n_shards)), "source_sha256": file_sha256(HERE / "worker.py"),
        }
        with path.open("xb") as stream:
            child = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        pending.append((child, metadata, path))
    failures = []
    for child, metadata, path in pending:
        code = child.wait()
        match = re.findall(r"executed_count=(\d+) skipped_count=(\d+)", path.read_text(encoding="utf-8", errors="replace"))
        executed, skipped = map(int, match[-1]) if match else (None, None)
        metadata.update(exit_code=code, executed_count=executed, skipped_count=skipped,
                        ended_utc=utc_now_iso(), log_sha256=file_sha256(path))
        atomic_json(path.with_suffix(".json"), metadata)
        if code or skipped != 0 or executed != metadata["expected_count"]:
            failures.append(str(path))
    if failures:
        raise RuntimeError(f"{phase} {role} subprocess failures: {failures}")
    print(f"{phase}_{role} executed_count={total} skipped_count=0", flush=True)


def gate(name, operation, *args):
    started = utc_now_iso()
    try:
        count = operation(*args)
    except Exception as error:
        atomic_json(log_path(name).with_suffix(".json"), {
            "started_utc": started, "ended_utc": utc_now_iso(), "status": "failed", "error": repr(error),
        })
        raise
    atomic_json(log_path(name).with_suffix(".json"), {
        "started_utc": started, "ended_utc": utc_now_iso(), "status": "passed",
        "executed_count": count, "skipped_count": 0,
    })
    print(f"{name} executed_count={count} skipped_count=0", flush=True)


def run_phase(phase, shards, top=None):
    if phase != "anchor":
        assert read_json(OUT / "G_anchor_solve.json")["passed"]
    plan = plans(phase, top)
    atomic_json(OUT / f"plan_{phase}.json", plan)
    dispatch(phase, "observe", shards, len(plan))
    gate(f"{phase}_observation_seal", audit.seal_observations, phase)
    if phase == "anchor":
        gate("G_anchor_observe", audit.check_anchor, "observe")
    dispatch(phase, "solve", shards, len(plan))
    gate(f"{phase}_fit_seal", audit.seal_fits, phase)
    if phase == "anchor":
        gate("G_anchor_solve", audit.check_anchor, "solve")


def initialize(shards):
    OUT.mkdir(parents=True, exist_ok=True)
    if any(path.is_file() for path in OUT.rglob("*")):
        raise RuntimeError(f"Initial run requires an empty output directory: {OUT}")
    for name in ("execution_logs", "observations", "diagnostics", "fits", "figures"):
        (OUT / name).mkdir(exist_ok=True)
    atomic_json(OUT / "invocation.json", {
        "started_utc": utc_now_iso(), "argv": sys.argv,
        "environment": environment_fingerprint(), "shards": shards,
        "thread_vars": {key: "1" for key in THREAD_VARS}, "python_sha256": file_sha256(Path(sys.executable)),
    })
    atomic_json(OUT / "registered_design.json", {
        "created_utc": utc_now_iso(), "factor_order": list(FACTORS), "ten_factors": TEN,
        "factor_field_map": FACTORS, "rank_rule": RANK_RULE, "top3_rule": TOP_RULE,
        "dominant_rule": DOMINANT_RULE,
        "pairing": "Original direction-specific environment, observation and solver tags reused per specimen and route.",
        "thresholds": {"abs_L0_nm_lt": 1, "max_tilt_deg_lt": 0.002, "max_5roi_nm_le": 2.5,
                       "max_film_abs_nm_lt": 5, "fringe_jump_abs_L0_nm_gt": 100},
        "seeds": {"truth": 2026122201, "observation": 2026122202, "solver": 2026122203},
    })
    before = OUT / "upstream_before_sha256.json"
    gate("upstream_before", lambda: (audit.input_freeze(), len(read_json(before)["files"]))[1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("all", "anchor", "ablation", "report", "manifest-check"))
    parser.add_argument("--shards", type=int, default=8, choices=range(2, 17))
    arguments = parser.parse_args()
    phase = arguments.phase
    if phase in ("all", "anchor"):
        initialize(arguments.shards)
        run_phase("anchor", arguments.shards)
    if phase in ("all", "ablation"):
        from summarize import score_singles
        run_phase("singles", arguments.shards)
        gate("score_singles_and_select_top3", score_singles)
        top = read_json(OUT / "top3_selection.json")["selected"]
        run_phase("top3", arguments.shards, top=top)
        gate("G_replay", audit.replay)
    if phase in ("all", "report"):
        from summarize import score_final
        from figures import render
        from ablation_report import render_report
        gate("pairing_audit", audit.paired_design)
        gate("score_final", score_final)
        gate("figures", render)
        gate("local_results_report", render_report)
        gate("upstream_after_and_whitelist", audit.final_freeze)
        atomic_json(OUT / "manifest_invocation.json", {
            "created_utc": utc_now_iso(), "command": [sys.executable, "-B", str(HERE / "run.py"), "manifest-check"],
            "skipped_count": 0,
        })
        audit.manifest(write=True)
    if phase == "manifest-check":
        audit.manifest()


if __name__ == "__main__":
    main()
