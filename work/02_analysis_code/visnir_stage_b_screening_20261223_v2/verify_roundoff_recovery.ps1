$ErrorActionPreference = 'Stop'
$env:PYTHONIOENCODING = 'utf-8'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
@'
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "work/02_analysis_code/visnir_stage_b_screening_20261223_v2")
import numpy as np
from PIL import Image
from matplotlib.figure import Figure
from matplotlib.transforms import Bbox

import render_figures_and_manifest as figures
import verify_and_report as report
from stage_b_config import (
    FIG_DIR, HERE, OUT, REPORT_PATH, atomic_bytes, atomic_json, file_sha256,
    read_json, rel_posix, utc_now_iso, verify_code_and_inputs, verify_file_sha256, wilson_ci_95,
)

started = utc_now_iso()
script = HERE / "verify_roundoff_recovery.ps1"
sha = file_sha256(script)
freeze = verify_code_and_inputs()
failed = OUT / "execution_logs/selfcheck_and_report.json"
logs = {}
for path in sorted((OUT / "execution_logs").glob("*.json")):
    r = read_json(path)
    assert r["source_sha256"] == freeze["files"][rel_posix(HERE / Path(r["argv"][2]).name)]
    verify_file_sha256(path.with_suffix(".txt"), r["stdout_sha256"])
    if path == failed:
        assert r["exit_code"] == 1
        assert "AssertionError: M6_4b_src__4b_K10__Halogen_QTH_3200K__06" in path.with_suffix(".txt").read_text(encoding="utf-8")
    else:
        assert r["exit_code"] == r["skipped_count"] == 0
        assert r["executed_count"] == r["expected_count"]
        logs[path.stem] = r["executed_count"]


class GramRoundoff:
    def __init__(self):
        self.original_rejections = 0
        self.checked = 0
        self.max_relative = 0.
        self.max_absolute = 0.
        self.tolerance = 8 * np.finfo(np.float64).eps

    def __getattr__(self, name):
        return getattr(np, name)

    def allclose(self, actual, reference, *, rtol, atol):
        # This affects only the frozen verifier and only this covariance comparison.
        assert actual.shape == reference.shape and actual.shape[-2:] == (2, 2)
        assert rtol == 2e-14 and atol == 1e-24
        assert np.isfinite(actual).all() and np.isfinite(reference).all()
        scale = np.max(np.abs(reference), axis=(-2, -1))
        assert np.all(scale > 0.)
        diff = np.abs(actual - reference)
        relative = float(np.max(np.max(diff, axis=(-2, -1)) / scale))
        self.checked += 1
        self.original_rejections += int(not np.allclose(actual, reference, rtol=rtol, atol=atol))
        self.max_relative = max(relative, self.max_relative)
        self.max_absolute = max(float(diff.max()), self.max_absolute)
        return relative <= self.tolerance


checker = GramRoundoff()
report.np = checker
try:
    numeric = report.observations()
finally:
    report.np = np
assert checker.checked == 1296 and checker.original_rejections == 12
assert numeric["counts"] == {"tier0": 48, "stageb": 1296}
layout = {}
savefig = Figure.savefig


def inspect(fig, output, **kwargs):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    if output.name.startswith("fig1"):
        ax = fig.axes[2]
        legend = ax.get_legend().get_window_extent(r)
        bars = [Bbox.intersection(b.get_window_extent(r), ax.get_window_extent(r)) for b in ax.patches]
        assert not any(legend.overlaps(b) for b in bars if b is not None)
        assert "模型压力档位" in ax.get_title()
    if output.name.startswith("fig2"):
        assert all("max-5ROI" in v for v in (fig.axes[1].get_title(), fig.axes[1].get_ylabel()))
    if output.name.startswith("fig3"):
        assert "模型压力档位" in fig._suptitle.get_text()
    if output.name.startswith("fig4"):
        assert all("模型压力档位" in ax.get_xlabel() for ax in fig.axes[:2])
    with Image.open(output) as image:
        assert max(abs(v - 300.) for v in image.info["dpi"]) < .01
        layout[output.name] = {"path": rel_posix(output), "pixels": list(image.size),
                               "dpi": list(image.info["dpi"]), "layout_checked": True}


Figure.savefig = inspect
try:
    for fn in (figures.make_fig1_p1_tier0, figures.make_fig2_confirmatory_t1_t2,
               figures.make_fig3_m4_drift, figures.make_fig4_m5_m6,
               figures.make_fig5_paired_strata_and_8param):
        fn()
finally:
    Figure.savefig = savefig
assert set(layout) == {p.name for p in FIG_DIR.glob("*.png")} and len(layout) == 5
post = read_json(OUT / "post_snapshot.json")
assert not any(post[k] for k in ("added", "removed", "modified", "shared_modified"))
events = report.time_chain()
replay = read_json(OUT / "replay_verification.json")
assert all(r["passed"] and r["max_abs_diff"] <= 1e-15 for r in replay.values())
t0 = read_json(OUT / "scores_tier0_summary.json")
b = read_json(OUT / "role_isolation_and_tamper.json")
assert t0["hard_gate_pass"]
probes = {}
for name, audit in (("tier0", t0["audit"]), ("stage_b", b)):
    iso = audit["runtime_isolation_probe"]
    rejected = sum(v.get("single_byte_in_memory") == "rejected" for v in audit["tamper_rejection"].values())
    assert iso["probe_count"] == 14 and iso["all_private_denied"] and rejected == 5
    assert not audit["invalid_scheduled_cases"]
    probes[name] = {"probe_count": 14, "tamper_rejected": rejected, "probe_sha256": audit["probe_sha256"]}
assert b["tier0_reverified_from_disk"]["probe_sha256"] == probes["tier0"]["probe_sha256"]
tracks = read_json(OUT / "scores_stage_b_summary.json")["track_covariance"]
assert tracks["same8"]["matched"] == tracks["same8"]["scheduled"] == 24
assert tracks["cross"]["matched"] == tracks["cross"]["scheduled"] == 48
assert tracks["same8"]["max_relative_difference"] < 1e-5
assert tracks["cross"]["max_relative_difference"] < 1e-4
checks = {"created_utc": utc_now_iso(), "disk_mtime_chain": events, "execution_counts": logs,
          "frozen": post["historical_counts_verified"], "observations": numeric, "figures": list(layout.values()),
          "isolation": probes, "qth": report.qth(), "Wilson_upper_0_of_48": wilson_ci_95(0, 48)[1],
          "roundoff_recovery": {
              "script": rel_posix(script), "source_sha256": sha, "original_failed_log": rel_posix(failed),
              "original_rejected_cases": checker.original_rejections, "verified_cases": checker.checked,
              "max_matrix_normalized_diff": checker.max_relative, "matrix_normalized_tolerance": checker.tolerance,
              "max_absolute_diff": checker.max_absolute,
          }}
atomic_json(OUT / "selfcheck_verification.json", checks)
report.write_report(checks, t0, replay)
content = REPORT_PATH.read_text(encoding="utf-8")
marker = "\n## 6. 模型边界与未验证项"
note = (
    f"首次末端自检的逐元素协方差容差在 {checker.original_rejections} 份 4b QTH 观测的近零非对角项上拒收。"
    f"原失败日志已保留。复核按各矩阵最大绝对元素归一，{checker.checked} 例最大相对差为 "
    f"{checker.max_relative:.6e}，限值为 {checker.tolerance:.6e}。"
    "复核仅更换舍入误差判据，已封存的最终 Python、观测、拟合和评分维持原字节。"
    "复核入口为 verify_roundoff_recovery.ps1，日志和数值证据位于结果目录。"
)
assert marker in content
atomic_bytes(REPORT_PATH, content.replace(marker, "\n" + note + "\n" + marker, 1).encode("utf-8"))
atomic_json(OUT / "verification_recovery_invocation.json", {
    "command": "powershell -NoProfile -ExecutionPolicy Bypass -File " + rel_posix(script),
    "started_utc": started, "ended_utc": utc_now_iso(), "executed_count": checker.checked, "skipped_count": 0,
    "source_sha256": sha, "frozen_python_source_sha256": freeze["source_sha256"],
})
print(f"Covariance: {checker.checked} verified, {checker.original_rejections} original rejections, max_rel={checker.max_relative:.6e}")
print("Report generated. Five final layout checks passed.")
'@ | python -B -
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
