"""Read-only identity and shape check for all registered P4 observations."""
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TASK = "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
VERSION = "receiver_roi_integration_20261028_p6_v3"
CASE_CONFIG = json.loads((ROOT / "p4_cases.json").read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


assert CASE_CONFIG["task_id"] == TASK and CASE_CONFIG["version"] == VERSION
project_root = ROOT.parents[2]
base = project_root / CASE_CONFIG["P3_local_run"]
axis_expected = np.linspace(200.0, 600.0, 20001, dtype=np.float64)
rows = []
for case_id, case_paths in CASE_CONFIG["cases"].items():
    files = case_paths["local"]
    paths = {key: base / value for key, value in files.items()}
    assert all(path.is_file() for path in paths.values()), f"missing P3 input: {case_id}"
    continuation = json.loads(paths["continuation"].read_text(encoding="utf-8"))
    report = json.loads(paths["report"].read_text(encoding="utf-8"))
    assert continuation["task_id"] == report["task_id"] == TASK
    assert continuation["version"] == report["version"] == CASE_CONFIG["P3_version"]
    assert continuation["case_id"] == report["case_id"] == case_id
    assert continuation["stage"] == report["stage"] == "P3"
    assert continuation["status"] == report["status"] == "complete"
    assert continuation["full_spectrum_sha256"] == sha(paths["observation"])
    assert continuation["spectrum_report_sha256"] == sha(paths["report"])
    assert report["spectral_fullband_sha256"] == sha(paths["observation"])
    assert float(report["holdout_max_abs_R"]) <= 2e-5
    with np.load(paths["observation"], allow_pickle=False) as z:
        axis = z["wavelength_nm"]
        spectrum = z["spectra"]
        sample = z["sample_detector"]
        reference = z["reference_detector"]
        assert axis.dtype == np.float64 and np.array_equal(axis, axis_expected)
        assert spectrum.dtype == np.float64 and spectrum.shape == (5, 20001)
        assert np.isfinite(spectrum).all() and np.isfinite(sample).all()
        assert np.isfinite(reference).all() and np.all(reference > 0)
        closure = float(np.max(np.abs(spectrum - sample / reference)))
        assert closure <= 1e-12
    rows.append({"case_id": case_id,
                 "observation_sha256": sha(paths["observation"]),
                 "report_sha256": sha(paths["report"]),
                 "continuation_sha256": sha(paths["continuation"]),
                 "holdout_max_abs_R": float(report["holdout_max_abs_R"]),
                 "ratio_closure_max_abs": closure,
                 "shape": list(spectrum.shape),
                 "dtype": str(spectrum.dtype)})
print(json.dumps({"task_id": TASK, "version": VERSION, "read_only": True,
                  "P3_inputs": rows}, indent=2))
