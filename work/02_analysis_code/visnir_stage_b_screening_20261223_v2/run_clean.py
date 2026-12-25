"""Run the production chain exactly once in a clean v2 output root."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
from stage_b_config import HERE, OUT, ROOT, atomic_json, file_sha256, read_json, utc_now_iso

LOG_DIR = OUT / "execution_logs"


def start(name, script, args, expected):
    argv = [sys.executable, "-B", str(HERE / script), *args]
    meta = {"argv": argv, "exact_windows_command": subprocess.list2cmdline(argv),
            "cwd": str(ROOT), "started_utc": utc_now_iso(),
            "source_sha256": file_sha256(HERE / script), "expected_count": expected}
    log = LOG_DIR / f"{name}.txt"
    with log.open("xb") as stream:
        process = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                                   env={**os.environ, "PYTHONIOENCODING": "utf-8"}, close_fds=True)
    return process, meta, log


def finish(job):
    process, meta, log = job
    while process.poll() is None:
        time.sleep(0.5)
    txt = log.read_text(encoding="utf-8", errors="replace")
    count = re.findall(r"executed_count=(\d+) skipped_count=(\d+)", txt)
    executed, skipped = map(int, count[-1]) if count else (None, None)
    meta.update(ended_utc=utc_now_iso(), exit_code=process.returncode, executed_count=executed,
                skipped_count=skipped, stdout_sha256=file_sha256(log))
    atomic_json(log.with_suffix(".json"), meta)
    assert process.returncode == 0 and skipped == 0 and executed == meta["expected_count"], (log, meta, txt[-3000:])
    print(log.stem, executed, "complete", flush=True)


def run(name, script, args=(), expected=1):
    finish(start(name, script, args, expected))


def shards(batch, script, label, extra, total, n_shards):
    running = [start(f"{batch}_{label}_{i:02d}", script,
                     ["--batch", batch, "--shard", f"{i}/{n_shards}", *extra],
                     len(range(i, total, n_shards))) for i in range(n_shards)]
    errors = []
    for child in running:
        try:
            finish(child)
        except AssertionError as error:
            errors.append(str(error))
    if errors:
        raise RuntimeError("\n".join(errors))


def main():
    n_shards = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    if not 1 <= n_shards <= 8:
        raise ValueError("Use from one to eight shards")
    if LOG_DIR.exists() or (OUT.exists() and any(p.name != "development" for p in OUT.iterdir())):
        raise RuntimeError(f"Production root already populated: {OUT}")
    LOG_DIR.mkdir(parents=True)
    atomic_json(OUT / "production_invocation.json", {
        "started_utc": utc_now_iso(), "argv": [sys.executable, "-B", str(Path(__file__).resolve()), str(n_shards)],
        "python_sha256": file_sha256(Path(sys.executable)), "driver_source_sha256": file_sha256(Path(__file__)),
        "blas_single_thread": True,
    })
    run("build_inputs_and_source_freeze", "build_inputs_and_protocol.py", ["24"])
    run("truth_commitment", "gen_truth_vault.py")
    for batch, count in (("tier0", 48), ("stageb", 1296)):
        optical = ["--batch", batch]
        shards(batch, "observe_stage_b.py", "observe", ["--overwrite"], count, n_shards)
        run(f"{batch}_observation_seal", "observe_stage_b.py", [*optical, "--seal"], count)
        run(f"{batch}_G_replay", "G_replay.py", [batch], 8 if batch == "tier0" else 28)
        shards(batch, "solve_stage_b.py", "solve", ["--overwrite"], count, n_shards)
        run(f"{batch}_fit_seal", "solve_stage_b.py", [*optical, "--seal"], count)
        run(f"{batch}_score", "score_stage_b.py", optical, count)
        if batch == "tier0":
            outcome = read_json(OUT / "scores_tier0_summary.json")
            if not outcome["hard_gate_pass"]:
                raise RuntimeError("T0 C2/C3 hard criteria failed; see scores_tier0_summary.json.")
    run("figures", "render_figures_and_manifest.py", ["--figures-only"], 5)
    run("post_snapshot", "verify_and_report.py", ["--post-snapshot"])
    run("selfcheck_and_report", "verify_and_report.py", ["--verify"])
    # Manifest reads every completed text and JSON execution log. Its own step has an
    # invocation record written before the manifest and a stdout receipt after verification.
    atomic_json(OUT / "manifest_invocation.json", {
        "started_utc": utc_now_iso(), "argv": [sys.executable, "-B", str(HERE / "render_figures_and_manifest.py"), "--manifest-only"],
        "source_sha256": file_sha256(HERE / "render_figures_and_manifest.py"), "skipped_count": 0,
    })
    subprocess.run([sys.executable, "-B", str(HERE / "render_figures_and_manifest.py"), "--manifest-only"],
                   cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-B", str(HERE / "verify_and_report.py"), "--manifest-check"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
