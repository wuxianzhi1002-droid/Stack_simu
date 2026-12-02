"""Cloud-side read-only check of package integrity, P3 input identity and runtime."""
import ast
import hashlib
import json
import pathlib
import subprocess
import sys

import cupy
import numpy
import scipy
from scipy.optimize import least_squares
from scipy.optimize._differentialevolution import DifferentialEvolutionSolver

ROOT = pathlib.Path(__file__).resolve().parent.parent
TASK = "TASK_RECEIVER_ROI_INTEGRATION_20261027_01"
VERSION = "receiver_roi_integration_20261028_p6_v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


manifest = json.loads((ROOT / "package_manifest.json").read_text(encoding="utf-8"))
assert manifest["task_id"] == TASK and manifest["version"] == VERSION
bad = []
for rel, expected in manifest["files"].items():
    path = ROOT / rel
    if not path.is_file() or sha(path) != expected:
        bad.append(rel)
    elif path.suffix == ".py":
        ast.parse(path.read_text(encoding="utf-8"), filename=rel)
assert not bad, f"package hash mismatch: {bad}"

cases = json.loads((ROOT / "p4_cases.json").read_text(encoding="utf-8"))
assert cases["task_id"] == TASK and cases["version"] == VERSION
base = pathlib.Path(cases["P3_run"])
axis_expected = numpy.linspace(200.0, 600.0, 20001, dtype=numpy.float64)
input_rows = []
for case_id, case_paths in cases["cases"].items():
    files = case_paths["cloud"]
    paths = {key: base / value for key, value in files.items()}
    assert all(path.is_file() for path in paths.values()), f"missing P3 input for {case_id}"
    cont = json.loads(paths["continuation"].read_text(encoding="utf-8"))
    report = json.loads(paths["report"].read_text(encoding="utf-8"))
    assert cont["task_id"] == report["task_id"] == TASK
    assert cont["version"] == report["version"] == cases["P3_version"]
    assert cont["case_id"] == report["case_id"] == case_id
    assert cont["stage"] == report["stage"] == "P3"
    assert cont["status"] == report["status"] == "complete"
    assert cont["full_spectrum_sha256"] == sha(paths["observation"])
    assert cont["spectrum_report_sha256"] == sha(paths["report"])
    assert report["spectral_fullband_sha256"] == sha(paths["observation"])
    assert float(report["holdout_max_abs_R"]) <= 2e-5
    with numpy.load(paths["observation"], allow_pickle=False) as z:
        axis, spectrum = z["wavelength_nm"], z["spectra"]
        sample, reference = z["sample_detector"], z["reference_detector"]
        assert axis.dtype == numpy.float64 and numpy.array_equal(axis, axis_expected)
        assert spectrum.dtype == numpy.float64 and spectrum.shape == (5, 20001)
        assert numpy.isfinite(spectrum).all()
        assert numpy.isfinite(sample).all() and numpy.isfinite(reference).all()
        assert numpy.all(reference > 0)
        closure = float(numpy.max(numpy.abs(spectrum - sample / reference)))
        assert closure <= 1e-12
    input_rows.append({"case_id": case_id, "observation_sha256": sha(paths["observation"]),
                       "report_sha256": sha(paths["report"]),
                       "continuation_sha256": sha(paths["continuation"]),
                       "holdout_max_abs_R": float(report["holdout_max_abs_R"]),
                       "ratio_closure_max_abs": closure})

gpu = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=name,uuid,memory.total,memory.used,utilization.gpu", "--format=csv"],
    text=True).strip()
print(json.dumps({"task_id": TASK, "version": VERSION, "read_only": True,
                  "manifest_sha256": sha(ROOT / "package_manifest.json"),
                  "manifest_file_count": len(manifest["files"]),
                  "hash_mismatches": bad, "python": sys.version.split()[0],
                  "numpy": numpy.__version__, "scipy": scipy.__version__,
                  "differential_evolution_solver_module": DifferentialEvolutionSolver.__module__,
                  "least_squares_module": least_squares.__module__,
                  "cupy": cupy.__version__, "visible_gpu_count": cupy.cuda.runtime.getDeviceCount(),
                  "gpu": gpu, "P3_inputs": input_rows}, indent=2))
