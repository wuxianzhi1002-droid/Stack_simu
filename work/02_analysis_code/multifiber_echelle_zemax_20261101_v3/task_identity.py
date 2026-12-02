"""Fail-closed identity checks for the approved multifiber Echelle task."""
from __future__ import annotations

import json
import os
from pathlib import Path

EXPECTED_TASK_ID = "TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
EXPECTED_REPORT_ID = "REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01"
EXPECTED_PHASE = "P0"
EXPECTED_RESULT_DIR = "multifiber_echelle_zemax_20261101_v3"


class TaskIdentityError(ValueError):
    pass


def _same_path(a: Path, b: Path) -> bool:
    return os.path.normcase(str(a.resolve(strict=False))) == os.path.normcase(str(b.resolve(strict=False)))


def validate_identity(config: dict, config_path: Path, output_dir: Path, repo_root: Path) -> dict:
    """Validate identity and output namespace before any application launch or result write."""
    errors = []
    if config.get("task_id") != EXPECTED_TASK_ID:
        errors.append(f"task_id mismatch: {config.get('task_id')!r}")
    if config.get("report_id") != EXPECTED_REPORT_ID:
        errors.append(f"report_id mismatch: {config.get('report_id')!r}")
    if config.get("phase") != EXPECTED_PHASE:
        errors.append(f"phase mismatch: {config.get('phase')!r}")
    if config.get("output_version") != EXPECTED_RESULT_DIR:
        errors.append(f"output_version mismatch: {config.get('output_version')!r}")

    expected_config = repo_root / "work/02_analysis_code" / EXPECTED_RESULT_DIR / "config_p0.json"
    if not _same_path(config_path, expected_config):
        errors.append(f"config path outside frozen task version: {config_path}")
    expected_output = repo_root / "work/04_results_and_datasets" / EXPECTED_RESULT_DIR
    if not _same_path(output_dir, expected_output):
        errors.append(f"output path outside task namespace: {output_dir}")

    continuation_path = output_dir / "continuation.json"
    continuation = None
    if continuation_path.is_file():
        try:
            continuation = json.loads(continuation_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"continuation unreadable: {exc}")
        if continuation is not None:
            for key, expected in (("task_id", EXPECTED_TASK_ID), ("report_id", EXPECTED_REPORT_ID),
                                  ("phase", EXPECTED_PHASE), ("output_version", EXPECTED_RESULT_DIR)):
                if continuation.get(key) != expected:
                    errors.append(f"continuation {key} mismatch: {continuation.get(key)!r}")
    if errors:
        raise TaskIdentityError("; ".join(errors))
    return {
        "task_id": EXPECTED_TASK_ID,
        "report_id": EXPECTED_REPORT_ID,
        "phase": EXPECTED_PHASE,
        "output_version": EXPECTED_RESULT_DIR,
        "config_path": str(config_path.resolve(strict=False)),
        "output_dir": str(output_dir.resolve(strict=False)),
        "continuation_checked": continuation is not None,
        "identity_pass": True,
    }
